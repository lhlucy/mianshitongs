<template>
  <div class="history-page">
    <header class="history-header">
      <router-link to="/user" class="history-brand" aria-label="面视通首页">
        <span class="history-brand-mark" aria-hidden="true">
          <i></i>
          <b></b>
        </span>
        <span class="history-brand-copy">
          <strong>面视通</strong>
          <small>AI Interview Studio</small>
        </span>
      </router-link>

      <nav class="history-nav" aria-label="历史记录导航">
        <router-link v-for="item in navItems" :key="item.path" :to="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="history-actions">
        <router-link class="ghost-link" to="/user/practice">继续刷题</router-link>
        <router-link class="ink-link" to="/user/interview/ai/create">
          <el-icon><Monitor /></el-icon>
          模拟面试
        </router-link>
      </div>
    </header>

    <main class="history-main">
      <section class="history-hero" aria-labelledby="history-title">
        <div class="hero-copy">
          <span class="section-kicker">Review Console</span>
          <h1 id="history-title">把每次练习，变成下一步行动</h1>
          <p>历史记录页负责快速扫描、继续未完成任务、查看报告和删除无效记录。它不是成绩墙，而是面试训练的复盘台。</p>
        </div>

        <aside class="summary-panel" aria-label="训练统计">
          <article>
            <strong>{{ interviewHistory.length }}</strong>
            <span>面试记录</span>
          </article>
          <article>
            <strong>{{ completedInterviewCount }}</strong>
            <span>已完成面试</span>
          </article>
          <article>
            <strong>{{ practiceCards.length }}</strong>
            <span>刷题记录</span>
          </article>
          <article>
            <strong>{{ averageInterviewScore }}</strong>
            <span>平均得分</span>
          </article>
        </aside>
      </section>

      <section class="history-workbench" aria-label="历史记录工作区">
        <div class="review-tabs" role="tablist" aria-label="历史类型">
          <button type="button" :class="{ active: activeTab === 'interview' }" @click="activeTab = 'interview'">
            面试记录
            <span>{{ interviewHistory.length }}</span>
          </button>
          <button type="button" :class="{ active: activeTab === 'practice' }" @click="activeTab = 'practice'">
            刷题记录
            <span>{{ practiceCards.length }}</span>
          </button>
        </div>

        <div v-if="loading" class="loading-wrap">
          <el-skeleton :rows="7" animated />
        </div>

        <template v-else>
          <section v-if="activeTab === 'interview'" class="review-section" aria-labelledby="interview-history-title">
            <div class="section-head">
              <div>
                <span>Interview Timeline</span>
                <h2 id="interview-history-title">面试复盘</h2>
              </div>
              <small>共 {{ interviewHistory.length }} 场</small>
            </div>

            <div class="record-list">
              <article v-for="item in pagedInterviewCards" :key="item.id" class="interview-record">
                <div class="record-index">
                  <span>{{ item.order }}</span>
                  <i :class="item.completed ? 'done' : 'live'"></i>
                </div>

                <div class="record-copy">
                  <div class="record-title-row">
                    <span class="status-badge" :class="item.completed ? 'completed' : 'progress'">{{ item.statusText }}</span>
                    <h3>{{ item.title }}</h3>
                  </div>
                  <p>{{ item.time }} · 时长 {{ item.duration }} · {{ item.questions }} 道题</p>
                  <div class="tech-tags">
                    <span v-for="tech in item.techStacks" :key="tech">{{ tech }}</span>
                    <span v-if="!item.techStacks.length">未记录技术栈</span>
                  </div>
                </div>

                <div class="metric-grid">
                  <div v-for="metric in item.metrics" :key="metric.label">
                    <span>{{ metric.label }}</span>
                    <i><b :style="{ width: `${metric.value}%` }"></b></i>
                    <strong>{{ metric.valueLabel }}</strong>
                  </div>
                </div>

                <div class="score-panel">
                  <strong>{{ item.score }}</strong>
                  <span>综合评分</span>
                  <button type="button" @click="openInterviewAction(item)">
                    {{ item.completed ? '查看报告' : '继续面试' }}
                  </button>
                  <button type="button" class="danger-btn" @click="deleteInterviewRecord(item.id)">删除记录</button>
                </div>
              </article>

              <el-empty v-if="!interviewCards.length" description="暂无面试记录">
                <el-button type="primary" @click="router.push('/user/interview/ai/create')">开始模拟面试</el-button>
              </el-empty>
            </div>

            <div v-if="interviewPageCount > 1" class="pagination-wrap">
              <el-pagination
                v-model:current-page="interviewPage"
                :page-size="interviewPageSize"
                layout="prev, pager, next"
                :total="interviewHistory.length"
                background
              />
            </div>
          </section>

          <section v-else class="review-section" aria-labelledby="practice-history-title">
            <div class="section-head">
              <div>
                <span>Practice Timeline</span>
                <h2 id="practice-history-title">刷题复盘</h2>
              </div>
              <small>共 {{ practiceCards.length }} 条</small>
            </div>

            <div class="practice-list">
              <article v-for="item in practiceCards" :key="item.id" class="practice-record">
                <div class="practice-mark">
                  <el-icon><Collection /></el-icon>
                </div>
                <div class="practice-copy">
                  <h3>{{ item.title }}</h3>
                  <p>{{ item.time }} · {{ item.completedText }}</p>
                </div>
                <div class="practice-state">
                  <span :class="{ active: item.completed }">{{ item.completed ? '已完成' : '未完成' }}</span>
                  <span :class="{ active: item.viewAnswer }">{{ item.viewAnswer ? '已查看答案' : '未查看答案' }}</span>
                </div>
                <button type="button" @click="openPracticeQuestion(item.questionId)">
                  继续练习
                  <el-icon><ArrowRight /></el-icon>
                </button>
              </article>

              <el-empty v-if="!practiceCards.length" description="暂无刷题记录">
                <el-button type="primary" @click="router.push('/user/practice')">开始岗位刷题</el-button>
              </el-empty>
            </div>
          </section>
        </template>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowRight, Clock, Collection, House, Monitor, Star, User } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import aiInterviewApi, { type AIInterviewHistoryItem } from '@/api/aiInterview'
