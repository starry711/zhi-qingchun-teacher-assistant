<template>
  <div v-if="showAssistant" class="global-assistant-root">
    <div v-if="panelOpen" class="assistant-dock" :class="{ 'assistant-dock--left': dockSide === 'left' }">
      <div class="assistant-dock__status-row">
        <button class="state-pill">{{ stream ? '已连接' : '空闲' }}</button>
        <button class="dock-icon-btn" :title="stream ? '重新连接屏幕' : '连接屏幕'" @click="connectScreen">⟲</button>
        <button class="dock-icon-btn" title="收起对话框" @click="panelOpen = false">⌄</button>
      </div>
      <div class="assistant-dock__input-row">
        <button class="dock-round-btn dock-round-btn--danger" title="清空对话" @click="clearConversation">🎤</button>
        <button class="dock-round-btn dock-round-btn--warn" title="连接屏幕" @click="connectScreen">✋</button>
        <textarea v-model="question" class="dock-input" placeholder="输入您的消息..." rows="1" />
        <button class="dock-send-btn" :disabled="loading" @click="askWithScreenshot">{{ loading ? '...' : '➤' }}</button>
      </div>
    </div>

    <transition name="panel-fade">
      <div v-if="false" class="assistant-panel" :class="{ 'assistant-panel--left': dockSide === 'left' }">
        <div class="panel-header">
          <div>
            <h3>数字人学助</h3>
            <p>{{ stream ? '已连接屏幕，可直接提问' : '请先连接屏幕授权当前窗口或整个桌面' }}</p>
          </div>
          <div class="panel-actions">
            <button class="mini-btn" @click="toggleDockSide">切到{{ dockSide === 'right' ? '左侧' : '右侧' }}</button>
            <button class="icon-btn" @click="panelOpen = false">×</button>
          </div>
        </div>

        <div class="toolbar-row">
          <button class="secondary-btn" @click="connectScreen">{{ stream ? '重新选择屏幕' : '连接屏幕' }}</button>
          <router-link class="toolbar-link" to="/digital-study-assistant">进入学助页</router-link>
        </div>

        <div ref="messagesContainer" class="messages-section">
          <div v-if="messages.length === 0" class="empty-chat-state">
            <div class="empty-chat-title">开始和数字人对话吧</div>
            <p>先连接屏幕，再输入你的问题。数字人会结合当前屏幕内容进行解答。</p>
          </div>

          <div v-for="message in messages" :key="message.id" class="message-row" :class="`message-row--${message.role}`">
            <div class="message-bubble" :class="`message-bubble--${message.role}`">
              <div class="message-label">{{ message.role === 'user' ? '学生' : '数字人学助' }}</div>
              <div class="message-text">{{ message.content }}</div>
              <details v-if="message.ocrText" class="ocr-details">
                <summary>查看本次识别到的屏幕文字</summary>
                <pre>{{ message.ocrText }}</pre>
              </details>
            </div>
          </div>

          <div v-if="loading" class="message-row message-row--assistant">
            <div class="message-bubble message-bubble--assistant message-bubble--thinking">
              <div class="message-label">数字人学助</div>
              <div class="thinking-dots"><span></span><span></span><span></span></div>
            </div>
          </div>
        </div>

        <div class="composer-section">
          <textarea v-model="question" class="question-input" placeholder="例如：这道题在考什么？这段代码是什么意思？" rows="4" />
          <div class="action-row">
            <button class="primary-btn" :disabled="loading" @click="askWithScreenshot">{{ loading ? '分析中...' : '向数字人提问' }}</button>
            <button class="secondary-btn" @click="clearConversation">清空对话</button>
          </div>
          <p class="status-line">{{ statusText }}</p>
        </div>
      </div>
    </transition>

    <div class="pet-shell" :class="{ 'pet-shell--left': dockSide === 'left', dragging: drag.dragging, 'pet-shell--interactive': panelOpen }" :style="floatingStyle" @mousedown="startDrag" @touchstart.passive="startTouchDrag">
      <div class="pet-frame-crop" @click="handlePetClick">
        <div class="pet-frame-wrap">
        <div v-if="vtuberState === 'loading'" class="pet-placeholder">
          <img :src="avatarImg" alt="数字人学助" class="pet-placeholder-avatar" />
          <span>加载中</span>
        </div>
        <iframe v-else-if="vtuberState === 'ready'" class="pet-frame" :src="vtuberSrc" title="Open-LLM-VTuber Pet" loading="lazy" @load="handleFrameLoad"></iframe>
        <div v-else class="pet-placeholder pet-placeholder--fallback">
          <img :src="avatarImg" alt="数字人学助" class="pet-placeholder-avatar" />
          <button class="pet-retry-btn" @click.stop="retryVtuber">重试</button>
        </div>
      </div>
      </div>
      <div class="pet-tag">学助</div>
    </div>

    <video ref="screenVideo" class="hidden-video" autoplay playsinline muted></video>
    <canvas ref="captureCanvas" class="hidden-canvas"></canvas>
  </div>
