<template>
  <div class="practice-page" :class="{ practicing: isPracticing }">
    <template v-if="!isPracticing">
      <header class="practice-header">
        <router-link to="/user" class="practice-brand" aria-label="面视通首页">
          <span class="practice-brand-mark" aria-hidden="true">
            <i></i>
            <b></b>
          </span>
          <span class="practice-brand-copy">
            <strong>面视通</strong>
            <small>AI Interview Studio</small>
          </span>
        </router-link>

        <nav class="practice-nav" aria-label="岗位刷题导航">
          <router-link v-for="item in navItems" :key="item.path" :to="item.path">
            <el-icon><component :is="item.icon" /></el-icon>
            <span>{{ item.label }}</span>
          </router-link>
        </nav>

        <div class="practice-actions">
          <router-link v-if="!isAuthenticated" class="login-link" to="/login">登录</router-link>
          <router-link v-if="!isAuthenticated" class="register-link" to="/register">免费注册</router-link>
          <div v-else class="user-chip" aria-label="当前用户">
            <span>{{ userInitial }}</span>
            <strong>{{ displayName }}</strong>
          </div>
        </div>
      </header>

      <main class="role-page">
        <section class="role-hero">
          <div class="role-hero-copy">
            <span class="section-kicker">Practice Center</span>
            <h1>按目标岗位，进入专项刷题节奏</h1>
            <p>选择岗位后开始高频题训练。系统会同步完成进度、收藏状态和题目答案，让每次练习都能沉淀到复盘路径里。</p>
          </div>

          <div class="practice-summary">
            <article>
              <strong>{{ practiceStats.completedCount }}</strong>
              <span>已完成题目</span>
            </article>
            <article>
              <strong>{{ practiceStats.totalCount }}</strong>
              <span>练习记录总量</span>
            </article>
            <article>
              <strong>{{ roleCards.length }}</strong>
              <span>可选岗位</span>
            </article>
          </div>
        </section>

        <section class="role-toolbar" aria-label="岗位筛选">
          <el-input v-model="searchText" class="role-search" placeholder="搜索岗位名称">
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>

          <div class="category-tabs">
            <button
              v-for="category in categories"
              :key="category"
              type="button"
              :class="{ active: activeCategory === category }"
              @click="activeCategory = category"
            >
              {{ category }}
            </button>
          </div>
        </section>

        <section class="role-grid" aria-label="岗位列表">
          <article v-for="role in filteredRoles" :key="role.code" class="role-card" @click="enterRole(role.code)">
            <div class="role-card-top">
              <div class="role-mark" :style="{ color: role.color, background: `${role.color}14` }">
                {{ role.shortName }}
              </div>
              <div>
                <h2>{{ role.name }}</h2>
                <span>{{ role.category }}</span>
              </div>
              <el-icon class="arrow"><Right /></el-icon>
            </div>

            <div class="progress-track">
              <i :style="{ width: `${role.progress}%`, background: role.color }"></i>
            </div>

            <div class="role-meta">
              <span>已完成 {{ role.progress }}%</span>
              <span>{{ role.done }} / {{ role.total }} 题</span>
              <button type="button" :class="{ start: role.progress === 0 }">
                {{ role.progress > 0 ? '继续刷题' : '开始刷题' }}
              </button>
            </div>
          </article>
        </section>
      </main>
    </template>

    <template v-else>
      <header class="practice-session-header">
        <button type="button" class="session-brand" @click="backToRoles" aria-label="返回岗位选择">
          <span class="practice-brand-mark" aria-hidden="true">
            <i></i>
            <b></b>
          </span>
          <span>
            <strong>岗位刷题</strong>
            <small>{{ currentRole.name }}</small>
          </span>
        </button>

        <nav class="practice-nav compact" aria-label="刷题页导航">
          <router-link v-for="item in navItems.slice(0, 5)" :key="item.path" :to="item.path">
            <el-icon><component :is="item.icon" /></el-icon>
            <span>{{ item.label }}</span>
          </router-link>
        </nav>

        <div class="session-progress">
          <span>{{ currentMeta.done }} / {{ currentMeta.total }} 已完成</span>
          <i><b :style="{ width: `${currentRole.progress}%` }"></b></i>
        </div>
      </header>

      <main class="question-workspace">
        <aside class="question-sidebar">
          <div class="question-search">
            <button type="button" class="back-link" @click="backToRoles">
              <el-icon><ArrowLeft /></el-icon>
              岗位刷题
            </button>
            <strong>{{ currentRole.name }}</strong>
            <el-input v-model="questionSearch" placeholder="搜索题目...">
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </div>

          <div class="question-tabs">
            <button type="button" :class="{ active: questionTab === 'all' }" @click="questionTab = 'all'">
              全部({{ currentMeta.total }})
            </button>
            <button type="button" :class="{ active: questionTab === 'todo' }" @click="questionTab = 'todo'">
              未完成({{ currentMeta.total - currentMeta.done }})
            </button>
          </div>

          <div class="question-list">
            <button
              v-for="question in filteredQuestions"
              :key="question.id"
              type="button"
              :class="['question-row', { active: question.id === activeQuestion.id }]"
              @click="setQuestion(question.id)"
            >
              <span :class="['question-no', { done: question.done }]">
                {{ getQuestionNo(question.id) }}
              </span>
              <span class="question-copy">
                <strong>{{ compactTitle(question.title) }}</strong>
                <small>{{ question.category }} · {{ question.difficulty }}</small>
              </span>
              <span class="question-actions">
                <button
                  type="button"
                  class="favorite-toggle"
                  :class="{ active: favoriteQuestionIds.has(question.id) }"
                  @click.stop="toggleFavorite(question.id)"
                >
                  <el-icon>
                    <StarFilled v-if="favoriteQuestionIds.has(question.id)" />
                    <Star v-else />
                  </el-icon>
                </button>
              </span>
            </button>
          </div>
        </aside>

        <section class="question-main">
          <header class="question-topbar">
            <div class="crumb">
              <button type="button" @click="backToRoles">
                <el-icon><ArrowLeft /></el-icon>
              </button>
              <span>岗位刷题</span>
              <em>›</em>
              <strong>{{ currentRole.name }}</strong>
            </div>
            <div class="top-actions">
              <span>{{ currentMeta.done }} / {{ currentMeta.total }} 已完成</span>
              <el-icon><Setting /></el-icon>
            </div>
          </header>

          <article class="question-content">
            <div class="tag-row">
              <span class="question-index">第 {{ activeQuestionNo }} 题</span>
              <span>{{ activeQuestion.difficulty }}</span>
              <span>高频考题</span>
            </div>

            <h1>{{ activeQuestion.title }}</h1>
            <p class="question-intro">{{ activeQuestion.detail }}</p>

            <div class="topic-tags">
              <span v-for="point in activeQuestion.points.slice(0, 3)" :key="point">{{ pointLabel(point) }}</span>
            </div>

            <section class="answer-card">
              <div class="answer-head">
                <h2>参考答案</h2>
                <button type="button" @click="toggleAnswerVisible">
                  <el-icon><Hide /></el-icon>
                  {{ answerVisible ? '隐藏答案' : '显示答案' }}
                </button>
              </div>

              <div v-if="answerVisible" class="answer-body">
                <h3>{{ shortAnswerTitle }}</h3>
                <div class="answer-markdown markdown-preview" v-html="formattedAnswerHtml"></div>
              </div>
              <div v-else class="answer-mask">答案已隐藏</div>
            </section>
          </article>

          <footer class="question-footer">
            <button type="button" :disabled="questionIndex === 0" @click="goPrev">
              <el-icon><ArrowLeft /></el-icon>
              上一题
            </button>
            <span>{{ activeQuestionNo }} / {{ questions.length }}</span>
            <button type="button" class="next-btn" :disabled="questionIndex === questions.length - 1" @click="goNext">
              下一题
              <el-icon><Right /></el-icon>
            </button>
          </footer>
        </section>
      </main>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import DOMPurify from 'dompurify'