import practiceHistoryApi from '@/api/practiceHistory'

const router = useRouter()
const loading = ref(false)
const activeTab = ref<'interview' | 'practice'>('interview')
const interviewHistory = ref<AIInterviewHistoryItem[]>([])
const practiceHistory = ref<any[]>([])
const interviewPage = ref(1)
const interviewPageSize = 6

const navItems = [
  { label: '首页', path: '/user', icon: House },
  { label: '岗位刷题', path: '/user/practice', icon: Collection },
  { label: '模拟面试', path: '/user/interview/ai/create', icon: Monitor },
  { label: '历史记录', path: '/user/history', icon: Clock },
  { label: '我的收藏', path: '/user/favorites', icon: Star },
  { label: '个人中心', path: '/user/profile', icon: User }
]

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

const formatDuration = (seconds?: number) => {
  const totalSeconds = Number(seconds || 0)
  if (totalSeconds <= 0) return '0 秒'
  if (totalSeconds < 60) return `${totalSeconds} 秒`
  const minutes = Math.floor(totalSeconds / 60)
  const remainSeconds = totalSeconds % 60
  return remainSeconds ? `${minutes} 分 ${remainSeconds} 秒` : `${minutes} 分钟`
}

const completedInterviewCount = computed(() => interviewHistory.value.filter((item) => item.status === 'COMPLETED').length)
const averageInterviewScore = computed(() => {
  const scored = interviewHistory.value.map((item) => Number(item.totalScore || 0)).filter((score) => score > 0)
  if (!scored.length) return '待生成'
  return Math.round(scored.reduce((total, score) => total + score, 0) / scored.length)
})

