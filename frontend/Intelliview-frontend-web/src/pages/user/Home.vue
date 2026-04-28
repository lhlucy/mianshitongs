<template>
  <div class="home-page">
    <header class="prototype-header">
      <router-link to="/user" class="prototype-brand" aria-label="面试通首页">
        <span class="prototype-brand-mark" aria-hidden="true">
          <i></i>
          <b></b>
        </span>
        <span class="prototype-brand-copy">
          <strong>面试通</strong>
          <small>AI Interview Studio</small>
        </span>
      </router-link>

      <nav class="prototype-nav" aria-label="首页导航">
        <router-link v-for="item in navItems" :key="item.path" :to="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="prototype-actions">
        <el-dropdown v-if="isAuthenticated" trigger="click" @command="handleAvatarCommand">
          <button class="avatar-link" type="button" aria-label="用户菜单">
            <el-avatar :size="34" :src="avatarUrl" class="user-avatar">{{ avatarInitial }}</el-avatar>
          </button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">个人中心</el-dropdown-item>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <template v-else>
          <router-link class="login-link" to="/login">登录</router-link>
          <router-link class="register-link" to="/register">免费注册</router-link>
        </template>
      </div>
    </header>

    <main>
      <section class="hero-section" aria-labelledby="home-hero-title">
        <div class="hero-grid">
          <div class="hero-copy">
            <div class="hero-kicker">
              <span class="kicker-line" aria-hidden="true"></span>
              <span>AI 面试训练工作台</span>
            </div>

            <h1 id="home-hero-title">
              <span class="hero-title-main">把下一场面试</span>
              <strong>拆成可训练的路径</strong>
            </h1>

            <p class="hero-desc">
              从岗位题库、AI 模拟到历史复盘，首页为你保留所有原有功能入口，并把今天最该完成的训练动作推到眼前。
            </p>

            <div class="hero-actions">
              <button type="button" class="primary-btn" @click="goInterview">
                <el-icon><VideoPlay /></el-icon>
                进入模拟面试
              </button>
              <button type="button" class="ghost-btn" @click="goPractice()">
                <el-icon><Collection /></el-icon>
                开始岗位刷题
              </button>
            </div>

            <div class="stats" aria-label="平台数据">
              <article>
                <strong>{{ totalQuestionCount }}</strong>
                <span>真实题库</span>
              </article>
              <article>
                <strong>{{ practiceStats.completedCount }}</strong>
                <span>我的已完成</span>
              </article>
              <article>
                <strong>{{ interviewCount }}</strong>
                <span>我的模拟面试</span>
              </article>
            </div>
          </div>

          <aside class="interview-orb" aria-label="AI 模拟面试启动控件">
            <button type="button" class="orb-trigger" @click="goInterview" aria-label="进入模拟面试">
              <span class="orb-rings" aria-hidden="true">
                <i></i>
                <i></i>
                <i></i>
              </span>
              <span class="orb-core">
                <el-icon><VideoPlay /></el-icon>
              </span>
              <span class="orb-wave" aria-hidden="true">
                <b v-for="bar in 12" :key="bar" :style="{ '--bar': bar }"></b>
              </span>
            </button>

            <div class="orb-copy">
              <span>AI Mock Interview</span>
              <strong>开始一场真实节奏的模拟面试</strong>
              <p>点击启动，系统会按岗位追问、记录进度，并沉淀到历史复盘。</p>
            </div>

            <div class="orb-actions">
              <button type="button" @click="goInterview">启动模拟</button>
              <button type="button" @click="goHistory">查看复盘</button>
            </div>
          </aside>
        </div>
      </section>

      <section class="path-section" aria-labelledby="path-title">
        <div class="section-heading">
          <span>Training Flow</span>
          <h2 id="path-title">今天只需要沿着这条线走</h2>
        </div>
        <div class="path-grid">
          <article v-for="pillar in productPillars" :key="pillar.title" class="path-card">
            <span class="path-icon">
              <el-icon><component :is="pillar.icon" /></el-icon>
            </span>
            <strong>{{ pillar.title }}</strong>
            <p>{{ pillar.desc }}</p>
          </article>
        </div>
      </section>

      <section class="resource-section">
        <div class="resource-inner">
          <section class="visual-section" aria-labelledby="recent-title">
            <div class="visual-copy">
              <span class="visual-eyebrow">Interview Review</span>
              <h2 id="recent-title">最近一次面试记录</h2>
              <p>回到你最近一次模拟面试，快速继续答题、查看得分与复盘表现。</p>
            </div>

            <div v-if="isAuthenticated && recentInterview" class="interview-record-card">
              <div class="record-main">
                <div class="record-status">
                  <span class="status-badge" :class="recentInterview.statusClass">{{ recentInterview.statusText }}</span>
                  <strong>{{ recentInterview.title }}</strong>
                  <p>{{ recentInterview.targetPosition }}</p>
                </div>

                <div class="record-meta">
                  <article>
                    <span>开始时间</span>
                    <strong>{{ recentInterview.createdAt }}</strong>
                  </article>
                  <article>
                    <span>答题进度</span>
                    <strong>{{ recentInterview.progressText }}</strong>
                  </article>
                  <article>
                    <span>综合得分</span>
                    <strong>{{ recentInterview.scoreText }}</strong>
                  </article>
                </div>

                <div class="record-progress">
                  <div class="progress-head">
                    <span>面试进度</span>
                    <strong>{{ recentInterview.progressPercent }}%</strong>
                  </div>
                  <div class="progress-track">
                    <span class="progress-bar" :style="{ width: `${recentInterview.progressPercent}%` }"></span>
                  </div>
                </div>
              </div>

              <div class="record-side">
                <div class="record-side-card">
                  <span>技术栈</span>
                  <div class="tech-stack-list">
                    <i v-for="tech in recentInterview.techStacks" :key="tech">{{ tech }}</i>
                    <i v-if="!recentInterview.techStacks.length">待补充</i>
                  </div>
                </div>
                <div class="record-actions">
                  <button type="button" class="record-primary" @click="openInterviewSession(recentInterview.id)">继续面试</button>
                  <button type="button" class="record-ghost" @click="goHistory">查看历史</button>
                </div>
              </div>
            </div>

            <div v-else-if="isAuthenticated" class="interview-empty-card">
              <strong>还没有模拟面试记录</strong>
              <p>现在开始一场 AI 模拟面试，系统会在这里展示你最近一次的面试进度与结果。</p>
              <button type="button" class="record-primary" @click="goInterview">立即开始</button>
            </div>

            <div v-else class="interview-empty-card login-card">
              <strong>请登录后查看模拟面试历史</strong>
              <p>登录后即可同步最近一次面试记录、答题进度和历史报告，便于持续复盘与提升。</p>
              <button type="button" class="record-primary" @click="goLogin">去登录</button>
            </div>
          </section>

          <section class="question-section" aria-labelledby="recommend-title">
            <div class="section-heading compact">
              <span>Question Radar</span>
              <h2 id="recommend-title">推荐题目</h2>
              <p>从高频题开始，快速建立面试回答框架。</p>
            </div>

            <div class="question-grid">
              <article v-for="question in recommendedQuestions" :key="question.title" class="question-card">
                <span>{{ question.role }} · {{ question.difficulty }}</span>
                <h3>{{ question.title }}</h3>
                <p>{{ question.category }}</p>
              </article>
            </div>
          </section>

          <section class="role-section" aria-labelledby="role-title">
            <div class="section-heading compact">
              <span>Role Banks</span>
              <h2 id="role-title">项目所有岗位</h2>
              <p>覆盖主流技术方向，按目标岗位快速进入专项训练。</p>
            </div>

            <div class="role-grid">
              <article v-for="role in roleBanks" :key="role.code" class="role-card">
                <div class="role-icon" :style="{ color: role.color, background: `${role.color}16` }">
                  <el-icon><component :is="role.icon" /></el-icon>
                </div>
                <h3>{{ role.name }}</h3>
                <p>{{ role.subtitle }}</p>
                <button type="button" @click="goPractice(role.code)">
                  进入岗位题库
                  <el-icon><ArrowRight /></el-icon>
                </button>
              </article>
            </div>
          </section>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  Aim,
  ArrowRight,
  Clock,
  Collection,
  DataLine,
  House,
  Monitor,
  Notebook,
  Odometer,
  Star,
  User,
  VideoPlay
} from '@element-plus/icons-vue'
import { useRoleBanks } from '@/data/interviewData'
import service from '@/utils/axios'
import aiInterviewApi, { type AIInterviewHistoryItem } from '@/api/aiInterview'
import userApi, { emptyPracticeStats } from '@/api/user'
import { authUser, clearAuthSession, getAvatarInitial, isAuthenticated, loadCurrentUser, refreshAuthState } from '@/utils/auth'