</template>

<script>
import axios from 'axios'
import avatarImg from '../../static/img/女生形象标签头像设计.png'
import { getApiUrl } from '../config/api'

export default {
  name: 'GlobalDigitalAssistant',
  data() {
    return {
      avatarImg,
      stream: null,
      panelOpen: false,
      question: '',
      loading: false,
      statusText: '点击头像展开数字人学助。',
      dockSide: 'right',
      vtuberState: 'fallback',
      vtuberSrc: '',
      vtuberTimer: null,
      messageId: 0,
      messages: [],
      drag: { dragging: false, moved: false, startX: 0, startY: 0, originX: 0, originY: 0, x: null, y: null }
    }
  },
  computed: {
    showAssistant() {
      return this.$route.path === '/digital-study-assistant' && localStorage.getItem('digitalAssistantEnabled') === 'true'
    },
    floatingStyle() {
      const style = {}
      if (this.drag.x !== null) {
        style.left = `${this.drag.x}px`
        style.right = 'auto'
      }
      if (this.drag.y !== null) {
        style.top = `${this.drag.y}px`
        style.bottom = 'auto'
      }
      return style
    }
  },
  mounted() {
    if (this.showAssistant) {
      this.loadVtuber()
    }
  },
  watch: {
    '$route.path'() {
      if (this.showAssistant && !this.vtuberSrc) {
        this.loadVtuber()
      }
      if (!this.showAssistant) {
        this.panelOpen = false
        this.vtuberSrc = ''
        this.vtuberState = 'fallback'
        this.clearVtuberTimer()
      }
    }
  },
  methods: {
    nextMessageId() {
      this.messageId += 1
      return this.messageId
    },
    pushMessage(role, content, extra = {}) {
      this.messages.push({ id: this.nextMessageId(), role, content, ...extra })
      this.$nextTick(() => {
        const box = this.$refs.messagesContainer
        if (box) box.scrollTop = box.scrollHeight
      })
    },
    handlePetClick() {
      if (this.drag.moved) {
        this.drag.moved = false
        return
      }
      this.panelOpen = !this.panelOpen
    },
    toggleDockSide() {
      this.dockSide = this.dockSide === 'right' ? 'left' : 'right'
    },
    loadVtuber() {
      this.clearVtuberTimer()
      this.vtuberState = 'loading'
      this.vtuberSrc = `/vtuber/pet.html?ts=${Date.now()}`
      this.vtuberState = 'ready'
      this.vtuberTimer = window.setTimeout(() => {
        if (this.vtuberState === 'ready') {
          this.vtuberState = 'fallback'
        }
      }, 20000)
    },
    handleFrameLoad() {
      this.clearVtuberTimer()
    },
    retryVtuber() {
      this.loadVtuber()
      this.vtuberState = 'ready'
    },
    clearVtuberTimer() {
      if (this.vtuberTimer) {
        window.clearTimeout(this.vtuberTimer)
        this.vtuberTimer = null
      }
    },
    async connectScreen() {
      try {
        const stream = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: false })
        this.stream = stream
        const video = this.$refs.screenVideo
        video.srcObject = stream
        await video.play()
        this.statusText = '屏幕连接成功。现在可以直接向数字人提问。'
      } catch (error) {
        this.statusText = `屏幕连接失败：${error.message || '未知错误'}`
      }
    },
    captureFrame() {
      if (!this.stream) throw new Error('请先连接屏幕')
      const video = this.$refs.screenVideo
      const canvas = this.$refs.captureCanvas
      canvas.width = video.videoWidth || 1280
      canvas.height = video.videoHeight || 720
      canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height)
      return canvas.toDataURL('image/png', 0.92)
    },
    async askWithScreenshot() {
      const currentQuestion = this.question.trim()
      if (!currentQuestion) {
        this.statusText = '请先输入问题。'
        return
      }
      try {
        this.loading = true
        this.pushMessage('user', currentQuestion)
        this.question = ''
        const screenshot = this.captureFrame()
        this.statusText = '正在进行 OCR 与学助分析...'
        const response = await axios.post(getApiUrl('STUDY_ASSISTANT_SERVICE', 'ASK'), { question: currentQuestion, screenshot }, { timeout: 180000 })
        if (response.data?.success) {
          const answer = response.data.answer || '学助暂时没有返回内容。'
          this.pushMessage('assistant', answer, { ocrText: response.data.ocr_text || '' })
          this.statusText = '分析完成，可以继续提问。'
        } else {
          const message = response.data?.error || '调用失败'
          this.pushMessage('assistant', message)
          this.statusText = message
        }
      } catch (error) {
        const message = error.response?.data?.details || error.response?.data?.error || error.message || '请求失败'
        this.pushMessage('assistant', message)
        this.statusText = message
      } finally {
        this.loading = false
      }
    },
    clearConversation() {
      this.messages = []
      this.question = ''
      this.statusText = '已清空对话，可以重新提问。'
    },
    startDrag(event) {
      const rect = event.currentTarget.getBoundingClientRect()
      this.drag.dragging = true
      this.drag.moved = false
      this.drag.startX = event.clientX
      this.drag.startY = event.clientY
      this.drag.originX = rect.left
      this.drag.originY = rect.top
      window.addEventListener('mousemove', this.onDrag)
      window.addEventListener('mouseup', this.stopDrag)
    },
    startTouchDrag(event) {
      const touch = event.touches[0]
      const rect = event.currentTarget.getBoundingClientRect()
      this.drag.dragging = true
      this.drag.moved = false
      this.drag.startX = touch.clientX
      this.drag.startY = touch.clientY
      this.drag.originX = rect.left
      this.drag.originY = rect.top
      window.addEventListener('touchmove', this.onTouchDrag, { passive: false })
      window.addEventListener('touchend', this.stopTouchDrag)
    },
    onDrag(event) {
      if (!this.drag.dragging) return
      this.drag.moved = true
      this.updateDrag(this.drag.originX + event.clientX - this.drag.startX, this.drag.originY + event.clientY - this.drag.startY)
    },
    onTouchDrag(event) {
      if (!this.drag.dragging) return
      event.preventDefault()
      const touch = event.touches[0]
      this.drag.moved = true
      this.updateDrag(this.drag.originX + touch.clientX - this.drag.startX, this.drag.originY + touch.clientY - this.drag.startY)
    },
    updateDrag(x, y) {
      this.drag.x = Math.min(Math.max(12, x), window.innerWidth - 360)
      this.drag.y = Math.min(Math.max(12, y), window.innerHeight - 640)
      this.dockSide = this.drag.x < window.innerWidth / 2 ? 'left' : 'right'
    },
    stopDrag() {
      this.drag.dragging = false
      window.removeEventListener('mousemove', this.onDrag)
      window.removeEventListener('mouseup', this.stopDrag)
    },
    stopTouchDrag() {
      this.drag.dragging = false
      window.removeEventListener('touchmove', this.onTouchDrag)
      window.removeEventListener('touchend', this.stopTouchDrag)
    }
  },
  beforeUnmount() {
    if (this.stream) this.stream.getTracks().forEach(track => track.stop())
    this.clearVtuberTimer()
    this.stopDrag()
    this.stopTouchDrag()
  }
}
</script>

