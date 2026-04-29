<template>
  <div class="interview-room">
    <header class="room-topbar">
      <button type="button" class="ghost-action" @click="goBack">
        <el-icon><Back /></el-icon>
        <span>{{ reportMode ? '历史记录' : '返回' }}</span>
      </button>

      <div class="session-title">
        <span>面试通 AI Interview Room</span>
        <h1>{{ session?.targetPosition || 'AI 模拟面试' }}</h1>
      </div>

      <div class="session-meta" aria-label="面试状态">
        <span>{{ currentTechLabel }}</span>
        <span>{{ elapsedLabel }}</span>
        <span>第 {{ currentOrder }} / {{ session?.questionCount || 0 }} 题</span>
        <strong :class="{ done: finished }">{{ activeMainTab === 'report' ? '报告查看中' : (finished ? '已结束' : '进行中') }}</strong>
      </div>

      <button type="button" class="danger-action" :disabled="ending || !session || finished" @click="confirmEndInterview">
        <el-icon><Close /></el-icon>
        <span>结束面试</span>
      </button>
    </header>

    <main class="room-shell">
      <section class="interviewer-stage" aria-label="AI 面试官">
        <div class="stage-header">
          <div>
            <span class="eyebrow">AI Interviewer</span>
            <h2>数字面试官</h2>
          </div>
          <span class="status-pill" :class="{ online: avatarSession?.connected && !avatarError }">{{ avatarStatusText }}</span>
        </div>

        <div class="avatar-frame">
          <AvatarDigitalHumanPlayer
            :session="avatarSession"
            :loading="avatarLoading"
            :error="avatarError"
            @error="handleAvatarPlayerError"
          />
        </div>

        <article class="question-plate">
          <span>当前问题</span>
          <strong>{{ currentQuestion ? `第 ${currentQuestion.questionOrder} 题` : (finished ? '面试已完成' : '等待题目') }}</strong>
          <p>{{ currentQuestion?.content || (finished ? '可以进入报告页查看完整复盘。' : '题目加载后会显示在这里。') }}</p>
        </article>

        <div class="stage-controls">
          <button type="button" :class="{ active: activeMainTab === 'dialogue' }" @click="switchMainTab('dialogue')">
            <i class="fa-regular fa-comments"></i>
            对话
          </button>
          <button type="button" :class="{ active: activeLeftPanel === 'resume' }" @click="activeLeftPanel = activeLeftPanel === 'resume' ? 'interviewer' : 'resume'">
            <el-icon><Document /></el-icon>
            简历
          </button>
          <button type="button" :class="{ active: callMode }" :disabled="loadingSession" @click="callMode ? closeCallView() : openCallView()">
            <el-icon><VideoCamera /></el-icon>
            视频
          </button>
          <button type="button" :class="{ active: activeMainTab === 'report' }" :disabled="!canViewReport" @click="switchMainTab('report')">
            <i class="fa-regular fa-chart-bar"></i>
            报告
          </button>
        </div>
      </section>

      <section class="workspace" :class="{ 'report-active': activeMainTab === 'report', 'resume-open': activeLeftPanel === 'resume' }">
        <template v-if="activeMainTab === 'dialogue'">
          <section class="dialogue-column" aria-label="面试对话">
            <div class="dialogue-head">
              <div>
                <span class="eyebrow">Conversation</span>
                <h2>面试对话</h2>
              </div>
              <div class="progress-inline">
                <span>{{ session?.answeredCount || 0 }} / {{ session?.questionCount || 0 }}</span>
                <div><i :style="{ width: `${dialogueProgress}%` }"></i></div>
              </div>
            </div>

            <div class="messages" ref="messagesRef" aria-live="polite">
              <article v-if="loadingSession" class="system-card">
                <span class="loader"></span>
                <strong>正在载入 AI 面试</strong>
              </article>

              <article v-for="message in messages" :key="message.id" class="message" :class="message.role">
                <span class="message-avatar">{{ message.role === 'ai' ? 'AI' : '我' }}</span>
                <div class="message-bubble">
                  <strong v-if="message.role === 'ai'">{{ message.title }}</strong>
                  <p>{{ message.content }}</p>
                </div>
              </article>

              <article v-if="waitingAI" class="message ai">
                <span class="message-avatar">AI</span>
                <div class="typing">
                  <i></i><i></i><i></i>
                  <span>AI 面试官正在判断回答</span>
                </div>
              </article>

              <article v-if="finished && !waitingAI" class="system-card finished-card">
                <strong>面试已结束</strong>
                <p>报告已经生成，可以切换到报告页查看完整复盘。</p>
              </article>
            </div>

            <footer class="answer-composer">
              <div v-if="recording || transcribing" class="voice-live-card" :class="{ recording, transcribing }">
                <div class="voice-live-main">
                  <div class="voice-wave" :class="{ active: recording }" aria-hidden="true">
                    <i
                      v-for="(level, index) in voiceLevels"
                      :key="index"
                      :style="{ height: `${8 + level * 26}px`, opacity: String(0.32 + level * 0.68) }"
                    ></i>
                  </div>
                  <div>
                    <strong>{{ recording ? '正在语音输入' : '正在整理语音内容' }}</strong>
                    <span>{{ recognitionSupported ? '实时识别已开启' : '停止后会自动转写' }}</span>
                  </div>
                </div>
                <p>{{ voiceDisplayText }}</p>
              </div>

              <div class="input-bar">
                <el-input
                  v-model="draft"
                  :disabled="inputDisabled"
                  placeholder="输入你的回答，或点击麦克风语音输入..."
                  @keyup.enter="submitAnswer"
                />
                <button type="button" class="icon-action mic" :class="{ active: recording }" :disabled="inputDisabled || transcribing" @click="toggleRecord" title="语音输入">
                  <el-icon><Microphone /></el-icon>
                </button>
                <button type="button" class="icon-action send" :disabled="inputDisabled || !draft.trim()" @click="submitAnswer" title="发送回答">
                  <el-icon><Promotion /></el-icon>
                </button>
              </div>
            </footer>
          </section>

          <aside class="evidence-column" :class="{ expanded: activeLeftPanel === 'resume' }" aria-label="面试辅助信息">
            <section class="resume-card">
              <header>
                <div>
                  <span class="eyebrow">Resume Context</span>
                  <h2>简历展示</h2>
                  <p>{{ sessionResume?.originalFileName || session?.resumeFileName || '本场面试未选择简历' }}</p>
                </div>
                <button type="button" class="drawer-close" @click="activeLeftPanel = 'interviewer'" title="收起简历">
                  <el-icon><Close /></el-icon>
                </button>
              </header>

              <article v-if="resumeLoading" class="resume-state">
                <span class="loader"></span>
                <strong>正在载入简历</strong>
              </article>

              <article v-else-if="sessionResume" class="resume-readonly">
                <div class="resume-meta">
                  <span>岗位：{{ sessionResume.intentionJob || '-' }}</span>
                  <span>类型：{{ sessionResume.recruitmentType || '-' }}</span>
                  <span>城市：{{ sessionResume.intentionCity || '-' }}</span>
                  <span>薪资：{{ sessionResume.expectedSalary || '-' }}</span>
                </div>
                <section>
                  <strong>简历摘要</strong>
                  <p>{{ sessionResume.summary || '暂无摘要' }}</p>
                </section>
                <section>
                  <strong>解析内容</strong>
                  <pre>{{ sessionResume.content || '暂无可展示的解析内容' }}</pre>
                </section>
              </article>

              <article v-else class="resume-state">
                <el-icon><Document /></el-icon>
                <strong>{{ session?.resumeFileName ? '未找到对应简历' : '暂无简历' }}</strong>
                <p>{{ session?.resumeFileName ? '该简历可能已被删除，当前仅保留文件名。' : '创建面试时未绑定简历。' }}</p>
              </article>
            </section>

            <section class="coach-card">
              <span class="eyebrow">Answer Rhythm</span>
              <h3>作答节奏</h3>
              <ol>
                <li>先给结论，明确你的判断。</li>
                <li>补充项目例子，说明技术取舍。</li>
                <li>收束到结果、风险和改进。</li>
              </ol>
            </section>
          </aside>

          <section v-if="callMode" ref="videoDockRef" class="video-dock" :style="videoDockStyle" aria-label="可拖动视频模块">
            <header class="video-dock-head" @pointerdown="beginVideoDockDrag">
              <div>
                <strong>我的画面</strong>
                <span>{{ cameraStatusText }}</span>
              </div>
              <button type="button" @pointerdown.stop @click.stop="closeCallView" title="关闭视频">
                <el-icon><Close /></el-icon>
              </button>
            </header>
            <div class="camera-panel" :class="{ active: cameraActive }">
              <video v-show="cameraActive" ref="cameraVideoRef" autoplay muted playsinline></video>
              <div v-if="!cameraActive" class="camera-fallback">
                <el-icon><VideoCamera /></el-icon>
                <strong>{{ cameraError || '正在准备摄像头画面' }}</strong>
                <p>允许浏览器访问摄像头后，这里会显示你的实时人像。</p>
              </div>
            </div>
            <button type="button" class="resize-handle" @pointerdown="beginVideoDockResize" title="调整大小"></button>
          </section>
        </template>

        <section v-else class="report-page">
          <div v-if="summaryLoading || ending" class="report-loading-stage">
            <div class="report-loader-orbit"><span></span><span></span><span></span></div>
            <strong>{{ ending ? 'AI 正在生成更完整的面试报告' : '正在载入面试报告' }}</strong>
            <p>正在整理综合评分、优劣势、关键词覆盖和逐题复盘。</p>
          </div>

          <template v-else-if="summary">
            <section class="report-hero">
              <div class="report-score-panel">
                <div class="score-ring" :style="{ '--score': `${Math.min(100, Math.max(0, Math.round(summary.overallScore || 0)))}%` }">
                  <strong>{{ Math.round(summary.overallScore || 0) }}</strong>
                  <span>综合评分</span>
                </div>
                <div class="score-copy">
                  <span class="report-kicker">AI 面试诊断档案</span>
                  <h2>{{ session?.targetPosition || '模拟面试' }}复盘报告</h2>
                  <p>{{ summary.summary }}</p>
                </div>
              </div>
              <div class="report-overview-grid">
                <article>
                  <i class="fa-solid fa-list-check"></i>
                  <span>答题完成度</span>
                  <strong>{{ Math.round(summary.completionRate || 0) }}%</strong>
                  <div class="metric-track"><b :style="{ width: `${Math.round(summary.completionRate || 0)}%` }"></b></div>
                </article>
                <article>
                  <i class="fa-solid fa-chart-simple"></i>
                  <span>回答平均分</span>
                  <strong>{{ Math.round(summary.averageAnswerScore || 0) }}</strong>
                  <div class="metric-track"><b :style="{ width: `${Math.round(summary.averageAnswerScore || 0)}%` }"></b></div>
                </article>
                <article>
                  <i class="fa-solid fa-wave-square"></i>
                  <span>表达稳定度</span>
                  <strong>{{ Math.round(summary.expressionScore || 0) }}</strong>
                  <div class="metric-track"><b :style="{ width: `${Math.round(summary.expressionScore || 0)}%` }"></b></div>
                </article>
                <article>
                  <i class="fa-solid fa-bullseye"></i>
                  <span>关键词覆盖</span>
                  <strong>{{ Math.round(summary.keywordCoverageScore || 0) }}%</strong>
                  <div class="metric-track"><b :style="{ width: `${Math.round(summary.keywordCoverageScore || 0)}%` }"></b></div>
                </article>
              </div>
            </section>

            <section class="report-meta-row">
              <div><span>目标岗位</span><strong>{{ session?.targetPosition || '-' }}</strong></div>
              <div><span>技术栈画像</span><strong>{{ (summary.techStacks || session?.techStacks || []).join(' / ') || '-' }}</strong></div>
              <div><span>答题进度</span><strong>{{ summary.answeredQuestions }}/{{ summary.totalQuestions }}</strong></div>
              <div><span>面试用时</span><strong>{{ formatDuration(summary.durationSeconds || 0) }}</strong></div>
            </section>

            <section class="report-section-grid">
              <article class="report-section-card strength-card">
                <div class="section-card-head"><i class="fa-solid fa-star"></i><h3>优势亮点</h3></div>
                <ul><li v-for="item in summary.strengths" :key="item">{{ item }}</li></ul>
              </article>
              <article class="report-section-card weakness-card">
                <div class="section-card-head"><i class="fa-solid fa-triangle-exclamation"></i><h3>风险短板</h3></div>
                <ul><li v-for="item in summary.weaknesses" :key="item">{{ item }}</li></ul>
              </article>
              <article class="report-section-card action-card">
                <div class="section-card-head"><i class="fa-solid fa-route"></i><h3>下一轮训练</h3></div>
                <ul><li v-for="item in summary.suggestions" :key="item">{{ item }}</li></ul>
              </article>
            </section>

            <section class="question-review-section">
              <div class="section-head">
                <span class="report-kicker">Question Playback</span>
                <h3>逐题复盘时间线</h3>
                <p>沿着面试过程回看每一次回答的得分、关键词命中和补强方向。</p>
              </div>

              <article v-for="review in summary.questionReviews || []" :key="`${review.questionId}-${review.questionOrder}`" class="review-card">
                <div class="review-top">
                  <div>
                    <span class="review-order">第 {{ review.questionOrder || '-' }} 题 · {{ review.questionType || 'QUESTION' }}</span>
                    <h4>{{ review.questionContent || '题目内容暂无记录' }}</h4>
                  </div>
                  <div class="review-score"><strong>{{ Math.round(review.score || 0) }}</strong><span>本题得分</span></div>
                </div>
                <div class="review-meta">
                  <span>作答时长：{{ formatDuration(review.duration || 0) }}</span>
                  <span>表达信心：{{ review.confidenceLevel || 0 }}/10</span>
                </div>
                <div class="review-answer">
                  <span>候选人回答摘要</span>
                  <p>{{ review.answerContent || '未作答' }}</p>
                </div>
                <p v-if="review.feedbackSummary" class="review-summary">{{ review.feedbackSummary }}</p>
                <div class="review-columns">
                  <section><h5>回答做得好</h5><ul><li v-for="item in review.strengths || []" :key="item">{{ item }}</li></ul></section>
                  <section><h5>还需要补充</h5><ul><li v-for="item in review.weaknesses || []" :key="item">{{ item }}</li></ul></section>
                  <section><h5>下一步建议</h5><ul><li v-for="item in review.suggestions || []" :key="item">{{ item }}</li></ul></section>
                </div>
                <div class="keyword-row">
                  <div><span>命中关键词</span><p>{{ (review.hitKeywords || []).join('、') || '暂无' }}</p></div>
                  <div><span>缺失关键词</span><p>{{ (review.missingKeywords || []).join('、') || '暂无' }}</p></div>
                </div>
              </article>
            </section>
          </template>

          <article v-else class="report-empty">
            <strong>当前还没有可展示的报告</strong>
            <p>完成面试后，这里会显示完整的评估结果与逐题复盘。</p>
          </article>
        </section>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { onBeforeRouteLeave, useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Back, Close, Document, Microphone, Promotion, VideoCamera } from '@element-plus/icons-vue'