const router = useRouter()
const { roleBanks } = useRoleBanks()
const practiceStats = ref({ ...emptyPracticeStats })
const interviewCount = ref(0)
const realQuestionCount = ref(0)
const interviewHistory = ref<AIInterviewHistoryItem[]>([])
const avatarInitial = computed(() => getAvatarInitial())
const avatarUrl = computed(() => assetUrl(authUser.value?.avatar))
const navItems = [
  { label: '首页', path: '/user', icon: House },
  { label: '岗位刷题', path: '/user/practice', icon: Collection },
  { label: '模拟面试', path: '/user/interview/ai/create', icon: Monitor },
  { label: '历史记录', path: '/user/history', icon: Clock },
  { label: '我的收藏', path: '/user/favorites', icon: Star },
  { label: '个人中心', path: '/user/profile', icon: User }
]

const productPillars = [
  { title: '岗位定位', desc: '按后端、前端、算法等方向进入专项题库。', icon: Aim },
  { title: '高频刷题', desc: '优先训练真实题库中更容易出现的问题。', icon: Notebook },
  { title: 'AI 模拟', desc: '在连续问答里训练表达、结构和临场反应。', icon: Odometer },
  { title: '历史复盘', desc: '用进度、分数和技术栈记录下一步训练重点。', icon: DataLine }
]

