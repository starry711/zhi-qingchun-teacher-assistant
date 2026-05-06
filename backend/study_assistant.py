import os
import io
import base64

import cv2
import dotenv
import numpy as np
import requests
from PIL import Image
from flask import Flask, request, jsonify
from flask_cors import CORS
from paddleocr import PaddleOCR


dotenv.load_dotenv()

os.environ.setdefault('HF_HOME', '/root/autodl-tmp/ocr_models/hf_home')
os.environ.setdefault('XDG_CACHE_HOME', '/root/autodl-tmp/ocr_models/xdg_cache')
os.environ.setdefault('PADDLE_HOME', '/root/autodl-tmp/ocr_models/paddle_home')
os.environ.setdefault('OMP_NUM_THREADS', '1')

app = Flask(__name__)
CORS(app)

DEEPSEEK_BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com')
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', 'sk-cd0c8dcf69824852a1ff95f114264ab1')
DEEPSEEK_MODEL = os.getenv('DEEPSEEK_MODEL_NAME', 'deepseek-chat')
OCR_LANG = os.getenv('STUDY_ASSISTANT_OCR_LANG', 'ch')

SYSTEM_PROMPT = """你是一位面向学生的数字人学助。你的任务是结合学生当前电脑屏幕内容回答问题。
回答要求：
1. 先用一句话概括当前界面内容
2. 再针对学生问题进行讲解
3. 语言尽量清晰、耐心、循序渐进
4. 若问题是题目，不要直接只报答案，要优先讲思路
5. 如果屏幕信息不足以回答，要明确说明并引导学生补充
6. OCR 文本可能有噪声，请自行纠错并提炼重点
"""

ocr_engine = None
ocr_init_error = None


def get_ocr_engine():
    global ocr_engine, ocr_init_error
    if ocr_engine is not None:
        return ocr_engine
    if ocr_init_error is not None:
        raise RuntimeError(ocr_init_error)
    try:
        ocr_engine = PaddleOCR(use_angle_cls=True, lang=OCR_LANG, show_log=False)
        return ocr_engine
    except Exception as exc:
        ocr_init_error = str(exc)
        raise RuntimeError(ocr_init_error) from exc


def decode_image_from_data_url(data_url: str) -> np.ndarray:
    if not data_url.startswith('data:image/') or ',' not in data_url:
        raise ValueError('无效的图片数据')
    _, encoded = data_url.split(',', 1)
    raw = base64.b64decode(encoded)

    image_array = np.frombuffer(raw, dtype=np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    if image is not None:
        return image

    pil_image = Image.open(io.BytesIO(raw)).convert('RGB')
    return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)


def extract_text_with_local_ocr(image_data_url: str) -> str:
    image = decode_image_from_data_url(image_data_url)
    engine = get_ocr_engine()
    result = engine.ocr(image, cls=True)
    lines = []
    for block in result or []:
        for item in block or []:
            if len(item) >= 2 and item[1] and item[1][0]:
                text = str(item[1][0]).strip()
                if text:
                    lines.append(text)
    return '\n'.join(lines)


def call_deepseek_qa(question: str, ocr_text: str, history: list | None = None) -> str:
    headers = {
        'Authorization': f'Bearer {DEEPSEEK_API_KEY}',
        'Content-Type': 'application/json'
    }
    conversation_history = []
    for item in history or []:
        role = item.get('role')
        content = (item.get('content') or '').strip()
        if role in {'human', 'ai'} and content:
            conversation_history.append({
                'role': 'user' if role == 'human' else 'assistant',
                'content': content,
            })
    payload = {
        'model': DEEPSEEK_MODEL,
        'messages': [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            *conversation_history,
            {
                'role': 'user',
                'content': f"学生问题：{question}\n\n当前屏幕OCR内容如下：\n{ocr_text or '（OCR 未识别到清晰文本）'}"
            }
        ],
        'temperature': 0.4,
        'stream': False
    }
    response = requests.post(
        f"{DEEPSEEK_BASE_URL.rstrip('/')}/chat/completions",
        json=payload,
        headers=headers,
        timeout=120
    )
    response.raise_for_status()
    result = response.json()
    return result.get('choices', [{}])[0].get('message', {}).get('content', '').strip()


@app.route('/api/study_assistant/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'service': 'study_assistant',
        'deepseek_base_url': DEEPSEEK_BASE_URL,
        'deepseek_model': DEEPSEEK_MODEL,
        'deepseek_api_key_configured': bool(DEEPSEEK_API_KEY),
        'ocr_mode': 'local_paddleocr',
        'ocr_lang': OCR_LANG,
        'ocr_initialized': ocr_engine is not None,
        'ocr_init_error': ocr_init_error
    }), 200


@app.route('/api/study_assistant/ask', methods=['POST'])
def ask():
    try:
        data = request.get_json(silent=True) or {}
        question = (data.get('question') or '').strip()
        screenshot = data.get('screenshot') or ''
        history = data.get('history') or []

        if not question:
            return jsonify({'success': False, 'error': '问题不能为空'}), 400
        if not screenshot.startswith('data:image/'):
            return jsonify({'success': False, 'error': '缺少有效屏幕截图'}), 400
        if not DEEPSEEK_API_KEY:
            return jsonify({'success': False, 'error': '未配置 DeepSeek API Key'}), 500

        ocr_text = extract_text_with_local_ocr(screenshot)
        answer = call_deepseek_qa(question, ocr_text, history)
        return jsonify({'success': True, 'answer': answer, 'ocr_text': ocr_text}), 200
    except requests.HTTPError as exc:
        details = exc.response.text[:1200] if exc.response is not None else str(exc)
        return jsonify({'success': False, 'error': 'DeepSeek 接口调用失败', 'details': details}), exc.response.status_code if exc.response is not None else 502
    except Exception as exc:
        return jsonify({'success': False, 'error': str(exc)}), 500


if __name__ == '__main__':
    print('数字人学助服务启动中...')
    app.run(host='0.0.0.0', port=5017, debug=False)