import aiInterviewApi, {
  type AIInterviewAvatarSession,
  type AIInterviewQuestion,
  type AIInterviewSession,
  type AIInterviewSummary
} from '@/api/aiInterview'
import resumeApi, { type UserResume } from '@/api/resumes'
import AvatarDigitalHumanPlayer from '@/components/AIInterview/AvatarDigitalHumanPlayer.vue'

interface ChatMessage {
  id: string
  role: 'ai' | 'user'
  title?: string
  content: string
}

interface VideoDockState {
  x: number
  y: number
  width: number
  height: number
}

const route = useRoute()
const router = useRouter()
const session = ref<AIInterviewSession | null>(null)
const currentQuestion = ref<AIInterviewQuestion | null>(null)
const summary = ref<AIInterviewSummary | null>(null)
const resumes = ref<UserResume[]>([])
const messages = ref<ChatMessage[]>([])
const draft = ref('')
const loadingSession = ref(true)
const resumeLoading = ref(false)
const waitingAI = ref(false)
const ending = ref(false)
const summaryLoading = ref(false)
const recording = ref(false)
const transcribing = ref(false)
const liveTranscript = ref('')
const interimTranscript = ref('')
const voiceLevels = ref<number[]>(Array.from({ length: 18 }, () => 0))
const avatarLoading = ref(false)
const avatarSpeaking = ref(false)
const avatarError = ref('')
const avatarSession = ref<AIInterviewAvatarSession | null>(null)
const activeLeftPanel = ref<'interviewer' | 'resume'>('interviewer')
const activeMainTab = ref<'dialogue' | 'report'>('dialogue')
const cameraVideoRef = ref<HTMLVideoElement | null>(null)
const messagesRef = ref<HTMLElement | null>(null)
const callMessagesRef = ref<HTMLElement | null>(null)
const videoDockRef = ref<HTMLElement | null>(null)
const videoDock = ref<VideoDockState>({ x: 24, y: 86, width: 330, height: 236 })
const pendingAvatarTexts = ref<string[]>([])
let startedAt = Date.now()
let elapsedTimer: number | undefined
const elapsedSeconds = ref(0)
let mediaRecorder: MediaRecorder | null = null
let audioChunks: Blob[] = []
let audioContext: AudioContext | null = null
let audioAnalyser: AnalyserNode | null = null
let audioSource: MediaStreamAudioSourceNode | null = null
let audioDataArray: Uint8Array<ArrayBuffer> | null = null
let audioAnimationFrame = 0
const cameraStream = ref<MediaStream | null>(null)
let speechRecognition: any = null
let keepSpeechRecognitionAlive = false
let speechRecognitionStarted = false
let avatarClosingPromise: Promise<void> | null = null
let pageExitHandled = false
const cameraError = ref('')
const voiceError = ref('')