const recommendedQuestions = computed(() =>
  roleBanks.value.flatMap((role) =>
    role.questions.slice(0, 1).map((question) => ({
      title: question.title,
      difficulty: question.difficulty,
      category: question.category,
      role: role.name
    }))
  )
)
const totalQuestionCount = computed(() =>
  realQuestionCount.value || roleBanks.value.reduce((total, role) => total + role.questions.length, 0)
)
const formatDateTime = (value?: string) => {
  if (!value) return '暂无时间'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  const y = date.getFullYear()
  const m = `${date.getMonth() + 1}`.padStart(2, '0')
  const d = `${date.getDate()}`.padStart(2, '0')
  const h = `${date.getHours()}`.padStart(2, '0')
  const min = `${date.getMinutes()}`.padStart(2, '0')
  return `${y}.${m}.${d} ${h}:${min}`
}
const recentInterview = computed(() => {
  const item = interviewHistory.value[0]
  if (!item) return null

  const progressPercent = Math.min(100, Math.round(((item.answeredCount || 0) / Math.max(item.questionCount || 1, 1)) * 100))
  const statusText = item.status === 'COMPLETED' ? '已完成' : item.status === 'IN_PROGRESS' ? '进行中' : '待开始'
  const statusClass = item.status === 'COMPLETED' ? 'completed' : item.status === 'IN_PROGRESS' ? 'progress' : 'pending'

  return {
    id: item.interviewId,
    title: item.title || '模拟面试',
    targetPosition: item.targetPosition || '目标岗位待设置',
    createdAt: formatDateTime(item.createdAt),
    progressPercent,
    progressText: `${item.answeredCount || 0}/${item.questionCount || 0} 题`,
    scoreText: typeof item.totalScore === 'number' ? `${Math.round(item.totalScore)} 分` : '待生成',
    statusText,
    statusClass,
    techStacks: item.techStacks?.slice(0, 4) || []
  }
})

const loadRealQuestionCount = async () => {
  try {
    const response = await service.get('/api/questions', {
      params: {
        page: 0,
        size: 1,
        isForPractice: true
      }
    }) as any

    const total = response?.data?.total
    if (typeof total === 'number') {
      realQuestionCount.value = total
    }
  } catch (error) {
    console.error('加载真实题库总量失败:', error)
  }
}

const goPractice = (role?: string) => {
  router.push(role ? `/user/practice?role=${role}` : '/user/practice')
}

const goInterview = () => {
  router.push('/user/interview/ai/create')
}

const goHistory = () => {
  router.push('/user/history')
}

const goLogin = () => {
  router.push('/login')
}

const openInterviewSession = (interviewId: number) => {
  router.push(`/user/interview/ai/session/${interviewId}`)
}