import MarkdownIt from 'markdown-it'
import {
  ArrowLeft,
  Clock,
  Collection,
  Hide,
  House,
  Monitor,
  Right,
  Search,
  Setting,
  Star,
  StarFilled,
  User
} from '@element-plus/icons-vue'
import { useRoleBanks } from '@/data/interviewData'
import userApi, { emptyPracticeStats } from '@/api/user'
import service from '@/utils/axios'
import { getAvatarInitial, getDisplayName, isAuthenticated, loadCurrentUser, refreshAuthState } from '@/utils/auth'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const { roleBanks } = useRoleBanks()
const practiceStats = ref({ ...emptyPracticeStats })
const completedQuestionIds = ref<Set<number>>(new Set())
const favoriteQuestionIds = ref<Set<number>>(new Set())
const viewedQuestionIds = ref<Set<number>>(new Set())
const detailLoadingId = ref<number | null>(null)
const questionDetails = ref<Record<number, { questionText?: string; answerText?: string }>>({})
const displayName = computed(() => getDisplayName())
const userInitial = computed(() => getAvatarInitial())
const markdown = new MarkdownIt({
  html: false,
  linkify: true,
  breaks: true,
  typographer: false
})

const navItems = [
  { label: '首页', path: '/user', icon: House },
  { label: '岗位刷题', path: '/user/practice', icon: Collection },
  { label: '模拟面试', path: '/user/interview/ai/create', icon: Monitor },
  { label: '历史记录', path: '/user/history', icon: Clock },
  { label: '我的收藏', path: '/user/favorites', icon: Star },
  { label: '个人中心', path: '/user/profile', icon: User }
]

const categories = ['全部', '后端开发', '前端开发', '算法/AI', '运维/大数据']
const searchText = ref('')
const questionSearch = ref('')
const activeCategory = ref('全部')
const questionTab = ref<'all' | 'todo'>('all')
const answerVisible = ref(false)
const activeQuestionId = ref<number | null>(null)

const shortNameMap: Record<string, string> = {
  java_backend: 'Java',
  frontend: 'FE',
  python: 'Py',
  algorithm: 'AI'
}