let dockGesture:
  | {
      mode: 'drag' | 'resize'
      startX: number
      startY: number
      startDock: VideoDockState
      pointerId: number
    }
  | null = null

const interviewId = computed(() => Number(route.params.id))
const reportMode = computed(() => route.query.report === '1')
const finished = computed(() => session.value?.status === 'COMPLETED')
const inputDisabled = computed(() => loadingSession.value || waitingAI.value || finished.value || activeMainTab.value === 'report' || !currentQuestion.value)
const canViewReport = computed(() => finished.value)
const callMode = computed(() => route.query.view === 'call')
const cameraActive = computed(() => Boolean(cameraStream.value))
const cameraStatusText = computed(() => {
  if (cameraActive.value) return '摄像头已接通'
  if (cameraError.value) return cameraError.value
  return '等待授权'
})
const currentTechLabel = computed(() => session.value?.techStacks?.slice(0, 2).join(' / ') || session.value?.targetPosition || 'AI 面试')
const currentOrder = computed(() => currentQuestion.value?.questionOrder || Math.min((session.value?.answeredCount || 0) + 1, session.value?.questionCount || 0))
const dialogueProgress = computed(() => {
  const total = session.value?.questionCount || 0
  if (!total) return 0
  return Math.min(100, Math.round(((session.value?.answeredCount || 0) / total) * 100))
})
const avatarStatusText = computed(() => {
  if (avatarLoading.value) return '数字人连接中'
  if (avatarError.value) return avatarError.value
  if (avatarSession.value?.connected) return avatarSpeaking.value ? '数字人播报中' : '数字人在线'
  return avatarSession.value?.message || '数字人未启用'
})
const sessionResume = computed(() => {
  const fileName = session.value?.resumeFileName?.trim()
  if (!fileName) return null
  return resumes.value.find((resume) => resume.originalFileName === fileName || resume.fileName === fileName) || null
})
const elapsedLabel = computed(() => {
  const minutes = Math.floor(elapsedSeconds.value / 60)
  const seconds = elapsedSeconds.value % 60
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
})
const recognitionSupported = computed(() => {
  if (typeof window === 'undefined') return false
  const speechApi = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition
  return Boolean(speechApi)
})
const voiceDisplayText = computed(() => {
  const merged = [liveTranscript.value, interimTranscript.value].filter(Boolean).join('').trim()
  if (merged) return merged
  return recording.value ? '正在聆听，请开始说话...' : '语音已结束，正在生成文字...'
})
const videoDockStyle = computed(() => ({
  transform: `translate3d(${videoDock.value.x}px, ${videoDock.value.y}px, 0)`,
  width: `${videoDock.value.width}px`,
  height: `${videoDock.value.height}px`
}))

const formatDuration = (seconds?: number) => {
  const totalSeconds = Number(seconds || 0)
  if (totalSeconds <= 0) return '0 秒'
  if (totalSeconds < 60) return `${totalSeconds} 秒`
  const minutes = Math.floor(totalSeconds / 60)
  const remainSeconds = totalSeconds % 60
  return remainSeconds ? `${minutes} 分 ${remainSeconds} 秒` : `${minutes} 分钟`
}

const clampVideoDock = (dock: VideoDockState) => {
  const maxWidth = Math.max(260, window.innerWidth - 32)
  const maxHeight = Math.max(180, window.innerHeight - 120)
  const width = Math.min(Math.max(dock.width, 260), Math.min(620, maxWidth))
  const height = Math.min(Math.max(dock.height, 180), Math.min(420, maxHeight))
  return {
    width,
    height,
    x: Math.min(Math.max(dock.x, 12), Math.max(12, window.innerWidth - width - 12)),
    y: Math.min(Math.max(dock.y, 74), Math.max(74, window.innerHeight - height - 12))
  }
}

const moveVideoDock = (event: PointerEvent) => {
  if (!dockGesture) return
  const deltaX = event.clientX - dockGesture.startX
  const deltaY = event.clientY - dockGesture.startY
  if (dockGesture.mode === 'drag') {
    videoDock.value = clampVideoDock({
      ...dockGesture.startDock,
      x: dockGesture.startDock.x + deltaX,
      y: dockGesture.startDock.y + deltaY
    })
    return
  }
  videoDock.value = clampVideoDock({
    ...dockGesture.startDock,
    width: dockGesture.startDock.width + deltaX,
    height: dockGesture.startDock.height + deltaY
  })
}

const endVideoDockGesture = () => {
  dockGesture = null
  window.removeEventListener('pointermove', moveVideoDock)
  window.removeEventListener('pointerup', endVideoDockGesture)
}

const beginVideoDockGesture = (event: PointerEvent, mode: 'drag' | 'resize') => {
  if (event.button !== 0) return
  dockGesture = {
    mode,
    startX: event.clientX,
    startY: event.clientY,
    startDock: { ...videoDock.value },
    pointerId: event.pointerId
  }
  ;(event.currentTarget as HTMLElement).setPointerCapture?.(event.pointerId)
  window.addEventListener('pointermove', moveVideoDock)
  window.addEventListener('pointerup', endVideoDockGesture)
}

const beginVideoDockDrag = (event: PointerEvent) => beginVideoDockGesture(event, 'drag')
const beginVideoDockResize = (event: PointerEvent) => beginVideoDockGesture(event, 'resize')
const handleWindowResize = () => {
  videoDock.value = clampVideoDock(videoDock.value)
}

const resetVoiceLevels = () => {
  voiceLevels.value = voiceLevels.value.map(() => 0)
}

const stopVoiceLevelMeter = () => {
  if (audioAnimationFrame) {
    cancelAnimationFrame(audioAnimationFrame)
    audioAnimationFrame = 0
  }
  audioSource?.disconnect()
  audioSource = null
  audioAnalyser = null
  audioDataArray = null
  if (audioContext) {
    void audioContext.close().catch(() => undefined)
    audioContext = null
  }
  resetVoiceLevels()
}

