<template>
  <div class="favorites-page">
    <header class="studio-header">
      <router-link to="/user" class="studio-brand" aria-label="面视通首页">
        <span class="studio-brand-mark" aria-hidden="true">
          <i></i>
          <b></b>
        </span>
        <span class="studio-brand-copy">
          <strong>面视通</strong>
          <small>AI Interview Studio</small>
        </span>
      </router-link>

      <nav class="studio-nav" aria-label="收藏导航">
        <router-link v-for="item in navItems" :key="item.path" :to="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="studio-actions">
        <router-link class="ghost-link" to="/user/history">查看复盘</router-link>
        <router-link class="ink-link" to="/user/practice">
          <el-icon><Collection /></el-icon>
          岗位刷题
        </router-link>
      </div>
    </header>

    <main class="favorites-main">
      <section class="favorites-hero" aria-labelledby="favorites-title">
        <div class="hero-copy">
          <span class="section-kicker">Saved Questions</span>
          <h1 id="favorites-title">把值得反复训练的题，放到手边</h1>
          <p>收藏页不是题目仓库，而是回到高价值问题的短路径。按岗位筛选、搜索题干，再回到练习节奏。</p>
        </div>

        <aside class="favorite-summary" aria-label="收藏统计">
          <article>
            <strong>{{ favoriteItems.length }}</strong>
            <span>收藏题目</span>
          </article>
          <article>
            <strong>{{ tabs.length - 1 }}</strong>
            <span>覆盖分类</span>
          </article>
          <article>
            <strong>{{ filteredFavorites.length }}</strong>
            <span>当前结果</span>
          </article>
        </aside>
      </section>

      <section class="favorite-workbench" aria-label="收藏题目工作区">
        <div class="favorite-toolbar">
          <el-input v-model="keyword" class="search-input" placeholder="搜索收藏题目">
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>

          <div class="filter-tabs" aria-label="收藏分类">
            <button v-for="tab in tabs" :key="tab" type="button" :class="{ active: activeTab === tab }" @click="activeTab = tab">
              {{ tab }}
            </button>
          </div>
        </div>

        <div v-if="loading" class="loading-wrap">
          <el-skeleton :rows="7" animated />
        </div>

        <section v-else class="favorite-list" aria-label="收藏题目列表">
          <article v-for="item in filteredFavorites" :key="item.id" class="favorite-card">
            <div class="favorite-mark" :class="item.roleClass">
              <el-icon><StarFilled /></el-icon>
            </div>

            <div class="question-main">
              <div class="tag-row">
                <span :class="item.roleClass">{{ item.roleLabel }}</span>
                <span>{{ item.difficulty }}</span>
              </div>
              <h2>{{ item.title }}</h2>
              <p>收藏于 {{ item.date || '暂无日期' }}</p>
            </div>

            <div class="actions">
              <button type="button" class="practice-btn" @click="openQuestion(item.id)">
                去练习
                <el-icon><ArrowRight /></el-icon>
              </button>
              <button type="button" class="remove-btn" title="取消收藏" @click="removeFavorite(item.id)">
                <el-icon><Delete /></el-icon>
              </button>
            </div>
          </article>

          <el-empty v-if="!filteredFavorites.length" description="暂无符合条件的收藏题目">
            <el-button type="primary" @click="router.push('/user/practice')">去岗位刷题</el-button>
          </el-empty>
        </section>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowRight, Clock, Collection, Delete, House, Monitor, Search, Star, StarFilled, User } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import service from '@/utils/axios'

const router = useRouter()
const keyword = ref('')
const activeTab = ref('全部')
const favoriteItems = ref<any[]>([])
const loading = ref(false)
const tabs = computed(() => ['全部', ...Array.from(new Set(favoriteItems.value.map((item) => item.roleLabel).filter(Boolean)))])
const navItems = [
  { label: '首页', path: '/user', icon: House },
  { label: '岗位刷题', path: '/user/practice', icon: Collection },
  { label: '模拟面试', path: '/user/interview/ai/create', icon: Monitor },
  { label: '历史记录', path: '/user/history', icon: Clock },
  { label: '我的收藏', path: '/user/favorites', icon: Star },
  { label: '个人中心', path: '/user/profile', icon: User }
]