const groupMap: Record<string, string> = {
  java_backend: '后端开发',
  frontend: '前端开发',
  python: '后端开发',
  algorithm: '算法/AI'
}

const roleCards = computed(() =>
  roleBanks.value.map((role) => {
    const questions = role.questions.map((question) => ({
      ...question,
      done: completedQuestionIds.value.has(question.id)
    }))
    const total = questions.length
    const done = questions.filter((question) => question.done).length

    return {
      ...role,
      questions,
      shortName: shortNameMap[role.code] || role.name.slice(0, 2),
      category: groupMap[role.code] || '综合岗位',
      group: groupMap[role.code] || '全部',
      progress: total > 0 ? Math.round((done / total) * 100) : 0,
      done,
      total
    }
  })
)

const filteredRoles = computed(() => {
  const keyword = searchText.value.trim().toLowerCase()
  return roleCards.value.filter((role) => {
    const matchCategory = activeCategory.value === '全部' || role.group === activeCategory.value
    const matchKeyword = !keyword || `${role.name}${role.subtitle}${role.category}`.toLowerCase().includes(keyword)
    return matchCategory && matchKeyword
  })
})

const routeRole = computed(() => (typeof route.query.role === 'string' ? route.query.role : ''))
const isPracticing = computed(() => roleBanks.value.some((role) => role.code === routeRole.value))
const currentRole = computed(() => roleCards.value.find((role) => role.code === routeRole.value) || roleCards.value[0] || {
  code: 'java_backend',
  name: '岗位刷题',
  subtitle: '',
  color: '#ff5a2a',
  icon: Monitor,
  hotQuestion: '',
  heat: '',
  focus: [],
  questions: [],
  shortName: 'AI',
  category: '综合岗位',
  group: '全部',
  progress: 0,
  done: 0,
  total: 0
})
const currentMeta = computed(() => ({
  total: currentRole.value.total,
  done: currentRole.value.done
}))
const questions = computed(() => currentRole.value?.questions || [])
const filteredQuestions = computed(() => {
  const keyword = questionSearch.value.trim().toLowerCase()
  return questions.value.filter((question) => {
    const matchTab = questionTab.value === 'all' || !question.done
    const matchKeyword = !keyword || question.title.toLowerCase().includes(keyword)
    return matchTab && matchKeyword
  })
})
const renderMarkdown = (content?: string, hiddenTitles: string[] = []) => {
  if (!content) return ''

  const normalizedContent = hiddenTitles.reduce((result, title) => {
    const escapedTitle = title.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    return result
      .replace(new RegExp(`^#\\s*${escapedTitle}\\s*$`, 'gim'), '')
      .replace(new RegExp(`^##\\s*${escapedTitle}\\s*$`, 'gim'), '')
      .replace(new RegExp(`^###\\s*${escapedTitle}\\s*$`, 'gim'), '')
  }, content).trim()

  return DOMPurify.sanitize(markdown.render(normalizedContent))
}

const activeQuestion = computed(() => {
  const source = filteredQuestions.value.length ? filteredQuestions.value : questions.value
  const question = source.find((item) => item.id === activeQuestionId.value) || source[0]
  if (question) {
    const detail = questionDetails.value[question.id]
    return {
      ...question,
      detail: detail?.questionText || question.detail,
      answerMarkdown: detail?.answerText || question.answer.join('\n\n'),
      answer: detail?.answerText
        ? detail.answerText.split(/\n+/).map((item) => item.trim()).filter(Boolean)
        : question.answer
    }
  }

  return {
    id: 0,
    title: '暂无题目',
    difficulty: '中等',
    category: '真实题库',
    done: false,
    detail: '当前岗位暂未查询到可练习题目。',
    points: [],
    answerMarkdown: '请先在后台导入或创建该岗位的题目。',
    answer: ['请先在后台导入或创建该岗位的题目。']
  }
})
const questionIndex = computed(() => questions.value.findIndex((question) => question.id === activeQuestion.value.id))
const activeQuestionNo = computed(() => Math.max(questionIndex.value + 1, 1))
const shortAnswerTitle = computed(() => compactTitle(activeQuestion.value.title).replace(/[？?。.]$/, ''))
const formattedAnswerHtml = computed(() => renderMarkdown(activeQuestion.value.answerMarkdown, ['回答重点', '参考答案', '答案']))

const enterRole = (code: string) => {
  router.push({ path: '/user/practice', query: { role: code } })
}

const backToRoles = () => {
  router.push('/user/practice')
}

const setQuestion = (id: number) => {
  activeQuestionId.value = id
  answerVisible.value = false
  loadQuestionDetail(id)
}

const toggleAnswerVisible = () => {
  answerVisible.value = !answerVisible.value
}

const compactTitle = (title: string) => title.replace(/^请详述\s*/, '').replace(/^如何向面试官解释\s*/, '如何解释 ')
const pointLabel = (text: string) => text.split('、')[0].replace(/[，。,.].*$/, '').slice(0, 8)
const getQuestionNo = (id: number) => {
  const index = questions.value.findIndex((question) => question.id === id)
  return index >= 0 ? index + 1 : 1
}