const startVoiceLevelMeter = (stream: MediaStream) => {
  stopVoiceLevelMeter()
  const AudioContextCtor = window.AudioContext || (window as any).webkitAudioContext
  if (!AudioContextCtor) return

  audioContext = new AudioContextCtor()
  audioAnalyser = audioContext.createAnalyser()
  audioAnalyser.fftSize = 512
  audioAnalyser.smoothingTimeConstant = 0.72
  audioDataArray = new Uint8Array(audioAnalyser.frequencyBinCount) as Uint8Array<ArrayBuffer>
  audioSource = audioContext.createMediaStreamSource(stream)
  audioSource.connect(audioAnalyser)

  const tick = () => {
    if (!audioAnalyser || !audioDataArray) return
    audioAnalyser.getByteFrequencyData(audioDataArray)
    const nextLevels = voiceLevels.value.map((_, index, list) => {
      const start = Math.floor((index / list.length) * audioDataArray!.length)
      const end = Math.max(start + 1, Math.floor(((index + 1) / list.length) * audioDataArray!.length))
      let sum = 0
      for (let cursor = start; cursor < end; cursor += 1) {
        sum += audioDataArray![cursor]
      }
      const average = sum / (end - start) / 255
      return Math.min(1, Math.pow(average, 0.72) * 1.9)
    })
    voiceLevels.value = nextLevels
    audioAnimationFrame = requestAnimationFrame(tick)
  }

  tick()
}

const scrollToBottom = async () => {
  await nextTick()
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
  if (callMessagesRef.value) {
    callMessagesRef.value.scrollTop = callMessagesRef.value.scrollHeight
  }
}

const pushMessage = (role: 'ai' | 'user', content: string, title = role === 'ai' ? '面试官' : '') => {
  messages.value.push({ id: `${Date.now()}-${messages.value.length}`, role, title, content })
  if (role === 'ai') {
    enqueueAvatarSpeech(content)
  }
  scrollToBottom()
}

const enqueueAvatarSpeech = (content: string) => {
  const text = content.trim()
  if (!text) return
  pendingAvatarTexts.value.push(text)
  flushAvatarQueue()
}

const flushAvatarQueue = async () => {
  if (avatarLoading.value || avatarSpeaking.value || !avatarSession.value?.connected || !pendingAvatarTexts.value.length) {
    return
  }
  avatarSpeaking.value = true
  try {
    while (pendingAvatarTexts.value.length && avatarSession.value?.connected) {
      const text = pendingAvatarTexts.value.shift()
      if (!text) continue
      await aiInterviewApi.speakAvatar(interviewId.value, { text })
    }
  } catch (error: any) {
    avatarError.value = error?.message || '数字人播报失败'
  } finally {
    avatarSpeaking.value = false
  }
}

const initAvatarSession = async () => {
  avatarLoading.value = true
  avatarError.value = ''
  try {
    const data = await aiInterviewApi.initAvatarSession(interviewId.value)
    avatarSession.value = data
    if (!data.enabled || !data.connected) {
      avatarError.value = data.message || '数字人暂未启用'
      return
    }
    await flushAvatarQueue()
  } catch (error: any) {
    avatarSession.value = null
    avatarError.value = error?.message || '数字人连接失败'
  } finally {
    avatarLoading.value = false
  }
}

const handleAvatarPlayerError = (message: string) => {
  avatarError.value = message
}

const closeAvatarSession = async () => {
  if (!avatarSession.value?.connected) return
  if (avatarClosingPromise) {
    await avatarClosingPromise
    return
  }
  avatarClosingPromise = aiInterviewApi.stopAvatarSession(interviewId.value)
    .catch(() => undefined)
    .then(() => {
      avatarSession.value = null
      pendingAvatarTexts.value = []
    })
    .finally(() => {
      avatarClosingPromise = null
    })
  await avatarClosingPromise
}

const handlePageExit = () => {
  if (pageExitHandled || !avatarSession.value?.connected) return
  pageExitHandled = true
  aiInterviewApi.stopAvatarSessionOnPageExit(interviewId.value)
  avatarSession.value = null
  pendingAvatarTexts.value = []
}

const goBack = async () => {
  if (!reportMode.value && !finished.value && session.value) {
    try {
      await ElMessageBox.confirm(
        '面试还未结束，是否需要退出当前页面？退出后将关闭本场数字人会话。',
        '退出确认',
        { confirmButtonText: '确认退出', cancelButtonText: '继续面试', type: 'warning' }
      )
    } catch {
      return
    }
  }
  await closeAvatarSession()
  if (reportMode.value) {
    router.push('/user/history')
    return
  }
  if (window.history.length > 1) {
    router.back()
    return
  }
  router.push('/user/interview/ai/create')
}

const switchMainTab = async (tab: 'dialogue' | 'report') => {
  if (tab === 'report') {
    if (!canViewReport.value) {
      ElMessage.info('请先完成面试，再查看完整报告')
      return
    }
    activeMainTab.value = 'report'
    if (!summary.value && finished.value) {
      await openSummary()
    }
    return
  }
  activeMainTab.value = 'dialogue'
}

const loadInterview = async () => {
  loadingSession.value = true
  try {
    let data = await aiInterviewApi.getInterview(interviewId.value)
    if (!reportMode.value && data.status !== 'IN_PROGRESS' && data.status !== 'COMPLETED') {
      data = await aiInterviewApi.startInterview(interviewId.value)
    }
    session.value = data
    currentQuestion.value = data.currentQuestion || null
    startedAt = Date.now()
    messages.value = []
    pendingAvatarTexts.value = []
    initAvatarSession()
    if (data.openingMessage) {
      pushMessage('ai', data.openingMessage, '开场')
    }
    if (currentQuestion.value) {
      pushMessage('ai', currentQuestion.value.content, `第 ${currentQuestion.value.questionOrder} 题`)
    }
    if (reportMode.value) {
      if (data.status !== 'COMPLETED') {
        ElMessage.warning('该场面试还没有生成最终报告，已为你切回继续面试页面')
        router.replace(`/user/interview/ai/session/${interviewId.value}`)
        return
      }
      activeMainTab.value = 'report'
      await openSummary()
      return
    }
    if (data.status === 'COMPLETED') {
      await openSummary()
      return
    }
  } catch (error: any) {
    ElMessage.error(error?.message || '面试载入失败')
  } finally {
    loadingSession.value = false
  }
}

const loadResumes = async () => {
  resumeLoading.value = true
  try {
    resumes.value = await resumeApi.listResumes()
  } catch (error: any) {
    ElMessage.error(error?.message || '简历载入失败')
  } finally {
    resumeLoading.value = false
  }
}

const submitAnswer = async () => {
  const content = draft.value.trim()
  if (!content || !currentQuestion.value || !session.value) return
  const questionId = currentQuestion.value.questionId
  draft.value = ''
  pushMessage('user', content)
  waitingAI.value = true
  try {
    const result = await aiInterviewApi.submitAnswer(session.value.interviewId, questionId, {
      content,
      inputMode: 'TEXT',
      duration: elapsedSeconds.value
    })
    if (result.interviewerReply) {
      pushMessage('ai', result.interviewerReply)
    }
    session.value.answeredCount += 1
    if (result.interviewCompleted || result.nextAction === 'END') {
      session.value.status = 'COMPLETED'
      currentQuestion.value = null
      await closeAvatarSession()
      activeMainTab.value = 'report'
      await openSummary()
      return
    }
    currentQuestion.value = result.nextQuestion || await aiInterviewApi.getNextQuestion(session.value.interviewId)
  } catch (error: any) {
    ElMessage.error(error?.message || '提交回答失败，请稍后重试')
  } finally {
    waitingAI.value = false
  }
}

const confirmEndInterview = async () => {
  if (!session.value || finished.value) return
  const remaining = Math.max(0, (session.value.questionCount || 0) - (session.value.answeredCount || 0))
  try {
    await ElMessageBox.confirm(
      remaining > 0 ? `还有 ${remaining} 道题没有回答完，是否结束并生成当前进度的面试报告？` : '是否结束面试并生成报告？',
      '结束面试确认',
      { confirmButtonText: '结束面试', cancelButtonText: '继续作答', type: remaining > 0 ? 'warning' : 'success' }
    )
    ending.value = true
    activeMainTab.value = 'report'
    summaryLoading.value = true
    summary.value = await aiInterviewApi.endInterview(session.value.interviewId)
    session.value.status = 'COMPLETED'
    currentQuestion.value = null
    await closeAvatarSession()
  } catch {
    activeMainTab.value = 'dialogue'
  } finally {
    ending.value = false
    summaryLoading.value = false
  }
}

