# app.py (基于 MongoDB 的登录/注册后端，MongoDB 不可用时自动降级为本地 JSON 存储)
from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path
import datetime
import json
import threading

app = Flask(__name__)
# 允许跨域
CORS(app, resources={r"/*": {"origins": "*"}})

DATA_FILE = Path(__file__).resolve().parent / "users.json"
DATA_LOCK = threading.Lock()

mongo_available = False
users_collection = None
try:
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=800)
    client.admin.command('ping')
    db = client['teacher_assistant']
    users_collection = db['users']
    mongo_available = True
    print("已连接 MongoDB，登录服务使用 MongoDB 存储")
except (PyMongoError, ServerSelectionTimeoutError, Exception) as exc:
    print(f"MongoDB 不可用，登录服务使用本地 JSON 存储: {exc}")


def _load_users():
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def _save_users(users):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(users, file, ensure_ascii=False, indent=2)


def find_user(username):
    if mongo_available and users_collection is not None:
        return users_collection.find_one({"username": username})
    with DATA_LOCK:
        return next((user for user in _load_users() if user.get("username") == username), None)


def create_user(user):
    if mongo_available and users_collection is not None:
        users_collection.insert_one(user)
        return
    serializable_user = dict(user)
    created_at = serializable_user.get("created_at")
    if isinstance(created_at, datetime.datetime):
        serializable_user["created_at"] = created_at.isoformat()
    with DATA_LOCK:
        users = _load_users()
        users.append(serializable_user)
        _save_users(users)


def normalize_role(username, requested_role):
    normalized_username = (username or "").strip().lower()
    if normalized_username.startswith("admin"):
        return "admin"
    if requested_role in {"teacher", "student"}:
        return requested_role
    return "teacher"

@app.route('/register', methods=['POST'])
def register():
    """ 用户注册接口 """
    username = request.form.get('username')
    password = request.form.get('password')
    requested_role = request.form.get('role', 'teacher')

    if not username or not password:
        return jsonify({"success": False, "message": "用户名和密码不能为空"}), 400

    # 检查用户是否已存在
    if find_user(username):
        return jsonify({"success": False, "message": "该用户名已被注册"}), 409

    # 密码加密存储 (安全最佳实践)
    hashed_password = generate_password_hash(password)

    role = normalize_role(username, requested_role)

    new_user = {
        "username": username,
        "password": hashed_password,
        "role": role,
        "created_at": datetime.datetime.utcnow()
    }

    try:
        create_user(new_user)
        return jsonify({"success": True, "message": "注册成功，请登录"}), 201
    except Exception as e:
        print(f"注册错误: {e}")
        return jsonify({"success": False, "message": "注册失败，请稍后重试"}), 500

@app.route('/login', methods=['POST'])
def login():
    """ 用户登录接口 """
    username = request.form.get('username')
    password = request.form.get('password')
    
    print(f"收到登录请求: 用户名={username}")

    if not username or not password:
        return jsonify({"success": False, "message": "请输入用户名和密码"}), 400

    # 查找用户
    user = find_user(username)

    # 验证用户是否存在以及密码是否匹配
    if user and check_password_hash(user['password'], password):
        # 登录成功
        return jsonify({
            "success": True, 
            "message": "登录成功",
            "user": {
                "username": user['username'],
                "role": user.get('role', 'teacher'),
                "token": "fake-jwt-token-example" # 实际项目中建议换成真实的 JWT
            }
        })
    else:
        return jsonify({"success": False, "message": "用户名或密码错误"}), 401

if __name__ == '__main__':
    print("服务器启动中... 登录服务已开启")
    app.run(host='0.0.0.0', debug=False, port=5000)