const goPrev = () => {
  if (questionIndex.value <= 0) return
  setQuestion(questions.value[questionIndex.value - 1].id)
}

const goNext = () => {
  if (questionIndex.value >= questions.value.length - 1) return
  setQuestion(questions.value[questionIndex.value + 1].id)
}

watch(
  () => route.query.role,
  () => {
    const firstQuestion = currentRole.value.questions[0]
    activeQuestionId.value = firstQuestion?.id || null
    questionSearch.value = ''
    questionTab.value = 'all'
    answerVisible.value = false
  },
  { immediate: true }
)

watch(
  () => activeQuestion.value.id,
  (id) => {
    if (id) loadQuestionDetail(id)
  },
  { immediate: true }
)

const loadUserPracticeData = async () => {
  if (!isAuthenticated.value) return
  const [statsResult, completedResult] = await Promise.allSettled([
    userApi.getPracticeStats(),
    userApi.getCompletedQuestionIds()
  ])

  if (statsResult.status === 'fulfilled') {
    practiceStats.value = statsResult.value
  }
  if (completedResult.status === 'fulfilled') {
    completedQuestionIds.value = new Set(completedResult.value)
  }
}

const loadFavorites = async () => {
  if (!isAuthenticated.value) return
  try {
    const response = await service.get('/api/questions/favorites', {
      params: { page: 0, size: 200 }
    }) as any
    const records = response?.data?.records || response?.records || []
    favoriteQuestionIds.value = new Set(
      records
        .map((item: any) => Number(item.id))
        .filter((id: number) => Number.isFinite(id) && id > 0)
    )
  } catch (error) {
    console.error('加载收藏列表失败:', error)
  }
}

const loadQuestionDetail = async (id: number) => {
  if (!id || questionDetails.value[id] || detailLoadingId.value === id) return
  detailLoadingId.value = id
  try {
    const response = await service.get(`/api/questions/detail/${id}`)
    const detail = response.data || {}
    questionDetails.value = {
      ...questionDetails.value,
      [id]: {
        questionText: detail.questionText || detail.description,
        answerText: detail.answerText
      }
    }
  } finally {
    detailLoadingId.value = null
  }
}

const toggleFavorite = async (questionId: number) => {
  if (!isAuthenticated.value) {
    ElMessage.warning('请先登录')
    return
  }

  const favorited = favoriteQuestionIds.value.has(questionId)

  try {
    if (favorited) {
      await service.delete(`/api/favorites/${questionId}`, { data: {} })
    } else {
      await service.post(`/api/favorites/${questionId}`, {})
    }

    const next = new Set(favoriteQuestionIds.value)
    if (favorited) {
      next.delete(questionId)
    } else {
      next.add(questionId)
    }
    favoriteQuestionIds.value = next
    ElMessage.success(favorited ? '已取消收藏' : '收藏成功')
  } catch (error: any) {
    console.error('收藏操作失败:', error)
    ElMessage.error(error?.message || '收藏操作失败，请稍后重试')
  }
}

watch(answerVisible, async (visible) => {
  if (!visible || !isAuthenticated.value || !activeQuestion.value.id) return
  if (viewedQuestionIds.value.has(activeQuestion.value.id)) return

  viewedQuestionIds.value = new Set(viewedQuestionIds.value).add(activeQuestion.value.id)
  await userApi.recordPractice(activeQuestion.value.id, true, 1000).catch(() => null)
  await loadUserPracticeData()
})

onMounted(async () => {
  refreshAuthState()
  if (isAuthenticated.value) {
    await loadCurrentUser().catch(() => refreshAuthState())
  }
  await Promise.all([loadUserPracticeData(), loadFavorites()])
})
</script>

<style scoped>
.practice-page {
  min-height: 100vh;
  --ink: #151712;
  --ink-2: #30342b;
  --muted: #6e7569;
  --paper: #f6eddb;
  --paper-2: #fffaf0;
  --line: rgba(21, 23, 18, 0.12);
  --orange: #ff6b35;
  --orange-dark: #cf4119;
  --teal: #0e9f8f;
  --green-soft: #d8efe4;
  --panel: rgba(255, 252, 244, 0.86);
  background: var(--paper);
  color: var(--ink);
}

.practice-page.practicing {
  height: 100vh;
  min-height: 0;
  display: grid;
  grid-template-rows: auto minmax(0, 1fr);
  overflow: hidden;
}

.practice-header,
.practice-session-header {
  position: sticky;
  top: 0;
  z-index: 50;
  min-height: 64px;
  padding: 10px clamp(18px, 4vw, 48px);
  display: grid;
  grid-template-columns: minmax(220px, 1fr) auto minmax(180px, 1fr);
  align-items: center;
  gap: 20px;
  border-bottom: 1px solid var(--line);
  background: rgba(255, 250, 240, 0.88);
  backdrop-filter: blur(18px);
}

.practice-brand,
.practice-nav a,
.login-link,
.register-link {
  text-decoration: none;
}