const interviewCards = computed(() =>
  interviewHistory.value.map((item, index: number) => {
    const score = Number(item.totalScore || 0)
    const progress = Math.min(100, Math.round(((item.answeredCount || 0) / Math.max(item.questionCount || 1, 1)) * 100))
    const completed = item.status === 'COMPLETED'
    const coverage = Math.min(100, (item.questionCount || 0) * 10)
    return {
      id: item.interviewId,
      order: `${index + 1}`.padStart(2, '0'),
      title: item.title || item.targetPosition || '模拟面试',
      time: formatDateTime(item.createdAt),
      duration: formatDuration(item.duration || 0),
      questions: item.questionCount || 0,
      score,
      completed,
      status: item.status,
      statusText: completed ? '已生成报告' : '进行中',
      techStacks: item.techStacks?.slice(0, 4) || [],
      metrics: [
        { label: '答题进度', value: progress, valueLabel: `${progress}%` },
        { label: '综合得分', value: Math.min(100, score), valueLabel: score ? `${score}` : '待生成' },
        { label: '题量覆盖', value: coverage, valueLabel: `${item.questionCount || 0} 题` }
      ]
    }
  })
)

const interviewPageCount = computed(() => Math.max(1, Math.ceil(interviewCards.value.length / interviewPageSize)))

const pagedInterviewCards = computed(() => {
  const start = (interviewPage.value - 1) * interviewPageSize
  return interviewCards.value.slice(start, start + interviewPageSize)
})

const practiceCards = computed(() =>
  practiceHistory.value.map((item: any) => {
    return {
      id: item.id || `${item.questionId}-${item.practiceTime || item.createdAt || ''}`,
      questionId: Number(item.questionId || item.id || 0),
      title: item.questionTitle || item.title || `题目 ${item.questionId || ''}`,
      time: formatDateTime(item.practiceTime || item.createdAt || item.updatedAt),
      completed: Boolean(item.completed),
      completedText: item.completed ? '已完成' : '未完成',
      viewAnswer: Boolean(item.viewAnswer)
    }
  })
)

