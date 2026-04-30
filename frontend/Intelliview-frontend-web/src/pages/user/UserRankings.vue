<template>
  <div class="rank-page">
    <header class="studio-nav">
      <router-link to="/user" class="brand-mark">
        <span>AI</span>
        <strong>面视通</strong>
      </router-link>
      <nav aria-label="用户端页面导航">
        <router-link to="/user">首页</router-link>
        <router-link to="/user/practice">岗位刷题</router-link>
        <router-link to="/user/interview/ai/create">模拟面试</router-link>
        <router-link to="/user/profile">个人中心</router-link>
      </nav>
      <button class="ghost-action" type="button" @click="fetchUserRankings">
        <i class="fa-solid fa-arrows-rotate"></i>
        更新排名
      </button>
    </header>

    <main class="rank-main">
      <section class="rank-hero">
        <button type="button" class="back-link" @click="goBack">
          <i class="fa-solid fa-arrow-left"></i>
          返回首页
        </button>
        <div class="hero-copy">
          <p class="eyebrow">TRAINING ACTIVITY BOARD</p>
          <h1>用户备战活跃榜</h1>
          <span>排名不只是积分展示，而是帮助用户看见投入强度、完成度和训练节奏的参照系。</span>
        </div>
      </section>

      <section class="leader-strip">
        <article v-for="(user, index) in topUsers" :key="user.id" :class="`leader-${index + 1}`">
          <b>{{ index + 1 }}</b>
          <img :src="user.avatar" :alt="user.name" />
          <div>
            <strong>{{ user.name }}</strong>
            <span>{{ user.score }} 积分</span>
          </div>
        </article>
      </section>

      <section v-if="loading" class="state-panel">
        <el-skeleton :rows="9" animated />
      </section>

      <section v-else-if="error && userRankings.length === 0" class="state-panel empty-panel">
        <i class="fa-solid fa-circle-exclamation"></i>
        <h2>{{ error }}</h2>
        <button class="primary-action" type="button" @click="fetchUserRankings">重新加载</button>
      </section>

      <section v-else class="ranking-shell">
        <aside class="rank-insight">
          <p class="eyebrow">BOARD SIGNAL</p>
          <h2>训练投入正在形成差距</h2>
          <div class="insight-grid">
            <article>
              <span>上榜用户</span>
              <strong>{{ userRankings.length }}</strong>
            </article>
            <article>
              <span>平均积分</span>
              <strong>{{ averageScore }}</strong>
            </article>
            <article>
              <span>总练习数</span>
              <strong>{{ totalQuestions }}</strong>
            </article>
          </div>
          <p v-if="error" class="soft-warning">{{ error }}</p>
        </aside>

        <div class="rank-list">
          <article v-for="(user, index) in userRankings" :key="user.id" class="rank-row">
            <div class="rank-number" :class="{ prime: index < 3 }">{{ String(index + 1).padStart(2, '0') }}</div>
            <img :src="user.avatar" :alt="user.name" class="avatar" />
            <div class="user-copy">
              <strong>{{ user.name }}</strong>
              <span>{{ user.completedCount || 0 }} / {{ user.questionCount || 0 }} 题完成</span>
            </div>
            <div class="meter" aria-label="完成进度">
              <i :style="{ width: `${completionRate(user)}%` }"></i>
            </div>
            <div class="metric">
              <strong>{{ user.score }}</strong>
              <span>积分</span>
            </div>
            <div class="metric muted">
              <strong>{{ durationHour(user.totalDuration || 0) }}</strong>
              <span>小时</span>
            </div>
          </article>
        </div>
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
const defaultAvatar = 'https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png'

interface UserRanking {
  id: number
  name: string
  avatar: string
  score: number
  questionCount?: number
  completedCount?: number
  totalDuration?: number
}