const openSummary = async () => {
  if (!session.value) return
  summaryLoading.value = true
  try {
    summary.value = await aiInterviewApi.getSummary(session.value.interviewId)
  } catch {
    summary.value = await aiInterviewApi.endInterview(session.value.interviewId)
  } finally {
    summaryLoading.value = false
  }
}

const syncCameraVideo = async () => {
  await nextTick()
  if (!cameraVideoRef.value || !cameraStream.value) return
  cameraVideoRef.value.srcObject = cameraStream.value
  try {
    await cameraVideoRef.value.play()
  } catch {
    // Ignore autoplay failures while video element is mounting.
  }
}

const stopCameraPreview = () => {
  cameraStream.value?.getTracks().forEach((track) => track.stop())
  cameraStream.value = null
  if (cameraVideoRef.value) {
    cameraVideoRef.value.srcObject = null
  }
}

const startCameraPreview = async () => {
  if (cameraStream.value) {
    await syncCameraVideo()
    return
  }
  if (!navigator.mediaDevices?.getUserMedia) {
    cameraError.value = '当前浏览器不支持摄像头调用'
    return
  }
  try {
    cameraError.value = ''
    cameraStream.value = await navigator.mediaDevices.getUserMedia({
      video: {
        facingMode: 'user',
        width: { ideal: 960 },
        height: { ideal: 540 }
      },
      audio: false
    })
    await syncCameraVideo()
  } catch (error: any) {
    cameraError.value = error?.message || '摄像头调用失败'
  }
}

const openCallView = async () => {
  voiceError.value = ''
  videoDock.value = clampVideoDock(videoDock.value)
  const nextQuery = { ...route.query, view: 'call' }
  await router.replace({ path: route.path, query: nextQuery }).catch(() => undefined)
  await Promise.allSettled([
    startCameraPreview(),
    !finished.value && !loadingSession.value ? startVoiceCapture(true) : Promise.resolve()
  ])
}

const closeCallView = () => {
  const nextQuery = { ...route.query }
  delete nextQuery.view
  router.replace({ path: route.path, query: nextQuery }).catch(() => undefined)
}

const syncDraftWithTranscript = () => {
  const merged = [liveTranscript.value, interimTranscript.value].filter(Boolean).join('').trim()
  if (merged) {
    draft.value = merged
  }
}

const buildRecognitionLanguage = () => {
  const language = (session.value?.interviewLanguage || '').toLowerCase()
  if (language.startsWith('en')) return 'en-US'
  if (language.startsWith('ja')) return 'ja-JP'
  return 'zh-CN'
}

const ensureSpeechRecognition = () => {
  if (speechRecognition || typeof window === 'undefined') return speechRecognition
  const SpeechRecognitionCtor = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition
  if (!SpeechRecognitionCtor) return null

  speechRecognition = new SpeechRecognitionCtor()
  speechRecognition.continuous = true
  speechRecognition.interimResults = true
  speechRecognition.lang = buildRecognitionLanguage()

  speechRecognition.onstart = () => {
    speechRecognitionStarted = true
  }

  speechRecognition.onresult = (event: any) => {
    let finalChunk = ''
    let interimChunk = ''

    for (let index = event.resultIndex; index < event.results.length; index += 1) {
      const transcript = event.results[index]?.[0]?.transcript || ''
      if (event.results[index].isFinal) {
        finalChunk += transcript
      } else {
        interimChunk += transcript
      }
    }

    if (finalChunk.trim()) {
      liveTranscript.value = `${liveTranscript.value}${finalChunk}`.trim()
    }
    interimTranscript.value = interimChunk.trim()
    syncDraftWithTranscript()
  }

  speechRecognition.onerror = (event: any) => {
    if (event?.error === 'aborted' || event?.error === 'no-speech') return
    ElMessage.warning('实时语音识别暂时不可用，停止录音后会自动转写')
  }

  speechRecognition.onend = () => {
    speechRecognitionStarted = false
    if (recording.value && keepSpeechRecognitionAlive) {
      try {
        speechRecognition.lang = buildRecognitionLanguage()
        speechRecognition.start()
      } catch {
        // Ignore restart failures and keep recorder working.
      }
    }
  }

  return speechRecognition
}

const startSpeechRecognition = () => {
  const recognition = ensureSpeechRecognition()
  if (!recognition) return
  keepSpeechRecognitionAlive = true
  recognition.lang = buildRecognitionLanguage()
  try {
    recognition.start()
  } catch {
    // Ignore duplicate start calls while recognition is already active.
  }
}

const stopSpeechRecognition = () => {
  keepSpeechRecognitionAlive = false
  if (!speechRecognition || !speechRecognitionStarted) return
  try {
    speechRecognition.stop()
  } catch {
    // Ignore stop failures during teardown.
  }
}

const stopVoiceCapture = () => {
  stopSpeechRecognition()
  stopVoiceLevelMeter()
  if (mediaRecorder && recording.value) {
    mediaRecorder.stop()
  }
  recording.value = false
}

const startVoiceCapture = async (silent = false) => {
  if (recording.value || transcribing.value) return
  voiceError.value = ''
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    audioChunks = []
    liveTranscript.value = draft.value.trim()
    interimTranscript.value = ''
    startVoiceLevelMeter(stream)
    mediaRecorder = new MediaRecorder(stream)
    mediaRecorder.ondataavailable = (event) => {
      if (event.data.size > 0) audioChunks.push(event.data)
    }
    mediaRecorder.onstop = async () => {
      stream.getTracks().forEach((track) => track.stop())
      const blob = new Blob(audioChunks, { type: 'audio/webm' })
      const file = new File([blob], 'answer.webm', { type: 'audio/webm' })
      transcribing.value = true
      try {
        const result = await aiInterviewApi.transcribeAudio(file, session.value?.interviewLanguage)
        const transcript = (result.transcript || '').trim()
        if (transcript) {
          liveTranscript.value = transcript
          draft.value = transcript
        }
      } catch (error: any) {
        ElMessage.error(error?.message || '语音识别失败')
      } finally {
        interimTranscript.value = ''
        transcribing.value = false
        stopVoiceLevelMeter()
      }
    }
    mediaRecorder.start()
    startSpeechRecognition()
    recording.value = true
  } catch (error: any) {
    stopVoiceLevelMeter()
    voiceError.value = error?.message || '麦克风权限未开启'
    if (!silent) {
      ElMessage.error('无法访问麦克风，请检查浏览器权限')
    }
  }
}

const toggleRecord = async () => {
  if (recording.value) {
    stopVoiceCapture()
    return
  }
  await startVoiceCapture()
}

watch(
  callMode,
  (enabled) => {
    if (enabled) {
      nextTick(syncCameraVideo)
      return
    }
    stopCameraPreview()
    if (recording.value) {
      stopVoiceCapture()
    }
  },
  { immediate: true }
)

watch(
  [activeMainTab, finished],
  ([tab, interviewFinished]) => {
    if ((tab === 'report' || interviewFinished) && callMode.value) {
      closeCallView()
    }
  }
)

watch(
  loadingSession,
  async (loading) => {
    if (!loading && callMode.value && !recording.value && !finished.value) {
      await startVoiceCapture(true)
    }
  }
)

onMounted(() => {
  activeMainTab.value = reportMode.value ? 'report' : 'dialogue'
  loadInterview()
  loadResumes()
  window.addEventListener('pagehide', handlePageExit)
  window.addEventListener('beforeunload', handlePageExit)
  window.addEventListener('resize', handleWindowResize)
  elapsedTimer = window.setInterval(() => {
    elapsedSeconds.value = Math.floor((Date.now() - startedAt) / 1000)
  }, 1000)
})

onBeforeRouteLeave(async () => {
  stopCameraPreview()
  await closeAvatarSession()
})

onUnmounted(() => {
  window.removeEventListener('pagehide', handlePageExit)
  window.removeEventListener('beforeunload', handlePageExit)
  window.removeEventListener('resize', handleWindowResize)
  if (elapsedTimer) window.clearInterval(elapsedTimer)
  endVideoDockGesture()
  stopCameraPreview()
  stopSpeechRecognition()
  stopVoiceLevelMeter()
  if (mediaRecorder && recording.value) mediaRecorder.stop()
  void closeAvatarSession()
})
</script>

