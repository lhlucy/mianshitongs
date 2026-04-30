<template>
  <div class="studio-page">
    <header class="studio-nav">
      <router-link to="/user" class="brand-mark" aria-label="返回用户首页">
        <span>AI</span>
        <strong>面视通</strong>
      </router-link>
      <nav aria-label="用户端页面导航">
        <router-link to="/user">首页</router-link>
        <router-link to="/user/practice">岗位刷题</router-link>
        <router-link to="/user/interview/ai/create">模拟面试</router-link>
        <router-link to="/user/history">历史记录</router-link>
      </nav>
      <button class="ghost-action" type="button" @click="fetchHotQuestions">
        <i class="fa-solid fa-rotate-right"></i>
        刷新榜单
      </button>
    </header>

    <main class="studio-main">
      <section class="page-brief">
        <button class="back-link" type="button" @click="goBack">
          <i class="fa-solid fa-arrow-left"></i>
          返回首页
        </button>
        <div>
          <p class="eyebrow">HOT QUESTION BOARD</p>
          <h1>高频面试题雷达</h1>
          <span>把浏览热度转化为今天的训练优先级，先攻克被反复追问的核心题。</span>
        </div>
      </section>

      <section class="summary-strip" aria-label="热门题目概览">
        <article>
          <span>收录题目</span>
          <strong>{{ hotQuestions.length }}</strong>
        </article>
        <article>
          <span>总浏览量</span>
          <strong>{{ totalViews }}</strong>
        </article>
        <article>
          <span>榜首热度</span>
          <strong>{{ topViews }}</strong>
        </article>
        <article>
          <span>训练建议</span>
          <strong>Top 10</strong>
        </article>
      </section>

      <section v-if="loading" class="state-panel">
        <el-skeleton :rows="8" animated />
      </section>

      <section v-else-if="error && hotQuestions.length === 0" class="state-panel empty-panel">
        <i class="fa-solid fa-triangle-exclamation"></i>
        <h2>{{ error }}</h2>
        <button class="primary-action" type="button" @click="fetchHotQuestions">重新加载</button>
      </section>

      <section v-else class="board-layout">
        <aside class="podium-panel" aria-label="榜单前三">
          <p class="panel-kicker">优先处理</p>
          <h2>今天先看这三题</h2>
          <article v-for="(item, index) in topQuestions" :key="item.id" class="podium-card" @click="navigateToQuestion(item.id)">
            <b>{{ String(index + 1).padStart(2, '0') }}</b>
            <div>
              <strong>{{ item.title }}</strong>
              <span>{{ item.viewCount || 0 }} 次浏览</span>
            </div>
          </article>
          <p v-if="error" class="soft-warning">{{ error }}</p>
        </aside>

        <section class="question-board" aria-label="热门题目列表">
          <article
            v-for="(item, index) in hotQuestions"
            :key="item.id"
            class="question-row"
            @click="navigateToQuestion(item.id)"
          >
            <div class="rank-cell" :class="{ prime: index < 3 }">{{ String(index + 1).padStart(2, '0') }}</div>
            <div class="question-copy">
              <h3>{{ item.title }}</h3>
              <span>建议先写出结构化回答，再查看推荐答案补全细节。</span>
            </div>
            <div class="view-cell">
              <strong>{{ item.viewCount || 0 }}</strong>
              <span>浏览</span>
            </div>
            <button type="button" aria-label="查看题目">
              <i class="fa-solid fa-arrow-right"></i>
            </button>
          </article>
        </section>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const loading = ref(false)
const error = ref('')

interface HotQuestion {
  id: number
  title: string
  viewCount: number
}