const fallbackRankings: UserRanking[] = [
  { id: 1, name: '张三', avatar: defaultAvatar, score: 1200, questionCount: 50, completedCount: 45, totalDuration: 1800 },
  { id: 2, name: '李四', avatar: defaultAvatar, score: 980, questionCount: 42, completedCount: 38, totalDuration: 1500 },
  { id: 3, name: '王五', avatar: defaultAvatar, score: 850, questionCount: 38, completedCount: 34, totalDuration: 1200 },
  { id: 4, name: '赵六', avatar: defaultAvatar, score: 780, questionCount: 35, completedCount: 30, totalDuration: 1000 },
  { id: 5, name: '钱七', avatar: defaultAvatar, score: 720, questionCount: 32, completedCount: 28, totalDuration: 900 },
  { id: 6, name: '孙八', avatar: defaultAvatar, score: 680, questionCount: 30, completedCount: 26, totalDuration: 800 },
  { id: 7, name: '周九', avatar: defaultAvatar, score: 650, questionCount: 28, completedCount: 24, totalDuration: 750 },
  { id: 8, name: '吴十', avatar: defaultAvatar, score: 620, questionCount: 26, completedCount: 22, totalDuration: 700 },
  { id: 9, name: '郑一', avatar: defaultAvatar, score: 590, questionCount: 24, completedCount: 20, totalDuration: 650 },
  { id: 10, name: '王二', avatar: defaultAvatar, score: 560, questionCount: 22, completedCount: 18, totalDuration: 600 }
]

const userRankings = ref<UserRanking[]>(fallbackRankings)
const topUsers = computed(() => userRankings.value.slice(0, 3))
const averageScore = computed(() => {
  if (!userRankings.value.length) return 0
  return Math.round(userRankings.value.reduce((sum, user) => sum + (user.score || 0), 0) / userRankings.value.length)
})
const totalQuestions = computed(() => userRankings.value.reduce((sum, user) => sum + (user.questionCount || 0), 0))

const goBack = () => {
  router.push('/user')
}

const completionRate = (user: UserRanking) => {
  if (!user.questionCount) return 0
  return Math.min(100, Math.round(((user.completedCount || 0) / user.questionCount) * 100))
}

const durationHour = (minutes: number) => {
  return Math.round((minutes / 60) * 10) / 10
}

const fetchUserRankings = async () => {
  loading.value = true
  error.value = ''

  try {
    const token = localStorage.getItem('token')
    const response = await axios.get('/api/user/rankings', {
      params: { type: 'points', page: 0, size: 100 },
      headers: { Authorization: token ? `Bearer ${token}` : '' }
    })

    if (response.data.success) {
      userRankings.value = (response.data.data || []).map((item: UserRanking) => ({
        ...item,
        avatar: item.avatar || defaultAvatar
      }))
    } else {
      throw new Error(response.data.message || '获取用户排名失败')
    }
  } catch (err: any) {
    userRankings.value = fallbackRankings
    error.value = err?.message ? `后端暂不可用，已展示默认榜单：${err.message}` : '后端暂不可用，已展示默认榜单'
  } finally {
    loading.value = false
  }
}

onMounted(fetchUserRankings)
</script>