const filteredFavorites = computed(() => {
  const text = keyword.value.trim().toLowerCase()
  const category = activeTab.value === '全部' ? '' : activeTab.value
  return favoriteItems.value.filter((item: any, index: number, list: any[]) => {
    const unique = list.findIndex((target: any) => target.id === item.id) === index
    const matchText = !text || `${item.title}${item.roleLabel}${item.difficulty}`.toLowerCase().includes(text)
    const matchCategory = !category || item.roleLabel === category
    return unique && matchText && matchCategory
  })
})

const roleClass = (code?: string) => {
  if (code === 'frontend') return 'front'
  if (code === 'algorithm') return 'algo'
  if (code === 'python') return 'python'
  return 'java'
}

const loadFavorites = async () => {
  loading.value = true
  try {
    const response = await service.get('/api/questions/favorites', {
      params: { page: 0, size: 80 }
    })
    const data = (response as any)?.data ?? response
    favoriteItems.value = (data?.records || []).map((item: any) => ({
      id: item.id,
      title: item.title,
      date: (item.favoriteTime || item.createdAt || '').toString().slice(0, 10),
      difficulty: item.difficultyLabel || item.difficulty || '中等',
      roleCode: item.primaryJobRoleCode || 'java_backend',
      roleLabel: item.categoryName || '综合题目',
      roleClass: roleClass(item.primaryJobRoleCode)
    }))
  } catch (error) {
    console.error('加载收藏题目失败:', error)
    favoriteItems.value = []
  } finally {
    loading.value = false
  }
}

const openQuestion = (id: number) => {
  router.push(`/question/${id}`)
}

const removeFavorite = async (id: number) => {
  try {
    await service.delete(`/api/favorites/${id}`, { data: {} })
    favoriteItems.value = favoriteItems.value.filter((item) => item.id !== id)
    ElMessage.success('已取消收藏')
  } catch (error: any) {
    console.error('取消收藏失败:', error)
    ElMessage.error(error?.message || '取消收藏失败，请稍后重试')
  }
}

onMounted(loadFavorites)
</script>