const fallbackQuestions: HotQuestion[] = [
  { id: 1, title: 'Spring Boot的自动配置原理是什么？', viewCount: 2722 },
  { id: 2, title: 'JVM的内存结构是怎样的？', viewCount: 2221 },
  { id: 3, title: 'Java中的多线程实现方式有哪些？', viewCount: 2100 },
  { id: 4, title: '什么是算法的时间复杂度和空间复杂度？', viewCount: 1980 },
  { id: 5, title: '计算机网络OSI七层模型和TCP/IP四层模型的区别是什么？', viewCount: 1850 },
  { id: 6, title: 'Java中抽象类和接口的区别是什么？', viewCount: 1720 },
  { id: 7, title: '什么是数据结构中的栈和队列？它们的区别是什么？', viewCount: 1650 },
  { id: 8, title: 'Java方法重载和方法重写之间的区别是什么？', viewCount: 1580 },
  { id: 9, title: '操作系统中的死锁是什么？如何避免？', viewCount: 1520 },
  { id: 10, title: '什么是RESTful API？如何设计一个好的RESTful API？', viewCount: 1480 }
]

const hotQuestions = ref<HotQuestion[]>([])
const topQuestions = computed(() => hotQuestions.value.slice(0, 3))
const totalViews = computed(() => hotQuestions.value.reduce((sum, item) => sum + (item.viewCount || 0), 0))
const topViews = computed(() => hotQuestions.value[0]?.viewCount || 0)

const goBack = () => {
  router.push('/user')
}

const navigateToQuestion = (id: number) => {
  router.push(`/question/${id}`)
}

const fetchHotQuestions = async () => {
  loading.value = true
  error.value = ''

  try {
    const token = localStorage.getItem('token')
    const response = await axios.get('/api/questions/hot', {
      params: { page: 0, size: 100 },
      headers: { Authorization: token ? `Bearer ${token}` : '' }
    })

    if (response.data.success) {
      hotQuestions.value = response.data.data.records || []
    } else {
      throw new Error(response.data.message || '获取热门题目失败')
    }
  } catch (err: any) {
    hotQuestions.value = fallbackQuestions
    error.value = err?.message ? `后端暂不可用，已展示默认热题：${err.message}` : '后端暂不可用，已展示默认热题'
  } finally {
    loading.value = false
  }
}

onMounted(fetchHotQuestions)
</script>

<style scoped>
.studio-page {
  --page-bg: #f6eddb;
  --ink: #151712;
  --ink-2: #30342b;
  --muted: #6e7569;
  --panel: rgba(255, 252, 244, 0.86);
  --line: rgba(21, 23, 18, 0.12);
  --orange: #ff6b35;
  --teal: #0e9f8f;
  min-height: 100vh;
  background: var(--page-bg);
  color: var(--ink);
  font-family: "Avenir Next", "PingFang SC", "Microsoft YaHei", "Helvetica Neue", sans-serif;
}

