<template>
  <div class="assistant-page">
    <div class="assistant-topbar">
      <div>
        <h1>数字人学助</h1>
        <p>每次提问都会抓取当前共享屏幕的一帧，OCR 后交给学助回答，并支持连续追问。</p>
      </div>
      <div class="topbar-actions">
        <button class="action-btn" @click="reloadFrame">刷新界面</button>
        <router-link class="back-link" to="/">返回首页</router-link>
      </div>
    </div>

    <div class="assistant-stage">
      <iframe
        class="assistant-frame"
        :src="frameSrc"
        title="数字人学助"
        loading="eager"
      />

      <div class="overlay-chat-panel">
        <div class="overlay-toolbar">
          <button class="toolbar-icon-btn" @click="connectScreen">{{ stream ? '换屏' : '屏幕' }}</button>
          <button class="toolbar-icon-btn" @click="clearConversation">清空</button>
        </div>

        <div ref="messagesBox" class="overlay-messages">
          <div v-if="messages.length === 0" class="empty-state">暂无消息。开始对话吧！</div>
          <div v-for="message in messages" :key="message.id" class="overlay-message" :class="`overlay-message--${message.role}`">
            <div class="overlay-avatar">{{ message.role === 'user' ? 'S' : 'M' }}</div>
            <div class="overlay-bubble">
              <div class="overlay-text">{{ message.content }}</div>
            </div>
          </div>
        </div>

        <div class="overlay-source-block">
          <div class="source-tabs">
            <button class="source-tab">屏幕</button>
          </div>
          <div class="screen-preview-card" @click="connectScreen">
            <video v-if="stream" ref="screenPreviewVideo" class="screen-preview-video" autoplay playsinline muted></video>
            <div v-else class="screen-preview-placeholder">点击开始屏幕共享</div>
          </div>
        </div>
      </div>

      <div class="overlay-input-bar">
        <div class="overlay-state-pill">{{ loading ? '思考中' : (stream ? '已连接' : '空闲中') }}</div>
        <button class="round-btn round-btn--danger" @click="clearConversation">🎤</button>
        <button class="round-btn round-btn--warn" @click="connectScreen">✋</button>
        <textarea
          v-model="question"
          class="overlay-input"
          placeholder="输入您的消息..."
          rows="1"
          @keydown.enter.exact.prevent="askWithScreenshot"
        />
        <button class="send-btn" :disabled="loading" @click="askWithScreenshot">➤</button>
      </div>
    </div>

    <video ref="screenVideo" class="hidden-video" autoplay playsinline muted></video>
    <canvas ref="captureCanvas" class="hidden-canvas"></canvas>
  </div>
</template>

<script>
import axios from 'axios'
import { getApiUrl } from '../config/api'