<style scoped>
:global(body) {
  margin: 0;
  background: #f4efe6;
}

* {
  box-sizing: border-box;
}

.interview-room {
  --page: #f4efe6;
  --surface: #fffaf0;
  --surface-strong: #fffdf6;
  --ink: #171b18;
  --muted: #66706a;
  --soft: rgba(23, 27, 24, 0.06);
  --line: rgba(23, 27, 24, 0.12);
  --accent: #e85d2a;
  --accent-soft: rgba(232, 93, 42, 0.14);
  --teal: #0f8f83;
  --danger: #b3261e;
  --shadow: 0 22px 54px rgba(41, 35, 26, 0.12);
  min-height: 100vh;
  color: var(--ink);
  font-family: "Inter", "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif;
  background:
    linear-gradient(90deg, rgba(23, 27, 24, 0.035) 1px, transparent 1px) 0 0 / 34px 34px,
    radial-gradient(circle at 82% 14%, rgba(15, 143, 131, 0.1), transparent 26%),
    linear-gradient(135deg, #f7f1e7 0%, #eee6da 100%);
}

.room-topbar {
  position: sticky;
  top: 0;
  z-index: 30;
  min-height: 72px;
  display: grid;
  grid-template-columns: auto minmax(180px, 1fr) auto auto;
  align-items: center;
  gap: 14px;
  padding: 12px 24px;
  border-bottom: 1px solid var(--line);
  background: rgba(244, 239, 230, 0.88);
  backdrop-filter: blur(18px);
}

button {
  min-width: 44px;
  min-height: 44px;
  border: 0;
  font: inherit;
  cursor: pointer;
}

button:disabled {
  cursor: not-allowed;
  opacity: 0.45;
}

.ghost-action,
.danger-action,
.stage-controls button,
.icon-action {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-radius: 8px;
  transition: transform 220ms ease, background 220ms ease, border-color 220ms ease;
}

.ghost-action {
  padding: 0 14px;
  color: var(--ink);
  border: 1px solid var(--line);
  background: rgba(255, 250, 240, 0.72);
}

.danger-action {
  padding: 0 16px;
  color: #ffffff;
  background: var(--ink);
}

.ghost-action:hover,
.danger-action:hover,
.stage-controls button:hover,
.icon-action:hover {
  transform: translateY(-1px);
}

.session-title span,
.eyebrow {
  color: var(--teal);
  font-size: 11px;
  font-weight: 900;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.session-title h1 {
  margin: 2px 0 0;
  font-family: "Noto Sans SC", "Inter", sans-serif;
  font-size: clamp(18px, 2vw, 24px);
  line-height: 1.2;
  letter-spacing: 0;
}

.session-meta {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 8px;
}

.session-meta span,
.session-meta strong,
.status-pill {
  min-height: 30px;
  display: inline-flex;
  align-items: center;
  padding: 0 10px;
  border: 1px solid var(--line);
  border-radius: 8px;
  color: var(--muted);
  background: rgba(255, 250, 240, 0.72);
  font-size: 12px;
  font-weight: 800;
}

.session-meta strong.done,
.status-pill.online {
  color: var(--teal);
  border-color: rgba(15, 143, 131, 0.22);
  background: rgba(15, 143, 131, 0.1);
}

.room-shell {
  height: calc(100vh - 72px);
  min-height: 720px;
  display: grid;
  grid-template-columns: minmax(360px, 420px) minmax(0, 1fr);
  gap: 18px;
  padding: 18px;
}

.interviewer-stage,
.dialogue-column,
.resume-card,
.coach-card,
.report-page {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 250, 240, 0.88);
  box-shadow: var(--shadow);
}

.interviewer-stage {
  min-height: 0;
  padding: 18px;
  display: grid;
  grid-template-rows: auto minmax(300px, 1fr) auto auto;
  gap: 16px;
  overflow: hidden;
}

.stage-header,
.dialogue-head,
.resume-card header,
.video-dock-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
}

.stage-header h2,
.dialogue-head h2,
.resume-card h2 {
  margin: 4px 0 0;
  font-size: 22px;
  line-height: 1.2;
  letter-spacing: 0;
}

.avatar-frame {
  min-height: 0;
  display: grid;
  place-items: center;
  border: 1px solid rgba(232, 93, 42, 0.18);
  border-radius: 8px;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.28), rgba(232, 93, 42, 0.08)),
    var(--surface);
  overflow: hidden;
}

.avatar-frame :deep(.avatar-shell) {
  --avatar-max-height: min(610px, calc(100vh - 300px)) !important;
  width: min(100%, calc(var(--avatar-max-height) * var(--avatar-ratio))) !important;
  border-radius: 8px;
}

.avatar-frame :deep(.avatar-canvas),
.avatar-frame :deep(.avatar-overlay) {
  border-radius: 6px;
}

.question-plate,
.coach-card,
.resume-readonly section,
.system-card {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 253, 246, 0.8);
}

.question-plate {
  padding: 16px;
  box-shadow: inset 4px 0 0 var(--accent);
}

.question-plate span,
.report-score-panel span,
.report-overview-grid span,
.report-meta-row span,
.review-order,
.review-meta span,
.review-answer span,
.keyword-row span {
  color: var(--muted);
  font-size: 12px;
  font-weight: 800;
}

.question-plate strong {
  display: block;
  margin-top: 6px;
  font-size: 18px;
}

.question-plate p,
.coach-card li,
.resume-card p,
.resume-readonly pre,
.message-bubble p,
.review-answer p,
.review-summary,
.keyword-row p {
  color: #3d453f;
  line-height: 1.78;
}

.stage-controls {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
}

.stage-controls button {
  padding: 0 10px;
  color: var(--muted);
  border: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.42);
  font-size: 13px;
  font-weight: 900;
}

.stage-controls button.active {
  color: #ffffff;
  border-color: var(--ink);
  background: var(--ink);
}

.workspace {
  position: relative;
  min-width: 0;
  min-height: 0;
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 360px);
  gap: 18px;
  overflow: hidden;
  transition: grid-template-columns 420ms cubic-bezier(0.22, 1, 0.36, 1);
}

.workspace:not(.resume-open) {
  grid-template-columns: minmax(0, 1fr) minmax(0, 0);
}

.workspace.resume-open {
  grid-template-columns: minmax(0, 1fr) minmax(280px, 360px);
}

.workspace.report-active {
  grid-template-columns: 1fr;
}

.dialogue-column {
  min-width: 0;
  min-height: 0;
  display: grid;
  grid-template-rows: auto minmax(0, 1fr) auto;
  overflow: hidden;
}

.dialogue-head {
  padding: 18px 20px;
  border-bottom: 1px solid var(--line);
}

.progress-inline {
  min-width: 170px;
  display: grid;
  gap: 8px;
  justify-items: end;
}

.progress-inline span {
  color: var(--muted);
  font-size: 12px;
  font-weight: 900;
}

.progress-inline div {
  width: 150px;
  height: 8px;
  overflow: hidden;
  border-radius: 999px;
  background: var(--soft);
}

.progress-inline i {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--accent), var(--teal));
  transition: width 260ms ease;
}

.messages {
  min-height: 0;
  padding: 22px;
  overflow: auto;
  scroll-padding-bottom: 150px;
}

.message {
  width: min(100%, 860px);
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 16px;
}

.message.user {
  flex-direction: row-reverse;
  margin-left: auto;
}

.message-avatar {
  flex: 0 0 auto;
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  color: var(--teal);
  border: 1px solid rgba(15, 143, 131, 0.24);
  background: rgba(15, 143, 131, 0.1);
  font-size: 12px;
  font-weight: 900;
}

.message.user .message-avatar {
  color: #ffffff;
  border-color: var(--ink);
  background: var(--ink);
}

.message-bubble,
.typing {
  max-width: min(680px, calc(100% - 52px));
  padding: 16px 18px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--surface-strong);
}