.practice-brand,
.session-brand {
  min-width: 0;
  display: inline-flex;
  align-items: center;
  gap: 12px;
}

.session-brand {
  border: none;
  background: transparent;
  cursor: pointer;
  text-align: left;
}

.practice-brand-mark {
  position: relative;
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  border: 1px solid rgba(21, 23, 18, 0.18);
  border-radius: 10px;
  background: var(--paper-2);
  box-shadow: 5px 5px 0 var(--orange);
}

.practice-brand-mark i,
.practice-brand-mark b {
  position: absolute;
  display: block;
  transform: none;
}

.practice-brand-mark i {
  left: 8px;
  top: 9px;
  width: 22px;
  height: 15px;
  border: 3px solid var(--ink);
  border-radius: 8px;
  background: transparent;
}

.practice-brand-mark i::after {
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

.practice-brand-mark b {
  right: 7px;
  bottom: 8px;
  width: 10px;
  height: 10px;
  border: 2px solid var(--paper-2);
  border-radius: 999px;
  background: var(--teal);
  box-shadow: 0 0 0 2px var(--ink);
}

.practice-brand-copy,
.session-brand span:last-child {
  min-width: 0;
  display: grid;
  gap: 2px;
}

.practice-brand-copy strong,
.session-brand strong {
  color: var(--ink);
  font-size: 17px;
  font-weight: 900;
  letter-spacing: 0;
}

.practice-brand-copy small,
.session-brand small {
  color: var(--muted);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.practice-nav {
  min-width: max-content;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  overflow: visible;
}

.practice-nav a {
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

.practice-nav a:hover,
.practice-nav a.router-link-active {
  color: var(--orange-dark);
  border-color: rgba(255, 107, 53, 0.26);
  background: rgba(255, 107, 53, 0.1);
}

.practice-nav.compact {
  justify-content: flex-start;
}

.practice-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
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

.user-chip {
  max-width: 210px;
  min-height: 38px;
  padding: 0 12px 0 4px;
  display: inline-flex;
  align-items: center;
  gap: 9px;
  border: 1px solid rgba(21, 23, 18, 0.12);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.5);
}

.user-chip span {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: #ffffff;
  background: var(--ink);
  box-shadow: 4px 4px 0 rgba(14, 159, 143, 0.22);
  font-weight: 900;
}

.user-chip strong {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--ink);
  font-size: 13px;
  font-weight: 900;
}

.role-page {
  width: min(1180px, calc(100% - 36px));
  margin: 0 auto;
  padding: clamp(38px, 6vw, 72px) 0 76px;
}

.role-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(320px, 0.82fr);
  gap: clamp(28px, 5vw, 64px);
  align-items: end;
}

.role-hero-copy {
  display: grid;
  gap: 18px;
}

.section-kicker {
  color: var(--orange-dark);
  font-size: 12px;
  font-weight: 950;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.role-hero h1 {
  max-width: 760px;
  color: var(--ink);
  font-size: clamp(42px, 7vw, 76px);
  line-height: 0.98;
  font-weight: 950;
  letter-spacing: 0;
}

.role-hero p {
  max-width: 640px;
  color: var(--ink-2);
  font-size: 16px;
  line-height: 1.9;
  font-weight: 650;
}

.practice-summary {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.practice-summary article {
  min-width: 0;
  padding: 18px;
  display: grid;
  gap: 4px;
  border-right: 1px solid var(--line);
}

.practice-summary article:first-child {
  padding-left: 0;
}

.practice-summary article:last-child {
  border-right: none;
}

.practice-summary strong {
  color: var(--ink);
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  font-size: 34px;
  line-height: 1;
  font-weight: 900;
}

.practice-summary span {
  color: var(--muted);
  font-size: 12px;
  font-weight: 850;
}

.role-toolbar {
  margin-top: 38px;
  padding: 18px;
  display: grid;
  grid-template-columns: minmax(260px, 380px) minmax(0, 1fr);
  gap: 16px;
  align-items: center;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 250, 240, 0.58);
  box-shadow: 12px 12px 0 rgba(21, 23, 18, 0.05);
}

.role-search {
  width: 100%;
}

:deep(.role-search .el-input__wrapper),
:deep(.question-search .el-input__wrapper) {
  min-height: 42px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.6);
  box-shadow: 0 0 0 1px rgba(21, 23, 18, 0.12) inset;
}

.category-tabs {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  flex-wrap: wrap;
}

.category-tabs button {
  min-height: 34px;
  padding: 0 16px;
  border: 1px solid rgba(21, 23, 18, 0.14);
  border-radius: 8px;
  color: var(--ink-2);
  background: rgba(255, 255, 255, 0.45);
  font-size: 13px;
  font-weight: 850;
  cursor: pointer;
  transition: transform 0.22s ease, background 0.22s ease, color 0.22s ease;
}

.category-tabs button:hover {
  transform: translateY(-2px);
}

.category-tabs button.active {
  color: #ffffff;
  border-color: var(--ink);
  background: var(--ink);
  box-shadow: 4px 4px 0 var(--orange);
}