<style scoped>
.rank-page {
  --page-bg: #f6eddb;
  --ink: #151712;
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

.brand-mark {
  min-height: 44px;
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
  min-height: 44px;
  display: flex;
  align-items: center;
  gap: 6px;
  overflow-x: auto;
}

.studio-nav nav a {
  padding: 10px 12px;
  border-radius: 8px;
  color: var(--ink);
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
.primary-action {
  min-height: 44px;
  padding: 0 14px;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  border-radius: 8px;
  border: 1px solid var(--line);
  color: var(--ink);
  background: rgba(255, 255, 255, 0.42);
  font-weight: 900;
  cursor: pointer;
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.primary-action {
  border-color: var(--ink);
  color: #fffaf0;
  background: var(--ink);
  box-shadow: 6px 6px 0 var(--orange);
}

.rank-main {
  width: min(1180px, calc(100% - 36px));
  margin: 0 auto;
  padding: 42px 0 72px;
}

.rank-hero {
  display: grid;
  grid-template-columns: 160px minmax(0, 1fr);
  gap: 32px;
  align-items: start;
}

.eyebrow {
  color: var(--orange);
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0.08em;
}

.hero-copy h1 {
  margin: 8px 0 12px;
  font-size: clamp(34px, 6vw, 72px);
  line-height: 0.98;
  font-weight: 900;
}

.hero-copy span {
  max-width: 720px;
  display: block;
  color: var(--muted);
  font-size: 17px;
  line-height: 1.8;
}

.leader-strip {
  margin-top: 34px;
  display: grid;
  grid-template-columns: 1.12fr 0.94fr 0.94fr;
  gap: 16px;
}

.leader-strip article {
  min-height: 122px;
  padding: 18px;
  display: grid;
  grid-template-columns: 48px 58px minmax(0, 1fr);
  gap: 14px;
  align-items: center;
  border: 1px solid var(--ink);
  border-radius: 8px;
  background: var(--panel);
}

.leader-strip .leader-1 {
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.16);
}

.leader-strip b,
.rank-number,
.metric strong,
.insight-grid strong {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
}

.leader-strip b {
  color: var(--orange);
  font-size: 34px;
}

.leader-strip img,
.avatar {
  border: 1px solid var(--line);
  object-fit: cover;
  background: #fffaf0;
}

.leader-strip img {
  width: 58px;
  height: 58px;
  border-radius: 8px;
}

.leader-strip strong {
  display: block;
  font-size: 18px;
}

.leader-strip span,
.user-copy span,
.metric span,
.insight-grid span {
  color: var(--muted);
  font-size: 13px;
}

.state-panel {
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

.ranking-shell {
  margin-top: 28px;
  display: grid;
  grid-template-columns: 300px minmax(0, 1fr);
  gap: 22px;
  align-items: start;
}

.rank-insight {
  position: sticky;
  top: 96px;
  padding: 22px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
}

.rank-insight h2 {
  margin: 8px 0 18px;
  font-size: 25px;
  line-height: 1.2;
}

.insight-grid {
  display: grid;
  gap: 10px;
}

.insight-grid article {
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.34);
}

.insight-grid strong {
  display: block;
  margin-top: 6px;
  font-size: 30px;
}

.soft-warning {
  margin-top: 14px;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.7;
}

.rank-list {
  display: grid;
  gap: 12px;
}

.rank-row {
  padding: 16px;
  display: grid;
  grid-template-columns: 54px 48px minmax(150px, 1fr) minmax(120px, 180px) 72px 72px;
  gap: 14px;
  align-items: center;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.rank-row:hover {
  transform: translateY(-3px);
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.13);
}

.rank-number {
  color: var(--muted);
  font-size: 24px;
  font-weight: 900;
}

.rank-number.prime {
  color: var(--orange);
}

.avatar {
  width: 48px;
  height: 48px;
  border-radius: 8px;
}

.user-copy strong {
  display: block;
  margin-bottom: 5px;
  font-size: 16px;
}

.meter {
  height: 10px;
  padding: 2px;
  border: 1px solid var(--line);
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.38);
}

.meter i {
  display: block;
  height: 100%;
  border-radius: 4px;
  background: var(--teal);
}

.metric {
  text-align: right;
}

.metric strong {
  display: block;
  font-size: 22px;
}

.metric.muted strong {
  color: var(--muted);
}

.ghost-action:hover,
.back-link:hover,
.primary-action:hover {
  transform: translateY(-2px);
}

@media (max-width: 1040px) {
  .studio-nav {
    flex-wrap: wrap;
  }

  .rank-hero,
  .ranking-shell {
    grid-template-columns: 1fr;
  }

  .rank-insight {
    position: static;
  }

  .leader-strip {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .rank-row {
    grid-template-columns: 44px 46px minmax(0, 1fr) 66px;
  }

  .meter,
  .metric.muted {
    grid-column: 3 / -1;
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