.message.user .message-bubble {
  color: #ffffff;
  background: #171b18;
}

.message-bubble strong {
  display: inline-flex;
  margin-bottom: 5px;
  color: var(--accent);
  font-size: 13px;
}

.message.user .message-bubble p {
  color: #ffffff;
}

.message-bubble p {
  margin: 0;
  white-space: pre-wrap;
}

.typing {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--muted);
  font-size: 13px;
  font-weight: 800;
}

.typing i {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--accent);
  animation: pulse 1.15s ease-in-out infinite;
}

.typing i:nth-child(2) {
  animation-delay: 0.15s;
}

.typing i:nth-child(3) {
  animation-delay: 0.3s;
}

.system-card {
  width: min(100%, 860px);
  margin: 8px auto 18px;
  padding: 16px 18px;
  display: grid;
  justify-items: center;
  gap: 8px;
  text-align: center;
}

.finished-card {
  background: rgba(15, 143, 131, 0.08);
}

.answer-composer {
  padding: 14px 18px 18px;
  border-top: 1px solid var(--line);
  background: rgba(255, 250, 240, 0.92);
}

.voice-live-card {
  margin-bottom: 12px;
  padding: 12px;
  border: 1px solid rgba(15, 143, 131, 0.2);
  border-radius: 8px;
  background: rgba(15, 143, 131, 0.08);
}

.voice-live-main {
  display: flex;
  align-items: center;
  gap: 12px;
}

.voice-live-main strong {
  display: block;
  font-size: 14px;
}

.voice-live-main span {
  color: var(--muted);
  font-size: 12px;
}

.voice-live-card p {
  margin: 10px 0 0;
  color: var(--ink);
  line-height: 1.65;
}

.voice-wave {
  width: 132px;
  height: 34px;
  display: flex;
  align-items: center;
  gap: 3px;
}

.voice-wave i {
  width: 4px;
  height: 8px;
  border-radius: 999px;
  background: var(--teal);
  opacity: 0.55;
  transition: height 80ms linear, opacity 80ms linear;
}

.input-bar {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 48px 48px;
  align-items: center;
  gap: 10px;
}

:deep(.input-bar .el-input__wrapper) {
  min-height: 52px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.62);
  box-shadow: none;
}

.icon-action {
  width: 48px;
  height: 48px;
  color: #ffffff;
}

.icon-action.mic {
  background: var(--accent);
}

.icon-action.mic.active {
  background: var(--teal);
}

.icon-action.send {
  background: var(--ink);
}

.evidence-column {
  min-width: 0;
  min-height: 0;
  display: grid;
  grid-template-rows: minmax(0, 1fr) auto;
  gap: 18px;
  overflow: hidden;
  opacity: 0;
  pointer-events: none;
  transform: translateX(18px) scale(0.985);
  filter: blur(2px);
  transition:
    opacity 260ms ease,
    transform 420ms cubic-bezier(0.22, 1, 0.36, 1),
    filter 260ms ease;
}

.evidence-column.expanded {
  opacity: 1;
  pointer-events: auto;
  transform: translateX(0) scale(1);
  filter: blur(0);
}

.resume-card {
  min-width: 280px;
  min-height: 0;
  display: grid;
  grid-template-rows: auto minmax(0, 1fr);
  overflow: hidden;
  transform-origin: right center;
}

.resume-card header {
  padding: 18px;
  border-bottom: 1px solid var(--line);
}

.drawer-close {
  flex: 0 0 auto;
  width: 40px;
  height: 40px;
  min-width: 40px;
  min-height: 40px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  color: var(--ink);
  background: var(--soft);
}

.resume-card header p {
  margin: 8px 0 0;
  color: var(--muted);
  font-size: 13px;
}

.resume-state {
  min-height: 260px;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 10px;
  padding: 24px;
  text-align: center;
}

.resume-readonly {
  min-height: 0;
  padding: 16px;
  display: grid;
  align-content: start;
  gap: 14px;
  overflow: auto;
}

.resume-meta {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.resume-meta span {
  min-width: 0;
  padding: 8px 10px;
  border-radius: 8px;
  color: var(--muted);
  background: var(--soft);
  font-size: 12px;
}

.resume-readonly section {
  padding: 14px;
}

.resume-readonly strong {
  display: block;
  margin-bottom: 8px;
}

.resume-readonly p {
  margin: 0;
}

.resume-readonly pre {
  max-height: 320px;
  margin: 0;
  overflow: auto;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: inherit;
  font-size: 13px;
}

.coach-card {
  padding: 18px;
}

.coach-card h3 {
  margin: 4px 0 10px;
}

.coach-card ol {
  margin: 0;
  padding-left: 20px;
}

.coach-card li {
  margin: 8px 0;
  font-size: 13px;
}

.video-dock {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 60;
  min-width: 260px;
  min-height: 180px;
  display: grid;
  grid-template-rows: auto minmax(0, 1fr);
  border: 1px solid rgba(23, 27, 24, 0.22);
  border-radius: 8px;
  overflow: hidden;
  background: #151712;
  box-shadow: 0 30px 80px rgba(23, 27, 24, 0.28);
  touch-action: none;
}

.video-dock-head {
  padding: 10px 12px;
  color: #ffffff;
  background: rgba(23, 27, 24, 0.92);
  cursor: grab;
  user-select: none;
}

.video-dock-head:active {
  cursor: grabbing;
}

.video-dock-head strong {
  display: block;
  font-size: 13px;
}

.video-dock-head span {
  color: rgba(255, 255, 255, 0.68);
  font-size: 12px;
}

.video-dock-head button {
  width: 36px;
  height: 36px;
  min-width: 36px;
  min-height: 36px;
  border-radius: 8px;
  color: #ffffff;
  background: rgba(255, 255, 255, 0.1);
}

.camera-panel {
  position: relative;
  min-height: 0;
  overflow: hidden;
  background: #10120f;
}

.camera-panel video {
  width: 100%;
  height: 100%;
  display: block;
  object-fit: cover;
}

.camera-fallback {
  height: 100%;
  min-height: 126px;
  padding: 18px;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 8px;
  text-align: center;
  color: rgba(255, 255, 255, 0.78);
}

.camera-fallback .el-icon {
  font-size: 30px;
  color: var(--accent);
}

.camera-fallback strong {
  font-size: 14px;
}

.camera-fallback p {
  margin: 0;
  max-width: 260px;
  font-size: 12px;
  line-height: 1.6;
}

.resize-handle {
  position: absolute;
  right: 0;
  bottom: 0;
  width: 28px;
  height: 28px;
  min-width: 28px;
  min-height: 28px;
  cursor: nwse-resize;
  background:
    linear-gradient(135deg, transparent 0 50%, rgba(255, 255, 255, 0.28) 50% 58%, transparent 58%),
    transparent;
}

.loader {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  border: 3px solid rgba(232, 93, 42, 0.18);
  border-top-color: var(--accent);
  animation: spin 0.8s linear infinite;
}

.report-page {
  min-height: 0;
  padding: 24px;
  display: grid;
  align-content: start;
  gap: 18px;
  overflow: auto;
  background:
    linear-gradient(135deg, rgba(15, 143, 131, 0.09), transparent 34%),
    linear-gradient(315deg, rgba(232, 93, 42, 0.08), transparent 38%),
    rgba(255, 250, 240, 0.9);
}

.report-page > * {
  width: min(100%, 1320px);
  justify-self: center;
}

.report-loading-stage,
.report-empty {
  min-height: 420px;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 14px;
  text-align: center;
}

.report-loading-stage p,
.report-empty p {
  color: var(--muted);
}

.report-loader-orbit {
  width: 92px;
  height: 92px;
  position: relative;
}

.report-loader-orbit span {
  position: absolute;
  inset: 0;
  border: 2px solid transparent;
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.report-loader-orbit span:nth-child(2) {
  inset: 10px;
  border-top-color: var(--teal);
  animation-duration: 1.35s;
}

.report-loader-orbit span:nth-child(3) {
  inset: 22px;
  border-top-color: var(--ink);
  animation-duration: 1.7s;
}

.report-hero {
  display: grid;
  grid-template-columns: minmax(380px, 0.95fr) minmax(0, 1.05fr);
  gap: 16px;
}

.report-score-panel {
  min-height: 250px;
  padding: 28px;
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  align-items: center;
  gap: 24px;
  border-radius: 8px;
  color: #ffffff;
  border: 1px solid rgba(23, 27, 24, 0.88);
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.08), transparent 42%),
    repeating-linear-gradient(90deg, rgba(255, 255, 255, 0.055) 0 1px, transparent 1px 42px),
    #171b18;
  box-shadow: 0 28px 80px rgba(23, 27, 24, 0.22);
}