.role-grid {
  margin-top: 30px;
  display: grid;
  grid-template-columns: repeat(2, minmax(280px, 1fr));
  gap: 18px;
}

.role-card {
  min-height: 190px;
  padding: 22px;
  display: grid;
  gap: 22px;
  border: 1px solid rgba(21, 23, 18, 0.12);
  border-radius: 8px;
  background: var(--panel);
  cursor: pointer;
  transition: transform 0.24s ease, box-shadow 0.24s ease, border-color 0.24s ease;
}

.role-card:hover {
  transform: translateY(-4px);
  border-color: rgba(21, 23, 18, 0.28);
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.13);
}

.role-card-top {
  display: grid;
  grid-template-columns: 52px minmax(0, 1fr) 24px;
  align-items: center;
  gap: 14px;
}

.role-mark {
  width: 52px;
  height: 52px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 950;
}

.role-card h2 {
  color: var(--ink);
  font-size: 20px;
  font-weight: 950;
}

.role-card-top span {
  display: block;
  margin-top: 4px;
  color: var(--muted);
  font-size: 12px;
  font-weight: 800;
}

.arrow {
  color: var(--muted);
}

.progress-track {
  height: 6px;
  border-radius: 999px;
  overflow: hidden;
  background: rgba(21, 23, 18, 0.1);
}

.progress-track i {
  display: block;
  height: 100%;
  border-radius: inherit;
}

.role-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  color: var(--muted);
  font-size: 13px;
  font-weight: 750;
}

.role-meta button {
  margin-left: auto;
  min-height: 32px;
  padding: 0 14px;
  border: 1px solid rgba(207, 65, 25, 0.18);
  border-radius: 8px;
  color: var(--orange-dark);
  background: rgba(255, 107, 53, 0.1);
  font-size: 12px;
  font-weight: 950;
  cursor: pointer;
}

.role-meta button.start {
  color: #096f66;
  border-color: rgba(14, 159, 143, 0.18);
  background: rgba(14, 159, 143, 0.1);
}

.practice-session-header {
  position: relative;
  grid-template-columns: minmax(230px, 0.78fr) minmax(0, 1fr) minmax(210px, 0.7fr);
}

.session-progress {
  justify-self: end;
  width: min(240px, 100%);
  display: grid;
  gap: 7px;
}

.session-progress span {
  color: var(--ink);
  text-align: right;
  font-size: 12px;
  font-weight: 900;
}

.session-progress i {
  height: 7px;
  border-radius: 999px;
  background: rgba(21, 23, 18, 0.1);
  overflow: hidden;
}

.session-progress b {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--teal), var(--orange));
}

.question-workspace {
  min-height: 0;
  display: grid;
  grid-template-columns: 350px minmax(0, 1fr);
  overflow: hidden;
  border-top: 1px solid rgba(21, 23, 18, 0.05);
  background: var(--paper);
}

.question-sidebar {
  min-width: 0;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border-right: 1px solid var(--line);
  background: rgba(255, 250, 240, 0.74);
}

.question-search {
  padding: 18px 16px 14px;
  display: grid;
  gap: 12px;
  border-bottom: 1px solid var(--line);
}

.back-link {
  width: fit-content;
  border: none;
  background: transparent;
  color: var(--muted);
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 850;
  cursor: pointer;
}

.question-search strong {
  color: var(--ink);
  font-size: 18px;
  font-weight: 950;
}

.question-tabs {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  border-bottom: 1px solid var(--line);
}

.question-tabs button {
  min-height: 42px;
  border: none;
  background: rgba(255, 255, 255, 0.28);
  color: var(--muted);
  font-weight: 950;
  cursor: pointer;
}

.question-tabs button.active {
  color: var(--ink);
  box-shadow: inset 0 -3px 0 var(--orange);
}

.question-list {
  flex: 1;
  min-height: 0;
  overflow: auto;
  scrollbar-gutter: stable;
}

.question-row {
  width: 100%;
  min-height: 62px;
  padding: 12px 14px;
  display: grid;
  grid-template-columns: 28px minmax(0, 1fr) 34px;
  gap: 10px;
  border: none;
  border-bottom: 1px solid rgba(21, 23, 18, 0.08);
  background: transparent;
  text-align: left;
  cursor: pointer;
}

.question-row.active {
  background: rgba(255, 107, 53, 0.09);
  box-shadow: inset 4px 0 0 var(--orange);
}

.question-no {
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  border-radius: 6px;
  color: var(--muted);
  background: rgba(21, 23, 18, 0.08);
  font-size: 12px;
  font-weight: 950;
}

.question-no.done {
  color: #096f66;
  background: rgba(14, 159, 143, 0.12);
}

.question-copy {
  min-width: 0;
  display: grid;
  gap: 5px;
}

.question-copy strong {
  color: var(--ink-2);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 14px;
  font-weight: 900;
}

.question-copy small {
  color: var(--muted);
  font-size: 12px;
}

.question-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
}