function assetUrl(value?: string) {
  if (!value) return ''
  if (/^https?:\/\//.test(value)) return value
  return `http://localhost:8080${value}`
}

const handleAvatarCommand = (command: string) => {
  if (command === 'profile') {
    router.push('/user/profile')
    return
  }

  if (command === 'logout') {
    clearAuthSession()
    router.push('/login')
  }
}

onMounted(async () => {
  refreshAuthState()
  await loadRealQuestionCount()
  if (!isAuthenticated.value) return

  await loadCurrentUser().catch(() => refreshAuthState())
  const [stats, history] = await Promise.allSettled([
    userApi.getPracticeStats(),
    aiInterviewApi.getInterviewHistory(50)
  ])

  if (stats.status === 'fulfilled') {
    practiceStats.value = stats.value
  }
  if (history.status === 'fulfilled') {
    interviewHistory.value = history.value
    interviewCount.value = history.value.length
  }
})
</script>

<style scoped>
.home-page {
  position: relative;
  min-height: 100vh;
  --ink: #151712;
  --ink-2: #30342b;
  --muted: #6e7569;
  --paper: #f4ecd9;
  --paper-2: #fffaf0;
  --line: rgba(21, 23, 18, 0.12);
  --orange: #ff6b35;
  --orange-dark: #cf4119;
  --teal: #0e9f8f;
  --green-soft: #d8efe4;
  --panel: rgba(255, 252, 244, 0.86);
  background: #f6eddb;
  color: var(--ink);
}

main {
  overflow: hidden;
}

.prototype-header {
  position: sticky;
  top: 0;
  z-index: 50;
  min-height: 64px;
  padding: 10px clamp(18px, 4vw, 48px);
  display: grid;
  grid-template-columns: minmax(220px, 1fr) auto minmax(180px, 1fr);
  align-items: center;
  gap: 20px;
  border-bottom: 1px solid rgba(21, 23, 18, 0.12);
  background: rgba(255, 250, 240, 0.86);
  backdrop-filter: blur(18px);
}

.prototype-brand,
.prototype-nav a,
.prototype-actions a {
  text-decoration: none;
}

.prototype-brand {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.prototype-brand-mark {
  position: relative;
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  border: 1px solid rgba(21, 23, 18, 0.18);
  border-radius: 10px;
  background: var(--paper-2);
  box-shadow: 5px 5px 0 var(--orange);
}

.prototype-brand-mark i,
.prototype-brand-mark b {
  position: absolute;
  display: block;
  transform: none;
}

.prototype-brand-mark i {
  left: 8px;
  top: 9px;
  width: 22px;
  height: 15px;
  border: 3px solid var(--ink);
  border-radius: 8px;
  background: transparent;
}

.prototype-brand-mark i::after {
  content: "";
  position: absolute;
  left: 4px;
  bottom: -8px;
  width: 8px;
  height: 8px;
  border-left: 3px solid var(--ink);
  border-bottom: 3px solid var(--ink);
  border-bottom-left-radius: 3px;
  background: var(--paper-2);
}

.prototype-brand-mark b {
  right: 7px;
  bottom: 8px;
  width: 10px;
  height: 10px;
  border: 2px solid var(--paper-2);
  border-radius: 999px;
  background: var(--teal);
  box-shadow: 0 0 0 2px var(--ink);
}

.prototype-brand-copy {
  display: grid;
  gap: 2px;
}

.prototype-brand-copy strong {
  color: var(--ink);
  font-size: 17px;
  font-weight: 900;
  letter-spacing: 0;
}

.prototype-brand-copy small {
  color: var(--muted);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.prototype-nav {
  min-width: max-content;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
  overflow: visible;
}

.prototype-nav a {
  min-height: 36px;
  padding: 0 14px;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  border: 1px solid transparent;
  border-radius: 999px;
  color: var(--ink-2);
  font-size: 13px;
  font-weight: 850;
  white-space: nowrap;
  transition: color 0.22s ease, background 0.22s ease, border-color 0.22s ease;
}

.prototype-nav a:hover,
.prototype-nav a.router-link-active {
  color: var(--orange-dark);
  border-color: rgba(255, 107, 53, 0.26);
  background: rgba(255, 107, 53, 0.1);
}

.prototype-actions {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 10px;
}

.login-link,
.register-link {
  min-height: 36px;
  padding: 0 16px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 900;
}

.login-link {
  border: 1px solid rgba(21, 23, 18, 0.14);
  color: var(--ink);
  background: rgba(255, 255, 255, 0.52);
}

.register-link {
  border: 1px solid var(--ink);
  color: #ffffff;
  background: var(--ink);
  box-shadow: 4px 4px 0 var(--teal);
}

.avatar-link {
  border: none;
  padding: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  cursor: pointer;
}

.user-avatar {
  border: 2px solid rgba(255, 250, 240, 0.95);
  box-shadow: 5px 5px 0 rgba(14, 159, 143, 0.22);
  background: var(--ink);
  color: #ffffff;
  font-size: 14px;
  font-weight: 900;
}

:deep(.el-dropdown-menu__item) {
  font-weight: 700;
}

.hero-section {
  position: relative;
  min-height: calc(100vh - 64px);
  padding: clamp(58px, 7vw, 96px) clamp(18px, 4vw, 48px) clamp(78px, 9vw, 118px);
  display: grid;
  align-items: center;
}

.hero-section::before {
  content: "";
  position: absolute;
  right: -12vw;
  top: 18px;
  width: min(58vw, 740px);
  height: min(58vw, 740px);
  border-radius: 46% 54% 62% 38%;
  background:
    linear-gradient(135deg, rgba(255, 107, 53, 0.1), transparent 42%),
    linear-gradient(225deg, rgba(14, 159, 143, 0.17), transparent 50%);
  transform: rotate(-11deg);
  pointer-events: none;
}

.hero-grid {
  position: relative;
  z-index: 1;
  width: min(1260px, 100%);
  margin: 0 auto;
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(390px, 0.86fr);
  gap: clamp(42px, 6vw, 96px);
  align-items: center;
}

.hero-copy {
  max-width: 780px;
}

.hero-kicker {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  color: var(--orange-dark);
  font-size: 13px;
  font-weight: 900;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.kicker-line {
  width: 64px;
  height: 2px;
  background: var(--orange);
}

.hero-copy h1 {
  margin-top: 22px;
  color: var(--ink);
  font-size: clamp(58px, 8.8vw, 112px);
  line-height: 0.98;
  font-weight: 950;
  letter-spacing: 0;
}

.hero-title-main {
  display: block;
  white-space: nowrap;
  font-size: clamp(54px, 7.4vw, 100px);
  line-height: 0.94;
}

.hero-copy h1 strong {
  display: block;
  font-size: clamp(58px, 8.8vw, 112px);
  color: transparent;
  -webkit-text-stroke: 1.5px var(--ink);
  text-shadow: 6px 6px 0 rgba(255, 107, 53, 0.2);
}

.hero-desc {
  margin-top: 28px;
  max-width: 680px;
  color: var(--ink-2);
  font-size: 17px;
  line-height: 1.9;
  font-weight: 600;
}

.hero-actions {
  margin-top: 34px;
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}

.primary-btn,
.ghost-btn,
.record-primary,
.record-ghost {
  border-radius: 8px;
  font-weight: 900;
  cursor: pointer;
  transition: transform 0.22s ease, box-shadow 0.22s ease, background 0.22s ease, border-color 0.22s ease;
}

.primary-btn,
.ghost-btn {
  min-height: 50px;
  padding: 0 22px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  font-size: 15px;
}

.primary-btn {
  border: 1px solid var(--ink);
  color: #ffffff;
  background: var(--ink);
  box-shadow: 6px 6px 0 var(--orange);
}

.ghost-btn {
  border: 1px solid rgba(21, 23, 18, 0.18);
  color: var(--ink);
  background: rgba(255, 255, 255, 0.52);
}

.primary-btn:hover,
.ghost-btn:hover,
.record-primary:hover,
.record-ghost:hover,
.role-card button:hover {
  transform: translateY(-2px);
}

.stats {
  margin-top: 36px;
  width: min(560px, 100%);
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.stats article {
  min-width: 0;
  padding: 18px 18px 16px 0;
  display: grid;
  gap: 4px;
  border-right: 1px solid var(--line);
}

.stats article:not(:first-child) {
  padding-left: 18px;
}

.stats article:last-child {
  border-right: none;
}

.stats strong {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  color: var(--ink);
  font-size: 32px;
  line-height: 1;
  font-weight: 900;
}

.stats span {
  color: var(--muted);
  font-size: 12px;
  font-weight: 800;
}

.interview-orb {
  position: relative;
  min-height: 600px;
  padding: 38px;
  display: grid;
  align-content: center;
  justify-items: center;
  gap: 28px;
  border: 1px solid rgba(21, 23, 18, 0.14);
  border-radius: 8px;
  background: rgba(255, 250, 240, 0.58);
  box-shadow: 18px 18px 0 rgba(21, 23, 18, 0.07);
  overflow: hidden;
}

.interview-orb::before {
  content: "";
  position: absolute;
  inset: 22px;
  border: 1px dashed rgba(21, 23, 18, 0.13);
  border-radius: 8px;
  pointer-events: none;
}

.interview-orb::after {
  content: "";
  position: absolute;
  inset: 50% auto auto 50%;
  width: 340px;
  height: 340px;
  border-radius: 50%;
  background: rgba(14, 159, 143, 0.08);
  transform: translate(-50%, -50%);
  pointer-events: none;
}

.orb-trigger {
  position: relative;
  z-index: 1;
  width: min(330px, 72vw);
  aspect-ratio: 1;
  border: none;
  border-radius: 50%;
  background: transparent;
  cursor: pointer;
  transform: translateZ(0);
}

.orb-rings,
.orb-rings i,
.orb-core,
.orb-wave {
  position: absolute;
  inset: 0;
  border-radius: 50%;
}

.orb-rings i {
  border: 1px solid rgba(21, 23, 18, 0.2);
  transform: scale(calc(0.58 + var(--ring, 0) * 0.18));
  transition: transform 0.32s cubic-bezier(0.2, 0.8, 0.2, 1), border-color 0.32s ease;
}

.orb-rings i:nth-child(1) {
  --ring: 0;
}

.orb-rings i:nth-child(2) {
  --ring: 1;
}

.orb-rings i:nth-child(3) {
  --ring: 2;
}

.orb-core {
  inset: 29%;
  display: grid;
  place-items: center;
  background: var(--ink);
  color: #ffffff;
  font-size: 42px;
  box-shadow: 8px 8px 0 var(--orange);
  transition: transform 0.28s cubic-bezier(0.2, 0.8, 0.2, 1), box-shadow 0.28s ease;
}

.orb-wave {
  inset: 12%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  transform: rotate(-16deg);
  opacity: 0.86;
}

.orb-wave b {
  width: 5px;
  height: calc(14px + (var(--bar) % 6) * 8px);
  border-radius: 999px;
  background: var(--teal);
  transform-origin: center;
  animation: wavePulse 1.6s ease-in-out infinite;
  animation-delay: calc(var(--bar) * 55ms);
}

.orb-trigger:hover .orb-core,
.orb-trigger:focus-visible .orb-core {
  transform: scale(1.06);
  box-shadow: 12px 12px 0 var(--teal);
}

.orb-trigger:hover .orb-rings i,
.orb-trigger:focus-visible .orb-rings i {
  border-color: rgba(255, 107, 53, 0.5);
  transform: scale(calc(0.64 + var(--ring, 0) * 0.22));
}

.orb-trigger:focus-visible {
  outline: 3px solid rgba(255, 107, 53, 0.4);
  outline-offset: 8px;
}

.orb-copy {
  position: relative;
  z-index: 1;
  max-width: 430px;
  display: grid;
  gap: 9px;
  text-align: center;
}

.orb-copy span {
  color: var(--orange-dark);
  font-size: 12px;
  font-weight: 950;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.orb-copy strong {
  color: var(--ink);
  font-size: clamp(24px, 3vw, 36px);
  line-height: 1.14;
  font-weight: 950;
}

.orb-copy p {
  color: var(--muted);
  font-size: 14px;
  line-height: 1.8;
  font-weight: 700;
}

.orb-actions {
  position: relative;
  z-index: 1;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  justify-content: center;
}

.orb-actions button {
  min-height: 40px;
  padding: 0 16px;
  border: 1px solid rgba(21, 23, 18, 0.16);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.5);
  color: var(--ink);
  font-size: 13px;
  font-weight: 900;
  cursor: pointer;
  transition: transform 0.22s ease, background 0.22s ease, color 0.22s ease;
}

.orb-actions button:first-child {
  border-color: var(--ink);
  background: var(--ink);
  color: #ffffff;
}

.orb-actions button:hover {
  transform: translateY(-2px);
}

@keyframes wavePulse {
  0%,
  100% {
    transform: scaleY(0.52);
    opacity: 0.55;
  }

  50% {
    transform: scaleY(1);
    opacity: 1;
  }
}

.path-section,
.resource-inner {
  width: min(1180px, calc(100% - 36px));
  margin: 0 auto;
}

.path-section {
  padding: 46px 0 36px;
}

.section-heading {
  display: grid;
  gap: 10px;
}

.section-heading span,
.visual-eyebrow {
  color: var(--orange-dark);
  font-size: 12px;
  font-weight: 950;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.section-heading h2,
.visual-copy h2 {
  color: var(--ink);
  font-size: clamp(30px, 4vw, 48px);
  line-height: 1.08;
  font-weight: 950;
  letter-spacing: 0;
}

.section-heading p,
.visual-copy p {
  color: var(--muted);
  font-size: 15px;
  line-height: 1.8;
  font-weight: 600;
}

.section-heading.compact {
  max-width: 680px;
}

.path-grid {
  margin-top: 22px;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  border: 1px solid var(--line);
  border-radius: 8px;
  overflow: hidden;
  background: rgba(255, 250, 240, 0.52);
}

.path-card {
  min-height: 178px;
  padding: 24px;
  display: grid;
  align-content: start;
  gap: 12px;
  border-right: 1px solid var(--line);
}

.path-card:last-child {
  border-right: none;
}

.path-icon {
  width: 42px;
  height: 42px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: var(--green-soft);
  color: var(--teal);
  font-size: 21px;
}

.path-card strong {
  color: var(--ink);
  font-size: 18px;
  font-weight: 950;
}

.path-card p {
  color: var(--muted);
  font-size: 14px;
  line-height: 1.7;
  font-weight: 600;
}

.resource-section {
  padding: 26px 0 76px;
}

.resource-inner {
  display: grid;
  gap: 54px;
}

.visual-section {
  padding: clamp(22px, 4vw, 34px);
  border: 1px solid rgba(21, 23, 18, 0.14);
  border-radius: 8px;
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.62), rgba(255, 250, 240, 0.9)),
    linear-gradient(90deg, rgba(255, 107, 53, 0.1), transparent 50%);
  box-shadow: 12px 12px 0 rgba(21, 23, 18, 0.06);
}

.visual-copy {
  max-width: 760px;
}

.visual-copy h2 {
  margin-top: 10px;
}

.visual-copy p {
  margin-top: 10px;
}

.interview-record-card,
.interview-empty-card {
  margin-top: 28px;
  padding: 22px;
  border: 1px solid rgba(21, 23, 18, 0.12);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.7);
}

.interview-record-card {
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(260px, 0.82fr);
  gap: 18px;
}

.record-main,
.record-side-card {
  padding: 22px;
  border: 1px solid rgba(21, 23, 18, 0.1);
  border-radius: 8px;
  background: rgba(255, 250, 240, 0.74);
}

.record-status {
  display: grid;
  gap: 10px;
}

.status-badge {
  width: fit-content;
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 900;
}

.status-badge.completed {
  color: #127247;
  background: #dff5e9;
}

.status-badge.progress {
  color: #096f66;
  background: #d9f3ef;
}

.status-badge.pending {
  color: #9a5417;
  background: #ffe9cf;
}

.record-status strong {
  color: var(--ink);
  font-size: clamp(24px, 3vw, 34px);
  line-height: 1.16;
  font-weight: 950;
}

.record-status p {
  color: var(--muted);
  font-size: 14px;
  font-weight: 700;
}

.record-meta {
  margin-top: 22px;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.record-meta article {
  min-width: 0;
  padding: 14px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.72);
  border: 1px solid rgba(21, 23, 18, 0.08);
}

.record-meta span,
.record-side-card span,
.progress-head span {
  display: block;
  color: var(--muted);
  font-size: 12px;
  font-weight: 850;
}

.record-meta strong,
.progress-head strong {
  display: block;
  margin-top: 8px;
  color: var(--ink);
  font-size: 15px;
  font-weight: 950;
}

.record-progress {
  margin-top: 22px;
}

.progress-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.progress-track {
  position: relative;
  margin-top: 10px;
  height: 10px;
  border-radius: 999px;
  background: rgba(21, 23, 18, 0.1);
  overflow: hidden;
}

.progress-bar {
  position: absolute;
  inset: 0 auto 0 0;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--teal), var(--orange));
}

.record-side {
  display: grid;
  gap: 14px;
  align-content: start;
}

.tech-stack-list {
  margin-top: 14px;
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
}

.tech-stack-list i {
  padding: 7px 11px;
  border-radius: 999px;
  background: #ffffff;
  border: 1px solid rgba(21, 23, 18, 0.09);
  color: var(--ink-2);
  font-size: 12px;
  font-style: normal;
  font-weight: 850;
}

.record-actions {
  display: grid;
  gap: 10px;
}

.record-primary,
.record-ghost {
  min-height: 44px;
  padding: 0 16px;
  font-size: 14px;
}

.record-primary {
  border: 1px solid var(--ink);
  color: #ffffff;
  background: var(--ink);
  box-shadow: 5px 5px 0 var(--teal);
}

.record-ghost {
  border: 1px solid rgba(21, 23, 18, 0.14);
  color: var(--ink);
  background: #ffffff;
}

.interview-empty-card {
  text-align: left;
}

.interview-empty-card strong {
  display: block;
  color: var(--ink);
  font-size: 26px;
  line-height: 1.3;
  font-weight: 950;
}

.interview-empty-card p {
  max-width: 620px;
  margin-top: 12px;
  color: var(--muted);
  font-size: 14px;
  line-height: 1.8;
  font-weight: 600;
}

.interview-empty-card .record-primary {
  min-width: 140px;
  margin-top: 22px;
}

.login-card {
  background: rgba(255, 255, 255, 0.68);
}

.question-grid,
.role-grid {
  margin-top: 24px;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.question-card,
.role-card {
  min-width: 0;
  border: 1px solid rgba(21, 23, 18, 0.12);
  border-radius: 8px;
  background: var(--panel);
  transition: transform 0.24s ease, box-shadow 0.24s ease, border-color 0.24s ease;
}

.question-card:hover,
.role-card:hover {
  transform: translateY(-4px);
  border-color: rgba(21, 23, 18, 0.28);
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.13);
}

.question-card {
  min-height: 158px;
  padding: 20px;
  display: grid;
  align-content: start;
  gap: 10px;
}

.question-card span {
  color: var(--orange-dark);
  font-size: 12px;
  font-weight: 950;
}

.question-card h3 {
  color: var(--ink);
  font-size: 16px;
  line-height: 1.55;
  font-weight: 950;
}

.question-card p {
  color: var(--muted);
  font-size: 13px;
  font-weight: 700;
}

.role-card {
  min-height: 212px;
  padding: 22px;
  display: grid;
  gap: 12px;
  align-content: start;
}

.role-icon {
  width: 46px;
  height: 46px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  font-size: 23px;
}

.role-card h3 {
  color: var(--ink);
  font-size: 19px;
  font-weight: 950;
}

.role-card p {
  color: var(--muted);
  font-size: 14px;
  line-height: 1.7;
  font-weight: 600;
}

.role-card button {
  width: fit-content;
  min-height: 32px;
  margin-top: auto;
  border: none;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: transparent;
  color: var(--orange-dark);
  font-size: 13px;
  font-weight: 950;
  cursor: pointer;
  transition: transform 0.22s ease;
}

@media (max-width: 1080px) {
  .hero-grid {
    grid-template-columns: 1fr;
  }

  .interview-orb {
    max-width: 680px;
  }

  .path-grid,
  .question-grid,
  .role-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .path-card:nth-child(2) {
    border-right: none;
  }

  .path-card:nth-child(-n + 2) {
    border-bottom: 1px solid var(--line);
  }
}

@media (max-width: 1180px) {
  .prototype-header {
    grid-template-columns: 1fr auto;
  }

  .prototype-nav {
    grid-column: 1 / -1;
    justify-content: flex-start;
    min-width: 0;
    flex-wrap: wrap;
  }

  .interview-record-card {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 680px) {
  .hero-section {
    padding-top: 38px;
  }

  .hero-copy h1 {
    font-size: 44px;
  }

  .hero-title-main {
    white-space: normal;
    font-size: 44px;
  }

  .hero-copy h1 strong {
    font-size: 44px;
    -webkit-text-stroke-width: 1px;
  }

  .stats,
  .record-meta,
  .path-grid,
  .question-grid,
  .role-grid {
    grid-template-columns: 1fr;
  }

  .stats article,
  .stats article:not(:first-child) {
    padding: 14px 0;
    border-right: none;
    border-bottom: 1px solid var(--line);
  }

  .stats article:last-child {
    border-bottom: none;
  }

  .path-card,
  .path-card:nth-child(2),
  .path-card:nth-child(-n + 2) {
    border-right: none;
    border-bottom: 1px solid var(--line);
  }

  .path-card:last-child {
    border-bottom: none;
  }

  .interview-orb {
    min-height: auto;
    padding: 26px 18px;
  }

  .visual-section,
  .interview-record-card,
  .interview-empty-card,
  .record-main,
  .record-side-card {
    padding: 18px;
  }
}

@media (max-width: 520px) {
  .prototype-header {
    padding-inline: 14px;
  }

  .prototype-brand-copy small {
    display: none;
  }

  .prototype-actions {
    gap: 6px;
  }

  .login-link,
  .register-link {
    padding: 0 10px;
  }

  .hero-actions {
    align-items: stretch;
  }

  .primary-btn,
  .ghost-btn {
    width: 100%;
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    scroll-behavior: auto !important;
    transition: none !important;
    animation: none !important;
  }
}
</style>