.score-ring {
  --score: 0%;
  width: 164px;
  aspect-ratio: 1;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 6px;
  border-radius: 50%;
  background:
    radial-gradient(circle at center, #171b18 0 58%, transparent 59%),
    conic-gradient(var(--accent) var(--score), rgba(255, 255, 255, 0.16) 0);
  box-shadow:
    inset 0 0 0 1px rgba(255, 255, 255, 0.08),
    0 18px 42px rgba(0, 0, 0, 0.24);
}

.score-ring strong {
  font-size: 58px;
  line-height: 1;
}

.score-ring span,
.score-copy p {
  color: rgba(255, 255, 255, 0.72);
}

.score-ring span {
  font-size: 12px;
  font-weight: 900;
}

.report-kicker {
  display: inline-flex;
  width: fit-content;
  margin-bottom: 10px;
  padding: 5px 8px;
  border: 1px solid rgba(15, 143, 131, 0.24);
  border-radius: 8px;
  color: var(--teal);
  background: rgba(15, 143, 131, 0.1);
  font-size: 11px;
  font-weight: 900;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.score-copy h2 {
  margin: 0;
  font-size: clamp(24px, 3vw, 38px);
  line-height: 1.18;
  letter-spacing: 0;
}

.score-copy p {
  margin: 14px 0 0;
  line-height: 1.8;
}

.report-overview-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.report-overview-grid article,
.report-meta-row div,
.report-section-card,
.review-card {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 253, 246, 0.86);
}

.report-overview-grid article {
  min-height: 118px;
  padding: 18px;
  display: grid;
  grid-template-columns: auto 1fr;
  align-content: start;
  gap: 8px 12px;
  box-shadow: inset 0 -3px 0 rgba(15, 143, 131, 0.1);
}

.report-overview-grid article i {
  width: 34px;
  height: 34px;
  display: grid;
  place-items: center;
  grid-row: span 2;
  border-radius: 8px;
  color: #ffffff;
  background: var(--ink);
}

.report-overview-grid strong {
  align-self: end;
  font-size: 30px;
  line-height: 1;
}

.metric-track {
  grid-column: 1 / -1;
  height: 7px;
  overflow: hidden;
  border-radius: 999px;
  background: rgba(23, 27, 24, 0.08);
}

.metric-track b {
  display: block;
  height: 100%;
  max-width: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--teal), var(--accent));
}

.report-meta-row {
  display: grid;
  grid-template-columns: 1.05fr 1.45fr 0.75fr 0.75fr;
  gap: 12px;
}

.report-meta-row div {
  padding: 16px;
  display: grid;
  gap: 8px;
  border-left: 4px solid var(--teal);
}

.report-meta-row strong {
  min-width: 0;
  word-break: break-word;
}

.report-section-grid,
.review-columns {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.report-section-card {
  padding: 20px;
  min-height: 188px;
  position: relative;
  overflow: hidden;
}

.report-section-card::before {
  content: "";
  position: absolute;
  inset: 0 auto 0 0;
  width: 5px;
  background: var(--teal);
}

.weakness-card::before {
  background: var(--accent);
}

.action-card::before {
  background: #6b5b95;
}

.section-card-head {
  display: flex;
  align-items: center;
  gap: 10px;
}

.section-card-head i {
  width: 34px;
  height: 34px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  color: #ffffff;
  background: var(--ink);
}

.report-section-card h3,
.section-head h3,
.review-top h4,
.review-columns h5 {
  margin: 0;
}

.report-section-card ul,
.review-columns ul {
  margin: 12px 0 0;
  padding-left: 18px;
  color: #3d453f;
  line-height: 1.72;
}

.question-review-section {
  display: grid;
  gap: 16px;
  padding: 22px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 253, 246, 0.7);
}

.section-head p {
  margin: 6px 0 0;
  color: var(--muted);
}

.review-card {
  position: relative;
  padding: 20px 20px 20px 72px;
  display: grid;
  gap: 14px;
  box-shadow: none;
}

.review-card::before {
  content: "";
  position: absolute;
  left: 34px;
  top: 0;
  bottom: 0;
  width: 2px;
  background: rgba(15, 143, 131, 0.16);
}

.review-card::after {
  content: "";
  position: absolute;
  left: 22px;
  top: 24px;
  width: 26px;
  height: 26px;
  border: 5px solid rgba(255, 253, 246, 0.95);
  border-radius: 50%;
  background: var(--teal);
  box-shadow: 0 0 0 1px rgba(15, 143, 131, 0.28);
}

.review-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.review-top h4 {
  margin-top: 6px;
  line-height: 1.6;
}

.review-score {
  min-width: 96px;
  padding: 13px 12px;
  display: grid;
  justify-items: center;
  gap: 4px;
  border-radius: 8px;
  color: #ffffff;
  background: var(--ink);
}

.review-score strong {
  color: #ffffff;
  font-size: 32px;
  line-height: 1;
}

.review-score span {
  color: rgba(255, 255, 255, 0.72);
}

.review-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 14px;
}

.review-answer p,
.review-summary {
  margin: 8px 0 0;
  white-space: pre-wrap;
}

.review-columns section,
.keyword-row div {
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(23, 27, 24, 0.035);
}

.keyword-row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.keyword-row p {
  margin: 8px 0 0;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@keyframes pulse {
  0%, 80%, 100% {
    transform: scale(0.7);
    opacity: 0.45;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}

@media (max-width: 1180px) {
  .room-shell {
    height: auto;
    min-height: calc(100vh - 72px);
    grid-template-columns: 1fr;
  }

  .interviewer-stage {
    grid-template-rows: auto minmax(280px, 460px) auto auto;
  }

  .workspace {
    min-height: 760px;
    grid-template-columns: 1fr;
  }

  .evidence-column {
    display: none;
  }

  .workspace.resume-open {
    grid-template-columns: 1fr;
  }

  .workspace.resume-open .evidence-column {
    display: grid;
  }

  .report-hero {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .room-topbar {
    position: relative;
    grid-template-columns: 1fr;
    align-items: stretch;
  }

  .session-meta {
    justify-content: flex-start;
  }

  .room-shell {
    padding: 12px;
  }

  .stage-controls,
  .report-hero,
  .report-overview-grid,
  .report-meta-row,
  .report-section-grid,
  .review-columns,
  .keyword-row {
    grid-template-columns: 1fr;
  }

  .evidence-column {
    width: 100%;
    height: auto;
    max-height: calc(100% - 12px);
  }

  .dialogue-head,
  .stage-header,
  .review-top {
    flex-direction: column;
  }

  .report-page {
    padding: 14px;
  }

  .report-score-panel {
    grid-template-columns: 1fr;
    justify-items: start;
    padding: 20px;
  }

  .score-ring {
    width: 132px;
  }

  .score-ring strong {
    font-size: 46px;
  }

  .review-card {
    padding: 18px;
  }

  .review-card::before,
  .review-card::after {
    display: none;
  }

  .progress-inline {
    width: 100%;
    justify-items: stretch;
  }

  .progress-inline div {
    width: 100%;
  }

  .messages {
    padding: 16px;
  }

  .message-bubble,
  .typing {
    max-width: calc(100% - 48px);
  }

  .input-bar {
    grid-template-columns: minmax(0, 1fr) 46px 46px;
  }

  .video-dock {
    position: relative;
    width: 100% !important;
    height: 260px !important;
    transform: none !important;
    margin-bottom: 12px;
  }

  .video-dock-head {
    cursor: default;
  }

  .resize-handle {
    display: none;
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }

  .evidence-column {
    filter: none;
    transform: none;
  }
}
</style>