<style scoped>
.global-assistant-root{position:relative;z-index:50}.assistant-dock{position:fixed;right:18px;bottom:20px;z-index:68;width:min(440px,calc(100vw - 28px));padding:12px 14px;border-radius:24px;background:rgba(20,22,30,.58);backdrop-filter:blur(18px);border:1px solid rgba(255,255,255,.08);box-shadow:0 18px 48px rgba(0,0,0,.18)}.assistant-dock--left{left:18px;right:auto}.assistant-dock__status-row{display:flex;align-items:center;gap:10px;margin-bottom:10px}.state-pill{min-width:88px;padding:10px 16px;border:none;border-radius:18px;background:linear-gradient(135deg,#7b57ff,#6c63ff);color:#fff;font-size:15px;font-weight:700}.dock-icon-btn{width:40px;height:40px;border:none;border-radius:14px;background:rgba(255,255,255,.08);color:#fff;font-size:17px;cursor:pointer}.assistant-dock__input-row{display:flex;align-items:flex-end;gap:10px}.dock-round-btn{width:52px;height:52px;border:none;border-radius:16px;color:#fff;font-size:22px;cursor:pointer;flex:0 0 auto}.dock-round-btn--danger{background:#22c55e}.dock-round-btn--warn{background:#f4be13}.dock-input{flex:1;min-height:52px;max-height:108px;resize:none;border:none;border-radius:16px;background:rgba(255,255,255,.12);color:#fff;padding:14px 16px;font-size:16px;line-height:1.5}.dock-input::placeholder{color:rgba(255,255,255,.45)}.dock-send-btn{width:50px;height:50px;border:none;border-radius:16px;background:rgba(123,87,255,.92);color:#fff;font-size:20px;cursor:pointer;flex:0 0 auto}.assistant-panel{position:fixed;right:300px;bottom:40px;width:min(430px,calc(100vw - 330px));max-height:calc(100vh - 100px);overflow:auto;z-index:60;border-radius:24px;background:rgba(8,15,28,.92);border:1px solid rgba(255,255,255,.1);box-shadow:0 28px 60px rgba(0,0,0,.4);backdrop-filter:blur(18px)}.assistant-panel--left{left:300px;right:auto}.panel-header{display:flex;justify-content:space-between;gap:16px;padding:18px 20px 14px}.panel-actions{display:flex;gap:8px}.mini-btn,.icon-btn,.primary-btn,.secondary-btn,.toolbar-link,.pet-retry-btn{border:none}.mini-btn,.secondary-btn,.toolbar-link,.pet-retry-btn{border-radius:12px;background:rgba(255,255,255,.08);color:#fff;padding:10px 12px;text-decoration:none;cursor:pointer}.icon-btn{width:32px;height:32px;border-radius:50%;background:rgba(255,255,255,.08);color:#fff;font-size:22px;cursor:pointer}.toolbar-row{display:flex;gap:12px;padding:16px 20px 0}.messages-section{margin:18px 20px 0;max-height:300px;overflow:auto;padding-right:4px}.empty-chat-state{padding:18px;border-radius:18px;background:rgba(255,255,255,.04);border:1px dashed rgba(255,255,255,.12);color:rgba(255,255,255,.75)}.empty-chat-title{font-weight:700;margin-bottom:8px;color:#fff}.message-row{display:flex;margin-bottom:12px}.message-row--user{justify-content:flex-end}.message-row--assistant{justify-content:flex-start}.message-bubble{max-width:85%;padding:12px 14px;border-radius:16px;line-height:1.7}.message-bubble--user{background:linear-gradient(135deg,#4a88ff,#6c63ff);color:#fff;border-bottom-right-radius:6px}.message-bubble--assistant{background:rgba(255,255,255,.07);color:rgba(255,255,255,.92);border:1px solid rgba(255,255,255,.08);border-bottom-left-radius:6px}.message-label{font-size:12px;opacity:.8;margin-bottom:6px}.message-text{white-space:pre-wrap;word-break:break-word}.message-bubble--thinking{min-width:120px}.thinking-dots{display:flex;gap:6px;align-items:center;min-height:24px}.thinking-dots span{width:8px;height:8px;border-radius:50%;background:#9bbcff;animation:blink 1.2s infinite ease-in-out}.thinking-dots span:nth-child(2){animation-delay:.15s}.thinking-dots span:nth-child(3){animation-delay:.3s}.ocr-details{margin-top:8px}.ocr-details summary{cursor:pointer;font-size:12px;color:#9ecbff}.ocr-details pre{margin-top:8px;white-space:pre-wrap;word-break:break-word;background:rgba(0,0,0,.18);padding:10px;border-radius:10px;font-size:12px}.composer-section{padding:18px 20px 20px}.question-input{width:100%;min-height:108px;resize:vertical;border-radius:16px;border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.06);color:#fff;padding:14px 16px;line-height:1.6}.action-row{display:flex;gap:12px;margin-top:14px}.primary-btn{flex:1;padding:12px 16px;border-radius:14px;background:linear-gradient(135deg,#4a88ff,#6c63ff);color:#fff;font-weight:700;cursor:pointer}.status-line{margin-top:14px;color:#89c2ff}.pet-shell{position:fixed;right:6px;bottom:106px;z-index:70;width:290px;height:620px;cursor:grab;display:flex;flex-direction:column;align-items:center;pointer-events:none;background:transparent}.pet-shell--interactive{pointer-events:auto}.pet-shell--left{left:6px;right:auto}.pet-shell.dragging{cursor:grabbing;pointer-events:auto}.pet-frame-crop{position:relative;width:100%;height:100%;overflow:hidden;background:transparent;pointer-events:auto}.pet-frame-wrap{position:absolute;left:-112px;top:-18px;width:520px;height:760px;overflow:hidden;background:transparent;border:none;border-radius:0;box-shadow:none;pointer-events:auto;transform:scale(.94);transform-origin:top left}.pet-frame{width:100%;height:100%;border:0;display:block;background:transparent}.pet-placeholder{width:100%;height:100%;display:flex;flex-direction:column;justify-content:center;align-items:center;background:transparent;color:#fff}.pet-placeholder-avatar{width:120px;height:120px;border-radius:50%;object-fit:cover;margin-bottom:12px}.pet-tag{margin-top:-2px;background:rgba(8,15,28,.65);color:#fff;padding:6px 12px;border-radius:999px;font-size:12px;border:1px solid rgba(255,255,255,.12);pointer-events:auto}.hidden-video,.hidden-canvas{position:fixed;opacity:0;pointer-events:none;width:1px;height:1px}.panel-fade-enter-active,.panel-fade-leave-active{transition:all .2s ease}.panel-fade-enter-from,.panel-fade-leave-to{opacity:0;transform:translateY(12px) scale(.98)}@keyframes blink{0%,80%,100%{opacity:.35;transform:scale(.9)}40%{opacity:1;transform:scale(1)}}@media (max-width: 900px){.assistant-dock,.assistant-dock--left{left:12px;right:12px;bottom:16px;width:auto}.assistant-panel{right:16px;left:16px;bottom:16px;width:auto;max-height:56vh}.assistant-panel--left{left:16px;right:16px}.pet-shell,.pet-shell--left{width:184px;height:360px;right:0;left:auto;bottom:102px}.pet-frame-wrap{left:-86px;top:-10px;width:360px;height:520px;transform:scale(.88)}}
</style>