const loadHistoryData = async () => {
  loading.value = true
  try {
    const [interviewResult, practiceResult] = await Promise.allSettled([
      aiInterviewApi.getInterviewHistory(50),
      practiceHistoryApi.getUserPracticeHistory(0, 50)
    ])

    if (interviewResult.status === 'fulfilled') {
      interviewHistory.value = Array.isArray(interviewResult.value) ? interviewResult.value : []
      interviewPage.value = Math.min(interviewPage.value, Math.max(1, Math.ceil(interviewHistory.value.length / interviewPageSize)))
    } else {
      interviewHistory.value = []
      interviewPage.value = 1
    }

    if (practiceResult.status === 'fulfilled') {
      const result = practiceResult.value as any
      practiceHistory.value = result?.records || result?.list || (Array.isArray(result) ? result : [])
    } else {
      practiceHistory.value = []
    }
  } catch (error) {
    console.error('加载历史记录失败:', error)
    ElMessage.error('加载历史记录失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const openInterviewAction = (item: any) => {
  if (!item?.id) {
    ElMessage.warning('该条记录缺少面试编号，暂时无法查看')
    return
  }
  if (item.completed) {
    router.push(`/user/interview/ai/session/${item.id}?report=1`)
    return
  }
  router.push(`/user/interview/ai/session/${item.id}`)
}

const deleteInterviewRecord = async (interviewId: number) => {
  if (!interviewId) {
    ElMessage.warning('该条记录缺少面试编号，暂时无法删除')
    return
  }
  try {
    await ElMessageBox.confirm('删除后该场面试的题目、作答和报告会一起移除，是否继续？', '删除面试记录', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await aiInterviewApi.deleteInterview(interviewId)
    interviewHistory.value = interviewHistory.value.filter((item) => item.interviewId !== interviewId)
    interviewPage.value = Math.min(interviewPage.value, Math.max(1, Math.ceil(interviewHistory.value.length / interviewPageSize)))
    ElMessage.success('面试记录已删除')
  } catch (error: any) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.message || '删除面试记录失败，请稍后重试')
  }
}

const openPracticeQuestion = (questionId: number) => {
  if (!questionId) {
    ElMessage.warning('该条记录缺少题目编号，暂时无法跳转')
    return
  }
  router.push(`/question/${questionId}`)
}

onMounted(loadHistoryData)
</script>

<style scoped>
.history-page {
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

.history-header {
  position: sticky;
  top: 0;
  z-index: 50;
  min-height: 64px;
  padding: 10px clamp(18px, 4vw, 48px);
  display: grid;
  grid-template-columns: minmax(220px, 1fr) auto minmax(190px, 1fr);
  align-items: center;
  gap: 20px;
  border-bottom: 1px solid var(--line);
  background: rgba(255, 250, 240, 0.86);
  backdrop-filter: blur(18px);
}

.history-brand,
.history-nav a,
.history-actions a {
  text-decoration: none;
}

.history-brand {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.history-brand-mark {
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

.history-brand-mark i,
.history-brand-mark b {
  position: absolute;
  display: block;
  transform: none;
}

.history-brand-mark i {
  left: 8px;
  top: 9px;
  width: 22px;
  height: 15px;
  border: 3px solid var(--ink);
  border-radius: 8px;
  background: transparent;
}

.history-brand-mark i::after {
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

.history-brand-mark b {
  right: 7px;
  bottom: 8px;
  width: 10px;
  height: 10px;
  border: 2px solid var(--paper-2);
  border-radius: 999px;
  background: var(--teal);
  box-shadow: 0 0 0 2px var(--ink);
}

.history-brand-copy {
  display: grid;
  gap: 2px;
}

.history-brand-copy strong {
  color: var(--ink);
  font-size: 17px;
  font-weight: 900;
  letter-spacing: 0;
}

.history-brand-copy small {
  color: var(--muted);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.history-nav {
  min-width: max-content;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
}

.history-nav a {
  min-height: 36px;
  padding: 0 13px;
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

.history-nav a:hover,
.history-nav a.router-link-active {
  color: var(--orange-dark);
  border-color: rgba(255, 107, 53, 0.26);
  background: rgba(255, 107, 53, 0.1);
}

.history-actions {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 10px;
}

.ghost-link,
.ink-link {
  min-height: 38px;
  padding: 0 16px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 900;
}

.ghost-link {
  border: 1px solid rgba(21, 23, 18, 0.14);
  color: var(--ink);
  background: rgba(255, 255, 255, 0.52);
}

.ink-link {
  border: 1px solid var(--ink);
  color: #ffffff;
  background: var(--ink);
  box-shadow: 4px 4px 0 var(--teal);
}

.history-main {
  width: min(1180px, calc(100% - 36px));
  margin: 0 auto;
  padding: clamp(38px, 6vw, 72px) 0 76px;
}

.history-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(360px, 0.72fr);
  gap: clamp(30px, 5vw, 70px);
  align-items: end;
}

.hero-copy {
  display: grid;
  gap: 18px;
}

.section-kicker,
.section-head span {
  color: var(--orange-dark);
  font-size: 12px;
  font-weight: 950;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.hero-copy h1 {
  max-width: 780px;
  color: var(--ink);
  font-size: clamp(42px, 7vw, 76px);
  line-height: 0.98;
  font-weight: 950;
  letter-spacing: 0;
}

.hero-copy p {
  max-width: 650px;
  color: var(--ink-2);
  font-size: 16px;
  line-height: 1.9;
  font-weight: 650;
}

.summary-panel {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 250, 240, 0.58);
  box-shadow: 12px 12px 0 rgba(21, 23, 18, 0.05);
  overflow: hidden;
}

.summary-panel article {
  min-width: 0;
  padding: 20px;
  display: grid;
  gap: 6px;
  border-right: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.summary-panel article:nth-child(2n) {
  border-right: none;
}

.summary-panel article:nth-last-child(-n + 2) {
  border-bottom: none;
}

.summary-panel strong {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  color: var(--ink);
  font-size: 36px;
  line-height: 1;
  font-weight: 900;
}

.summary-panel span {
  color: var(--muted);
  font-size: 12px;
  font-weight: 850;
}

.history-workbench {
  margin-top: 38px;
  display: grid;
  gap: 18px;
}

.review-tabs {
  padding: 10px;
  display: flex;
  gap: 10px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 250, 240, 0.58);
}

.review-tabs button {
  min-height: 44px;
  padding: 0 18px;
  display: inline-flex;
  align-items: center;
  gap: 9px;
  border: 1px solid transparent;
  border-radius: 8px;
  color: var(--ink-2);
  background: transparent;
  font-size: 14px;
  font-weight: 950;
  cursor: pointer;
  transition: transform 0.22s ease, background 0.22s ease, color 0.22s ease;
}

.review-tabs button:hover {
  transform: translateY(-2px);
}

.review-tabs button.active {
  color: #ffffff;
  border-color: var(--ink);
  background: var(--ink);
  box-shadow: 4px 4px 0 var(--orange);
}

.review-tabs span {
  min-width: 24px;
  min-height: 24px;
  padding: 0 7px;
  display: inline-grid;
  place-items: center;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.2);
  font-size: 12px;
}

.loading-wrap,
.review-section {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
}

.loading-wrap {
  padding: 24px;
}

.review-section {
  padding: 22px;
  display: grid;
  gap: 18px;
}

.section-head {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 16px;
}

.section-head h2 {
  margin-top: 8px;
  color: var(--ink);
  font-size: 30px;
  line-height: 1.14;
  font-weight: 950;
}

.section-head small {
  padding: 7px 11px;
  border-radius: 999px;
  color: #096f66;
  background: rgba(14, 159, 143, 0.12);
  font-size: 12px;
  font-weight: 900;
  white-space: nowrap;
}

.record-list,
.practice-list {
  display: grid;
  gap: 14px;
}

.interview-record {
  min-width: 0;
  padding: 18px;
  display: grid;
  grid-template-columns: 52px minmax(0, 1fr) minmax(240px, 0.72fr) 148px;
  gap: 18px;
  align-items: center;
  border: 1px solid rgba(21, 23, 18, 0.12);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.52);
  transition: transform 0.24s ease, box-shadow 0.24s ease, border-color 0.24s ease;
}

.interview-record:hover,
.practice-record:hover {
  transform: translateY(-4px);
  border-color: rgba(21, 23, 18, 0.28);
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.13);
}

.record-index {
  display: grid;
  justify-items: center;
  gap: 10px;
}

.record-index span {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  color: var(--ink);
  font-size: 24px;
  font-weight: 900;
}

.record-index i {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--orange);
  box-shadow: 0 0 0 6px rgba(255, 107, 53, 0.12);
}

.record-index i.done {
  background: var(--teal);
  box-shadow: 0 0 0 6px rgba(14, 159, 143, 0.12);
}

.record-title-row {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.status-badge {
  min-height: 26px;
  padding: 0 10px;
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 900;
}

.status-badge.completed {
  color: #096f66;
  background: rgba(14, 159, 143, 0.12);
}

.status-badge.progress {
  color: var(--orange-dark);
  background: rgba(255, 107, 53, 0.12);
}

.record-copy h3,
.practice-copy h3 {
  color: var(--ink);
  font-size: 18px;
  line-height: 1.35;
  font-weight: 950;
}

.record-copy p,
.practice-copy p {
  margin-top: 8px;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.7;
  font-weight: 700;
}

.tech-tags {
  margin-top: 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tech-tags span {
  min-height: 27px;
  padding: 0 10px;
  display: inline-flex;
  align-items: center;
  border-radius: 6px;
  color: var(--ink-2);
  background: rgba(255, 255, 255, 0.55);
  border: 1px solid rgba(21, 23, 18, 0.08);
  font-size: 12px;
  font-weight: 850;
}

.metric-grid {
  display: grid;
  gap: 12px;
}

.metric-grid div {
  min-width: 0;
  display: grid;
  grid-template-columns: 70px minmax(70px, 1fr) 58px;
  align-items: center;
  gap: 10px;
}

.metric-grid span {
  color: var(--muted);
  font-size: 12px;
  font-weight: 850;
}

.metric-grid i {
  height: 7px;
  overflow: hidden;
  border-radius: 999px;
  background: rgba(21, 23, 18, 0.1);
}

.metric-grid b {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--teal), var(--orange));
}

.metric-grid strong {
  color: var(--ink);
  font-size: 12px;
  font-weight: 950;
  text-align: right;
}

.score-panel {
  min-height: 164px;
  padding-left: 18px;
  display: grid;
  align-content: center;
  gap: 8px;
  border-left: 1px solid var(--line);
}

.score-panel strong {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  color: var(--ink);
  font-size: 42px;
  line-height: 0.9;
  font-weight: 900;
}

.score-panel span {
  color: var(--muted);
  font-size: 12px;
  font-weight: 850;
}

.score-panel button,
.practice-record button {
  min-height: 36px;
  padding: 0 14px;
  border-radius: 8px;
  border: 1px solid var(--ink);
  color: #ffffff;
  background: var(--ink);
  font-size: 12px;
  font-weight: 950;
  cursor: pointer;
}

.score-panel .danger-btn {
  color: #b73434;
  border-color: rgba(183, 52, 52, 0.2);
  background: rgba(183, 52, 52, 0.08);
}

.practice-record {
  min-width: 0;
  padding: 18px;
  display: grid;
  grid-template-columns: 48px minmax(0, 1fr) minmax(210px, auto) auto;
  gap: 16px;
  align-items: center;
  border: 1px solid rgba(21, 23, 18, 0.12);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.52);
  transition: transform 0.24s ease, box-shadow 0.24s ease, border-color 0.24s ease;
}

.practice-mark {
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  color: #096f66;
  background: rgba(14, 159, 143, 0.12);
  font-size: 21px;
}

.practice-state {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.practice-state span {
  min-height: 28px;
  padding: 0 10px;
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  color: var(--orange-dark);
  background: rgba(255, 107, 53, 0.1);
  font-size: 12px;
  font-weight: 900;
}

.practice-state span.active {
  color: #096f66;
  background: rgba(14, 159, 143, 0.12);
}

.practice-record button {
  min-width: 112px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  box-shadow: 4px 4px 0 var(--orange);
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 1180px) {
  .history-header {
    grid-template-columns: 1fr auto;
  }

  .history-nav {
    grid-column: 1 / -1;
    justify-content: flex-start;
    min-width: 0;
    flex-wrap: wrap;
  }

  .history-hero,
  .interview-record {
    grid-template-columns: 1fr;
  }

  .score-panel {
    min-height: auto;
    padding-left: 0;
    padding-top: 16px;
    border-left: none;
    border-top: 1px solid var(--line);
  }
}

@media (max-width: 760px) {
  .history-header {
    padding-inline: 14px;
  }

  .history-nav a span,
  .history-brand-copy small,
  .ghost-link {
    display: none;
  }

  .history-main {
    width: min(100% - 28px, 1180px);
    padding-top: 38px;
  }

  .hero-copy h1 {
    font-size: 42px;
  }

  .summary-panel,
  .practice-record {
    grid-template-columns: 1fr;
  }

  .summary-panel article,
  .summary-panel article:nth-child(2n),
  .summary-panel article:nth-last-child(-n + 2) {
    border-right: none;
    border-bottom: 1px solid var(--line);
  }

  .summary-panel article:last-child {
    border-bottom: none;
  }

  .review-section {
    padding: 16px;
  }

  .review-tabs {
    flex-direction: column;
  }

  .section-head {
    align-items: start;
    flex-direction: column;
  }

  .metric-grid div {
    grid-template-columns: 1fr;
    gap: 6px;
  }

  .metric-grid strong {
    text-align: left;
  }

  .practice-record button {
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