.favorite-toggle {
  width: 30px;
  height: 30px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: none;
  border-radius: 8px;
  color: var(--muted);
  background: transparent;
  cursor: pointer;
  transition: color 0.2s ease, background 0.2s ease, transform 0.2s ease;
}

.favorite-toggle:hover {
  color: #b9770e;
  background: rgba(255, 181, 71, 0.16);
  transform: translateY(-1px);
}

.favorite-toggle.active {
  color: #b9770e;
  background: rgba(255, 181, 71, 0.16);
}

.question-main {
  min-width: 0;
  min-height: 0;
  display: grid;
  grid-template-rows: 54px minmax(0, 1fr) 66px;
  overflow: hidden;
  background: rgba(255, 250, 240, 0.42);
}

.question-topbar {
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--line);
  background: rgba(255, 250, 240, 0.58);
}

.crumb,
.top-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.crumb button {
  border: none;
  background: transparent;
  color: var(--muted);
  cursor: pointer;
}

.crumb span,
.crumb em {
  color: var(--muted);
  font-style: normal;
}

.crumb strong {
  color: var(--ink);
}

.top-actions {
  color: var(--orange-dark);
  font-size: 13px;
  font-weight: 950;
}

.question-content {
  min-height: 0;
  overflow: auto;
  padding: clamp(34px, 5vw, 68px) clamp(22px, 4vw, 46px) 34px;
  display: flex;
  flex-direction: column;
  scrollbar-gutter: stable;
}

.tag-row,
.topic-tags {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.tag-row span {
  min-height: 25px;
  padding: 0 12px;
  display: inline-flex;
  align-items: center;
  border-radius: 6px;
  color: var(--orange-dark);
  background: rgba(255, 107, 53, 0.1);
  font-size: 12px;
  font-weight: 950;
}

.tag-row .question-index {
  color: #ffffff;
  background: var(--ink);
}

.question-content h1 {
  max-width: 920px;
  margin-top: 32px;
  color: var(--ink);
  font-size: clamp(25px, 3vw, 38px);
  line-height: 1.36;
  font-weight: 950;
}

.question-intro {
  max-width: 860px;
  margin-top: 18px;
  color: var(--ink-2);
  line-height: 1.9;
  font-size: 15px;
  font-weight: 600;
}

.topic-tags {
  margin-top: 18px;
}

.topic-tags span {
  min-height: 27px;
  padding: 0 12px;
  display: inline-flex;
  align-items: center;
  border-radius: 6px;
  color: var(--muted);
  background: rgba(255, 255, 255, 0.5);
  font-size: 12px;
  font-weight: 850;
}

.answer-card {
  flex: 1;
  min-height: 210px;
  margin-top: 48px;
  padding: 22px;
  display: flex;
  flex-direction: column;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
}

.answer-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.answer-head h2 {
  color: var(--ink);
  font-size: 18px;
  font-weight: 950;
}

.answer-head button {
  min-height: 34px;
  padding: 0 14px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid rgba(21, 23, 18, 0.13);
  border-radius: 8px;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.48);
  font-size: 12px;
  font-weight: 950;
  cursor: pointer;
}

.answer-body {
  flex: 1;
  margin-top: 20px;
  color: var(--ink-2);
  line-height: 1.9;
}

.answer-body h3 {
  margin-bottom: 12px;
  color: var(--ink);
  font-size: 16px;
  font-weight: 950;
}

.answer-markdown {
  color: var(--ink-2);
  font-size: 15px;
  line-height: 1.9;
  word-break: break-word;
}

.answer-markdown :deep(h1),
.answer-markdown :deep(h2),
.answer-markdown :deep(h3),
.answer-markdown :deep(h4),
.answer-markdown :deep(h5),
.answer-markdown :deep(h6) {
  margin: 1.2em 0 0.6em;
  color: var(--ink);
  font-weight: 950;
  line-height: 1.4;
}

.answer-markdown :deep(h1) {
  font-size: 24px;
}

.answer-markdown :deep(h2) {
  font-size: 21px;
}

.answer-markdown :deep(h3) {
  font-size: 18px;
}

.answer-markdown :deep(p) {
  margin: 0.85em 0;
}

.answer-markdown :deep(ul),
.answer-markdown :deep(ol) {
  margin: 0.9em 0;
  padding-left: 1.5em;
}

.answer-markdown :deep(li) {
  margin: 0.45em 0;
}

.answer-markdown :deep(strong) {
  color: var(--ink);
  font-weight: 950;
}

.answer-markdown :deep(blockquote) {
  margin: 1em 0;
  padding: 12px 16px;
  border-left: 4px solid var(--orange);
  border-radius: 0 8px 8px 0;
  background: rgba(255, 107, 53, 0.08);
  color: var(--ink-2);
}

.answer-markdown :deep(a) {
  color: var(--orange-dark);
  text-decoration: none;
}

.answer-markdown :deep(a:hover) {
  text-decoration: underline;
}

.answer-markdown :deep(code) {
  padding: 0.15em 0.45em;
  border-radius: 6px;
  background: rgba(21, 23, 18, 0.08);
  color: #b94017;
  font-size: 0.92em;
  font-family: Consolas, "Courier New", monospace;
}