.studio-nav {
  position: sticky;
  top: 0;
  z-index: 20;
  min-height: 72px;
  padding: 14px clamp(18px, 4vw, 48px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  border-bottom: 1px solid var(--line);
  background: rgba(255, 252, 244, 0.82);
  backdrop-filter: blur(18px);
}

.brand-mark,
.studio-nav nav,
.ghost-action,
.back-link,
.primary-action,
.question-row button {
  min-height: 44px;
}

.brand-mark {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  color: var(--ink);
  text-decoration: none;
  font-weight: 900;
}

.brand-mark span {
  width: 34px;
  height: 34px;
  display: grid;
  place-items: center;
  border-radius: 6px;
  color: #fffaf0;
  background: var(--ink);
  box-shadow: 5px 5px 0 var(--orange);
}

.studio-nav nav {
  display: flex;
  align-items: center;
  gap: 6px;
  overflow-x: auto;
}

.studio-nav nav a {
  padding: 10px 12px;
  border-radius: 8px;
  color: var(--ink-2);
  text-decoration: none;
  font-weight: 800;
  white-space: nowrap;
}

.studio-nav nav a.router-link-active {
  color: var(--orange);
  background: rgba(255, 107, 53, 0.1);
}

.ghost-action,
.back-link,
.question-row button,
.primary-action {
  border-radius: 8px;
  font-weight: 900;
  cursor: pointer;
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.ghost-action,
.back-link {
  padding: 0 14px;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  border: 1px solid var(--line);
  color: var(--ink);
  background: rgba(255, 255, 255, 0.42);
}

.studio-main {
  width: min(1180px, calc(100% - 36px));
  margin: 0 auto;
  padding: 42px 0 72px;
}

.page-brief {
  display: grid;
  grid-template-columns: 160px minmax(0, 1fr);
  gap: 32px;
  align-items: start;
}

.eyebrow,
.panel-kicker {
  color: var(--orange);
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0.08em;
}

.page-brief h1 {
  margin: 8px 0 12px;
  font-size: clamp(34px, 6vw, 74px);
  line-height: 0.96;
  font-weight: 900;
}

.page-brief span {
  max-width: 680px;
  display: block;
  color: var(--muted);
  font-size: 17px;
  line-height: 1.8;
}

.summary-strip {
  margin-top: 34px;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  border: 1px solid var(--line);
  background: var(--panel);
}

.summary-strip article {
  padding: 20px;
  border-left: 1px solid var(--line);
}

.summary-strip article:first-child {
  border-left: none;
}

.summary-strip span,
.view-cell span,
.question-copy span,
.podium-card span {
  color: var(--muted);
  font-size: 13px;
}

.summary-strip strong,
.view-cell strong {
  display: block;
  margin-top: 8px;
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  font-size: 30px;
  font-weight: 900;
}

.state-panel,
.empty-panel {
  margin-top: 28px;
  padding: 28px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
}

.empty-panel {
  min-height: 260px;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 14px;
  text-align: center;
}

.empty-panel i {
  color: var(--orange);
  font-size: 30px;
}

.board-layout {
  margin-top: 28px;
  display: grid;
  grid-template-columns: 320px minmax(0, 1fr);
  gap: 22px;
  align-items: start;
}

.podium-panel {
  position: sticky;
  top: 96px;
  padding: 22px;
  border: 1px solid var(--ink);
  border-radius: 8px;
  background: var(--panel);
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.16);
}

.podium-panel h2 {
  margin: 8px 0 18px;
  font-size: 25px;
}

.podium-card {
  padding: 14px 0;
  display: grid;
  grid-template-columns: 42px minmax(0, 1fr);
  gap: 12px;
  border-top: 1px solid var(--line);
  cursor: pointer;
}

.podium-card b,
.rank-cell {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
}

.podium-card b {
  color: var(--orange);
  font-size: 26px;
}

.podium-card strong {
  display: block;
  margin-bottom: 6px;
  line-height: 1.5;
}

.soft-warning {
  margin-top: 14px;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.7;
}

.question-board {
  display: grid;
  gap: 12px;
}

.question-row {
  padding: 18px;
  display: grid;
  grid-template-columns: 58px minmax(0, 1fr) 92px 46px;
  gap: 16px;
  align-items: center;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
  cursor: pointer;
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.question-row:hover {
  transform: translateY(-3px);
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.13);
}

.rank-cell {
  color: var(--muted);
  font-size: 24px;
  font-weight: 900;
}

.rank-cell.prime {
  color: var(--orange);
}

.question-copy h3 {
  margin: 0 0 7px;
  font-size: 17px;
  line-height: 1.45;
}

.view-cell {
  text-align: right;
}

.question-row button {
  width: 46px;
  border: 1px solid var(--ink);
  color: #fffaf0;
  background: var(--ink);
}

.primary-action {
  padding: 0 20px;
  border: 1px solid var(--ink);
  color: #fffaf0;
  background: var(--ink);
  box-shadow: 6px 6px 0 var(--orange);
}

.ghost-action:hover,
.back-link:hover,
.question-row button:hover,
.primary-action:hover {
  transform: translateY(-2px);
}

@media (max-width: 980px) {
  .studio-nav {
    flex-wrap: wrap;
  }

  .page-brief,
  .board-layout {
    grid-template-columns: 1fr;
  }

  .podium-panel {
    position: static;
  }
}

@media (max-width: 680px) {
  .summary-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .summary-strip article:nth-child(odd) {
    border-left: none;
  }

  .question-row {
    grid-template-columns: 44px minmax(0, 1fr) 44px;
  }

  .view-cell {
    grid-column: 2 / 3;
    text-align: left;
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    transition: none !important;
    animation: none !important;
  }
}
</style>