export default {
  name: 'DigitalStudyAssistant',
  data() {
    return {
      frameSrc: '/vtuber/?ts=' + Date.now(),
      stream: null,
      question: '',
      loading: false,
      messages: [],
      messageId: 0
    }
  },
  mounted() {
    localStorage.setItem('digitalAssistantEnabled', 'true')
  },
  beforeUnmount() {
    if (this.stream) {
      this.stream.getTracks().forEach(track => track.stop())
    }
  },
  methods: {
    reloadFrame() {
      this.frameSrc = '/vtuber/?ts=' + Date.now()
    },
    nextMessageId() {
      this.messageId += 1
      return this.messageId
    },
    pushMessage(role, content) {
      this.messages.push({ id: this.nextMessageId(), role, content })
      this.$nextTick(() => {
        const box = this.$refs.messagesBox
        if (box) box.scrollTop = box.scrollHeight
      })
    },
    clearConversation() {
      this.messages = []
      this.question = ''
    },
    async connectScreen() {
      try {
        const stream = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: false })
        this.stream = stream
        const hiddenVideo = this.$refs.screenVideo
        hiddenVideo.srcObject = stream
        await hiddenVideo.play()
        this.$nextTick(async () => {
          const preview = this.$refs.screenPreviewVideo
          if (preview) {
            preview.srcObject = stream
            await preview.play()
          }
        })
      } catch (error) {
        this.pushMessage('assistant', `屏幕连接失败：${error.message || '未知错误'}`)
      }
    },
    captureFrame() {
      if (!this.stream) throw new Error('请先连接屏幕')
      const previewVideo = this.$refs.screenPreviewVideo
      const hiddenVideo = this.$refs.screenVideo
      const video = (previewVideo && previewVideo.videoWidth > 0) ? previewVideo : hiddenVideo
      if (!video || !video.videoWidth || !video.videoHeight) {
        throw new Error('屏幕画面尚未准备好，请稍后再试')
      }
      const canvas = this.$refs.captureCanvas
      canvas.width = video.videoWidth
      canvas.height = video.videoHeight
      const ctx = canvas.getContext('2d')
      if (!ctx) throw new Error('无法创建截图画布')
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height)
      return canvas.toDataURL('image/png', 0.92)
    },
    async askWithScreenshot() {
      const currentQuestion = this.question.trim()
      if (!currentQuestion) return
      if (!this.stream) {
        this.pushMessage('assistant', '请先连接屏幕，再开始提问。')
        return
      }

      const history = this.messages
        .slice(-8)
        .map(item => ({ role: item.role === 'user' ? 'human' : 'ai', content: item.content }))

      try {
        this.loading = true
        this.pushMessage('user', currentQuestion)
        this.question = ''
        const screenshot = this.captureFrame()
        const response = await axios.post(
          getApiUrl('STUDY_ASSISTANT_SERVICE', 'ASK'),
          { question: currentQuestion, screenshot, history },
          { timeout: 180000 }
        )
        if (response.data?.success) {
          this.pushMessage('assistant', response.data.answer || '学助暂时没有返回内容。')
        } else {
          this.pushMessage('assistant', response.data?.details || response.data?.error || '调用失败')
        }
      } catch (error) {
        const message = error.response?.data?.details || error.response?.data?.error || error.message || '请求失败'
        this.pushMessage('assistant', message)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.assistant-page { min-height: 100vh; background: #0a1220; color: #fff; display: flex; flex-direction: column; }
.assistant-topbar { display:flex; justify-content:space-between; align-items:flex-start; gap:16px; padding:20px 24px 14px; background:rgba(6,12,24,.92); border-bottom:1px solid rgba(255,255,255,.08); }
.assistant-topbar h1 { margin:0 0 8px; font-size:28px; }
.assistant-topbar p { margin:0; color:rgba(255,255,255,.72); line-height:1.6; }
.topbar-actions { display:flex; gap:12px; align-items:center; }
.action-btn,.back-link { border:none; border-radius:12px; padding:10px 16px; cursor:pointer; text-decoration:none; font-size:14px; }
.action-btn { background:linear-gradient(135deg,#4a88ff,#6c63ff); color:#fff; }
.back-link { background:rgba(255,255,255,.08); color:#fff; }
.assistant-stage { position:relative; flex:1; min-height:0; overflow:hidden; }
.assistant-frame { width:100%; height:calc(100vh - 91px); border:0; display:block; background:#111; }
.overlay-chat-panel { position:absolute; left:0; top:0; bottom:0; width:290px; background:rgba(22,22,26,.92); border-right:1px solid rgba(255,255,255,.06); z-index:3; display:flex; flex-direction:column; }
.overlay-toolbar { display:flex; gap:10px; padding:14px 14px 10px; }
.toolbar-icon-btn { background:rgba(255,255,255,.08); color:#fff; border:none; border-radius:10px; padding:8px 12px; cursor:pointer; }
.overlay-messages { flex:1; overflow:auto; padding:10px 12px; }
.empty-state { color:rgba(255,255,255,.5); text-align:center; padding:32px 12px; }
.overlay-message { display:flex; gap:10px; margin-bottom:12px; align-items:flex-start; }
.overlay-avatar { width:28px; height:28px; border-radius:50%; background:#3b82f6; display:flex; align-items:center; justify-content:center; font-size:12px; flex:0 0 auto; }
.overlay-message--assistant .overlay-avatar { background:#22c55e; }
.overlay-bubble { background:rgba(255,255,255,.08); border-radius:12px; padding:10px 12px; max-width:210px; }
.overlay-text { white-space:pre-wrap; word-break:break-word; line-height:1.6; font-size:14px; }
.overlay-source-block { padding:12px; border-top:1px solid rgba(255,255,255,.06); }
.source-tabs { display:flex; gap:10px; margin-bottom:10px; }
.source-tab { background:rgba(255,255,255,.14); color:#fff; border:none; border-radius:10px; padding:8px 12px; }
.screen-preview-card { height:160px; border-radius:14px; background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.06); overflow:hidden; cursor:pointer; display:flex; align-items:center; justify-content:center; }
.screen-preview-video { width:100%; height:100%; object-fit:cover; display:block; }
.screen-preview-placeholder { color:rgba(255,255,255,.58); text-align:center; padding:0 16px; }
.overlay-input-bar { position:absolute; left:310px; right:18px; bottom:18px; z-index:4; display:flex; align-items:flex-end; gap:10px; background:rgba(34,34,40,.78); border:1px solid rgba(255,255,255,.08); backdrop-filter:blur(14px); border-radius:18px; padding:12px; }
.overlay-state-pill { min-width:78px; padding:10px 14px; border-radius:12px; background:linear-gradient(135deg,#7b57ff,#6c63ff); font-size:14px; text-align:center; }
.round-btn { width:48px; height:48px; border:none; border-radius:14px; color:#fff; cursor:pointer; font-size:20px; }
.round-btn--danger { background:#ef4444; }
.round-btn--warn { background:#f4be13; }
.overlay-input { flex:1; min-height:48px; max-height:110px; resize:none; border:none; outline:none; border-radius:14px; background:rgba(255,255,255,.08); color:#fff; padding:13px 14px; line-height:1.5; }
.overlay-input::placeholder { color:rgba(255,255,255,.4); }
.send-btn { width:48px; height:48px; border:none; border-radius:14px; background:#6c63ff; color:#fff; cursor:pointer; }
.send-btn:disabled { opacity:.6; cursor:not-allowed; }
.hidden-video,.hidden-canvas { position:fixed; opacity:0; pointer-events:none; width:1px; height:1px; }
@media (max-width:900px) { .assistant-topbar { flex-direction:column; } .assistant-frame { height:calc(100vh - 136px); } .overlay-chat-panel { width:230px; } .overlay-input-bar { left:242px; right:10px; bottom:10px; } }
</style>