.answer-markdown :deep(pre) {
  margin: 1.2em 0;
  padding: 18px 20px;
  overflow: auto;
  border-radius: 8px;
  background: var(--ink);
  color: #f8f4ea;
  font-size: 13px;
  line-height: 1.75;
}

.answer-markdown :deep(pre code) {
  padding: 0;
  background: transparent;
  color: inherit;
  font-size: inherit;
}

.answer-markdown :deep(table) {
  width: 100%;
  margin: 1.1em 0;
  border-collapse: collapse;
  border-spacing: 0;
  overflow: hidden;
  border-radius: 8px;
  box-shadow: 0 0 0 1px var(--line) inset;
}

.answer-markdown :deep(th),
.answer-markdown :deep(td) {
  padding: 12px 14px;
  border: 1px solid rgba(21, 23, 18, 0.1);
  text-align: left;
  vertical-align: top;
}

.answer-markdown :deep(th) {
  background: rgba(21, 23, 18, 0.05);
  color: var(--ink);
  font-weight: 900;
}

.answer-markdown :deep(hr) {
  margin: 1.4em 0;
  border: none;
  border-top: 1px solid var(--line);
}

.answer-markdown :deep(img) {
  display: block;
  max-width: 100%;
  height: auto;
  margin: 1em 0;
  border-radius: 8px;
}

.answer-mask {
  flex: 1;
  min-height: 150px;
  margin-top: 20px;
  padding: 24px;
  display: grid;
  place-items: center;
  border: 1px dashed rgba(21, 23, 18, 0.14);
  border-radius: 8px;
  color: var(--muted);
  background: rgba(255, 255, 255, 0.4);
  font-weight: 850;
}

.question-footer {
  padding: 0 24px;
  display: grid;
  grid-template-columns: 124px 1fr 124px;
  align-items: center;
  border-top: 1px solid var(--line);
  background: rgba(255, 250, 240, 0.74);
}

.question-footer button {
  min-height: 36px;
  border: 1px solid rgba(21, 23, 18, 0.12);
  border-radius: 8px;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.45);
  font-weight: 950;
  cursor: pointer;
}

.question-footer button:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.question-footer span {
  justify-self: center;
  color: var(--muted);
  font-size: 13px;
  font-weight: 850;
}

.question-footer .next-btn {
  color: #ffffff;
  border-color: var(--ink);
  background: var(--ink);
  box-shadow: 4px 4px 0 var(--orange);
}

@media (max-width: 1080px) {
  .practice-header,
  .practice-session-header {
    grid-template-columns: 1fr auto;
  }

  .practice-nav {
    grid-column: 1 / -1;
    justify-content: flex-start;
    min-width: 0;
    flex-wrap: wrap;
  }

  .role-hero,
  .role-toolbar {
    grid-template-columns: 1fr;
  }

  .practice-summary {
    max-width: 680px;
  }

  .category-tabs {
    justify-content: flex-start;
  }

  .question-workspace {
    grid-template-columns: 1fr;
    grid-template-rows: minmax(210px, 34vh) minmax(0, 1fr);
  }

  .question-sidebar {
    border-right: none;
    border-bottom: 1px solid var(--line);
  }

  .session-progress {
    width: 220px;
  }
}

@media (max-width: 760px) {
  .practice-brand-copy small,
  .practice-nav a span,
  .session-brand small {
    display: none;
  }

  .practice-header,
  .practice-session-header {
    padding-inline: 14px;
  }

  .role-page {
    width: min(100% - 28px, 1180px);
    padding-top: 38px;
  }

  .role-hero h1 {
    font-size: 42px;
  }

  .practice-summary,
  .role-grid {
    grid-template-columns: 1fr;
  }

  .practice-summary article,
  .practice-summary article:first-child {
    padding: 14px 0;
    border-right: none;
    border-bottom: 1px solid var(--line);
  }

  .practice-summary article:last-child {
    border-bottom: none;
  }

  .role-meta {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }

  .role-meta button {
    margin-left: 0;
  }

  .question-topbar {
    gap: 12px;
    align-items: flex-start;
    justify-content: center;
    flex-direction: column;
    height: auto;
    padding: 12px 20px;
  }

  .question-main {
    grid-template-rows: auto minmax(0, 1fr) 66px;
  }

  .question-content {
    padding: 34px 18px;
  }

  .answer-head {
    align-items: flex-start;
    flex-direction: column;
  }

  .answer-markdown {
    font-size: 14px;
  }

  .answer-markdown :deep(table) {
    display: block;
    overflow-x: auto;
    white-space: nowrap;
  }

  .question-footer {
    grid-template-columns: 1fr auto 1fr;
    gap: 10px;
    padding-inline: 14px;
  }
}

@media (max-width: 520px) {
  .practice-actions {
    gap: 6px;
  }

  .login-link,
  .register-link {
    padding: 0 10px;
  }

  .user-chip strong,
  .session-progress {
    display: none;
  }

  .role-toolbar {
    padding: 14px;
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