<style scoped>
.favorites-page {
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

.studio-header {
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

.studio-brand,
.studio-nav a,
.studio-actions a {
  text-decoration: none;
}

.studio-brand {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.studio-brand-mark {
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

.studio-brand-mark i,
.studio-brand-mark b {
  position: absolute;
  display: block;
  transform: none;
}

.studio-brand-mark i {
  left: 8px;
  top: 9px;
  width: 22px;
  height: 15px;
  border: 3px solid var(--ink);
  border-radius: 8px;
  background: transparent;
}

.studio-brand-mark i::after {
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

.studio-brand-mark b {
  right: 7px;
  bottom: 8px;
  width: 10px;
  height: 10px;
  border: 2px solid var(--paper-2);
  border-radius: 999px;
  background: var(--teal);
  box-shadow: 0 0 0 2px var(--ink);
}

.studio-brand-copy {
  display: grid;
  gap: 2px;
}

.studio-brand-copy strong {
  color: var(--ink);
  font-size: 17px;
  font-weight: 900;
  letter-spacing: 0;
}

.studio-brand-copy small {
  color: var(--muted);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.studio-nav {
  min-width: max-content;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
}

.studio-nav a {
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

.studio-nav a:hover,
.studio-nav a.router-link-active {
  color: var(--orange-dark);
  border-color: rgba(255, 107, 53, 0.26);
  background: rgba(255, 107, 53, 0.1);
}

.studio-actions {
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

.favorites-main {
  width: min(1180px, calc(100% - 36px));
  margin: 0 auto;
  padding: clamp(38px, 6vw, 72px) 0 76px;
}

.favorites-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(330px, 0.54fr);
  gap: clamp(30px, 5vw, 70px);
  align-items: end;
}

.hero-copy {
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

.hero-copy h1 {
  max-width: 800px;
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

.favorite-summary {
  display: grid;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 250, 240, 0.58);
  box-shadow: 12px 12px 0 rgba(21, 23, 18, 0.05);
  overflow: hidden;
}

.favorite-summary article {
  min-width: 0;
  padding: 18px 20px;
  display: grid;
  grid-template-columns: 92px minmax(0, 1fr);
  align-items: end;
  gap: 16px;
  border-bottom: 1px solid var(--line);
}

.favorite-summary article:last-child {
  border-bottom: none;
}

.favorite-summary strong {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  color: var(--ink);
  font-size: 36px;
  line-height: 1;
  font-weight: 900;
}

.favorite-summary span {
  color: var(--muted);
  font-size: 12px;
  font-weight: 850;
}

.favorite-workbench {
  margin-top: 38px;
  display: grid;
  gap: 18px;
}

.favorite-toolbar {
  padding: 16px;
  display: grid;
  grid-template-columns: minmax(260px, 360px) minmax(0, 1fr);
  gap: 16px;
  align-items: center;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 250, 240, 0.58);
  box-shadow: 12px 12px 0 rgba(21, 23, 18, 0.05);
}

:deep(.search-input .el-input__wrapper) {
  min-height: 44px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.62);
  box-shadow: 0 0 0 1px rgba(21, 23, 18, 0.12) inset;
}

.filter-tabs {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  flex-wrap: wrap;
}

.filter-tabs button {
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

.filter-tabs button:hover {
  transform: translateY(-2px);
}

.filter-tabs button.active {
  color: #ffffff;
  border-color: var(--ink);
  background: var(--ink);
  box-shadow: 4px 4px 0 var(--orange);
}

.loading-wrap,
.favorite-list {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
}

.loading-wrap {
  padding: 24px;
}

.favorite-list {
  padding: 18px;
  display: grid;
  gap: 14px;
}

.favorite-card {
  min-width: 0;
  padding: 18px;
  display: grid;
  grid-template-columns: 48px minmax(0, 1fr) auto;
  gap: 16px;
  align-items: center;
  border: 1px solid rgba(21, 23, 18, 0.12);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.52);
  transition: transform 0.24s ease, box-shadow 0.24s ease, border-color 0.24s ease;
}

.favorite-card:hover {
  transform: translateY(-4px);
  border-color: rgba(21, 23, 18, 0.28);
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.13);
}

.favorite-mark {
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  color: #b9770e;
  background: rgba(255, 181, 71, 0.16);
  font-size: 21px;
}

.favorite-mark.front {
  color: #096f66;
  background: rgba(14, 159, 143, 0.12);
}

.favorite-mark.algo {
  color: var(--orange-dark);
  background: rgba(255, 107, 53, 0.12);
}

.favorite-mark.python {
  color: #127247;
  background: rgba(18, 114, 71, 0.1);
}

.tag-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.tag-row span {
  min-height: 26px;
  padding: 0 10px;
  display: inline-flex;
  align-items: center;
  border-radius: 6px;
  color: var(--orange-dark);
  background: rgba(255, 107, 53, 0.1);
  font-size: 12px;
  font-weight: 900;
}

.tag-row span.front {
  color: #096f66;
  background: rgba(14, 159, 143, 0.12);
}

.tag-row span.algo,
.tag-row span.python {
  color: var(--ink);
  background: rgba(216, 239, 228, 0.74);
}

.question-main h2 {
  margin-top: 10px;
  color: var(--ink);
  font-size: 18px;
  line-height: 1.45;
  font-weight: 950;
}

.question-main p {
  margin-top: 8px;
  color: var(--muted);
  font-size: 13px;
  font-weight: 750;
}

.actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
}

.actions button {
  min-height: 38px;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 950;
  cursor: pointer;
}

.practice-btn {
  padding: 0 14px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid var(--ink);
  color: #ffffff;
  background: var(--ink);
  box-shadow: 4px 4px 0 var(--orange);
}

.remove-btn {
  width: 38px;
  border: 1px solid rgba(183, 52, 52, 0.2);
  color: #b73434;
  background: rgba(183, 52, 52, 0.08);
}

@media (max-width: 1180px) {
  .studio-header {
    grid-template-columns: 1fr auto;
  }

  .studio-nav {
    grid-column: 1 / -1;
    justify-content: flex-start;
    min-width: 0;
    flex-wrap: wrap;
  }

  .favorites-hero,
  .favorite-toolbar {
    grid-template-columns: 1fr;
  }

  .filter-tabs {
    justify-content: flex-start;
  }
}

@media (max-width: 760px) {
  .studio-header {
    padding-inline: 14px;
  }

  .studio-nav a span,
  .studio-brand-copy small,
  .ghost-link {
    display: none;
  }

  .favorites-main {
    width: min(100% - 28px, 1180px);
    padding-top: 38px;
  }

  .hero-copy h1 {
    font-size: 42px;
  }

  .favorite-card,
  .favorite-summary article {
    grid-template-columns: 1fr;
    align-items: start;
  }

  .favorite-list {
    padding: 14px;
  }

  .actions {
    justify-content: flex-start;
    flex-wrap: wrap;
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


