<template>
  <div class="bank-page">
    <header class="studio-nav">
      <router-link to="/user" class="brand-mark">
        <span>AI</span>
        <strong>面视通</strong>
      </router-link>
      <nav aria-label="用户端页面导航">
        <router-link to="/user">首页</router-link>
        <router-link to="/user/practice">岗位刷题</router-link>
        <router-link to="/user/favorites">我的收藏</router-link>
        <router-link to="/user/history">历史记录</router-link>
      </nav>
      <button class="ghost-action" type="button" @click="fetchBankDetails">
        <i class="fa-solid fa-rotate-right"></i>
        刷新题库
      </button>
    </header>

    <main class="bank-main">
      <section class="bank-brief">
        <button class="back-link" type="button" @click="goBack">
          <i class="fa-solid fa-arrow-left"></i>
          返回上一页
        </button>
        <div v-if="bank" class="brief-copy">
          <p class="eyebrow">QUESTION BANK</p>
          <h1>{{ bank.title }}</h1>
          <span>{{ bank.description || '该题库相关的面试题目汇总。' }}</span>
        </div>
        <div v-else class="brief-copy">
          <p class="eyebrow">QUESTION BANK</p>
          <h1>题库加载中</h1>
          <span>正在整理题目列表与训练入口。</span>
        </div>
      </section>

      <section v-if="loading" class="state-panel">
        <el-skeleton :rows="9" animated />
      </section>

      <section v-else-if="error && !bank" class="state-panel empty-panel">
        <i class="fa-solid fa-triangle-exclamation"></i>
        <h2>{{ error }}</h2>
        <button class="primary-action" type="button" @click="fetchBankDetails">重新加载</button>
      </section>

      <template v-else>
        <section class="bank-stats" aria-label="题库概览">
          <article>
            <span>题目总数</span>
            <strong>{{ bank?.questionCount || total || questions.length }}</strong>
          </article>
          <article>
            <span>当前页</span>
            <strong>{{ currentPage + 1 }}</strong>
          </article>
          <article>
            <span>收藏命中</span>
            <strong>{{ favoritedCount }}</strong>
          </article>
          <article>
            <span>浏览量</span>
            <strong>{{ bank?.viewCount || 0 }}</strong>
          </article>
        </section>

        <section class="question-layout">
          <aside class="bank-side">
            <p class="eyebrow">TRAINING PATH</p>
            <h2>按难度建立答题框架</h2>
            <p>先从中等题建立标准表达，再用困难题补齐深度。收藏按钮用于沉淀二刷题。</p>
            <span v-if="bank?.popular" class="status-tag">热门题库</span>
            <span v-else class="status-tag neutral">专项题库</span>
          </aside>

          <section class="question-list">
            <article v-if="questions.length === 0" class="empty-list">
              <i class="fa-regular fa-folder-open"></i>
              <strong>当前题库暂无题目</strong>
              <span>可返回岗位刷题页面选择其他题库。</span>
            </article>

            <article v-for="question in questions" :key="question.id" class="question-card">
              <div class="question-main" @click="viewQuestion(question.id)">
                <span class="difficulty" :class="difficultyClass(question.difficulty)">
                  {{ getDifficultyLabel(question) }}
                </span>
                <h3>{{ question.title }}</h3>
                <p>{{ question.description || '进入详情查看题干、推荐答案和相关训练记录。' }}</p>
                <div class="question-meta">
                  <span>浏览 {{ question.viewCount || question.browseCount || 0 }}</span>
                  <span>收藏 {{ question.markCount || 0 }}</span>
                  <span>分享 {{ question.shareCount || 0 }}</span>
                </div>
              </div>
              <div class="question-actions">
                <button
                  type="button"
                  class="icon-action"
                  :class="{ active: favoriteQuestionIds.has(question.id) }"
                  @click="toggleFavorite(question.id)"
                >
                  <i :class="favoriteQuestionIds.has(question.id) ? 'fa-solid fa-star' : 'fa-regular fa-star'"></i>
                  {{ favoriteQuestionIds.has(question.id) ? '已收藏' : '收藏' }}
                </button>
                <button type="button" class="primary-action compact" @click="viewQuestion(question.id)">
                  查看题目
                </button>
              </div>
            </article>

            <div class="pagination-line">
              <el-pagination
                v-model:current-page="pagerPage"
                v-model:page-size="pageSize"
                :page-sizes="[10, 20, 50]"
                layout="total, sizes, prev, pager, next"
                :total="total"
                @size-change="handleSizeChange"
                @current-change="handleCurrentChange"
              />
            </div>
          </section>
        </section>
      </template>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage } from 'element-plus'
import service from '@/utils/axios'

const route = useRoute()
const router = useRouter()

interface QuestionBank {
  id: number
  title: string
  description: string
  questionCount: number
  icon: string
  popular: boolean
  viewCount: number
}

interface Question {
  id: number
  title: string
  description: string
  difficulty: string
  difficultyLabel: string
  categoryId: number
  markCount: number
  shareCount: number
  browseCount: number
  viewCount: number
  slug: string
}

const bank = ref<QuestionBank | null>(null)
const questions = ref<Question[]>([])
const loading = ref(false)
const error = ref('')
const currentPage = ref(0)
const pageSize = ref(10)
const total = ref(0)
const favoriteQuestionIds = ref<Set<number>>(new Set())
const pagerPage = computed({
  get: () => currentPage.value + 1,
  set: (value: number) => {
    currentPage.value = Math.max(0, value - 1)
  }
})
const favoritedCount = computed(() => questions.value.filter((item) => favoriteQuestionIds.value.has(item.id)).length)

const difficultyClass = (difficulty: string) => {
  return {
    easy: difficulty === 'EASY',
    medium: difficulty === 'MEDIUM',
    hard: difficulty === 'HARD'
  }
}

const getDifficultyLabel = (question: Question) => {
  return question.difficultyLabel || (question.difficulty === 'EASY' ? '简单' : question.difficulty === 'MEDIUM' ? '中等' : '困难')
}

const goBack = () => {
  router.back()
}

const viewQuestion = (id: number) => {
  router.push(`/question/${id}`)
}

const loadFavorites = async () => {
  try {
    const response = await service.get('/api/questions/favorites', {
      params: { page: 0, size: 200 }
    }) as any
    const records = response?.data?.records || response?.records || []
    favoriteQuestionIds.value = new Set(
      records.map((item: any) => Number(item.id)).filter((id: number) => Number.isFinite(id) && id > 0)
    )
  } catch (error) {
    console.error('加载收藏列表失败:', error)
  }
}

const toggleFavorite = async (questionId: number) => {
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
    ElMessage.error(error?.message || '收藏操作失败，请稍后重试')
  }
}

const fetchBankDetail = async (bankId: string) => {
  const token = localStorage.getItem('token')
  const response = await axios.get('/api/banks/detail', {
    params: { id: bankId },
    headers: { Authorization: token ? `Bearer ${token}` : '' }
  })

  if (response.data.success) {
    bank.value = response.data.data
  } else {
    throw new Error(response.data.message || '获取题库详情失败')
  }
}

const fetchQuestions = async () => {
  const bankId = route.params.id as string
  const token = localStorage.getItem('token')
  const response = await axios.get(`/api/banks/${bankId}/questions`, {
    params: { page: currentPage.value, size: pageSize.value },
    headers: { Authorization: token ? `Bearer ${token}` : '' }
  })

  if (response.data.success) {
    questions.value = response.data.data.records || []
    total.value = response.data.data.total || 0
  } else {
    throw new Error(response.data.message || '获取题目失败')
  }
}

const fetchBankDetails = async () => {
  loading.value = true
  error.value = ''

  try {
    const bankId = route.params.id as string
    await Promise.all([fetchBankDetail(bankId), fetchQuestions()])
  } catch (err: any) {
    error.value = err?.message || '网络错误，请检查后端服务是否正常'
    ElMessage.error(error.value)
    const bankId = route.params.id as string
    bank.value = {
      id: Number.parseInt(bankId, 10),
      title: `题库 ${bankId}`,
      description: '该题库相关的面试题目汇总',
      questionCount: 0,
      icon: 'document',
      popular: false,
      viewCount: 0
    }
    questions.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  currentPage.value = 0
  fetchQuestions()
}

const handleCurrentChange = (current: number) => {
  currentPage.value = current - 1
  fetchQuestions()
}

onMounted(() => {
  loadFavorites()
  fetchBankDetails()
})
</script>

<style scoped>
.bank-page {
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
.primary-action,
.icon-action {
  min-height: 44px;
  border-radius: 8px;
  font-weight: 900;
  cursor: pointer;
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.ghost-action,
.back-link,
.icon-action {
  padding: 0 14px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border: 1px solid var(--line);
  color: var(--ink);
  background: rgba(255, 255, 255, 0.42);
}

.primary-action {
  padding: 0 18px;
  border: 1px solid var(--ink);
  color: #fffaf0;
  background: var(--ink);
  box-shadow: 6px 6px 0 var(--orange);
}

.primary-action.compact {
  box-shadow: none;
}

.bank-main {
  width: min(1180px, calc(100% - 36px));
  margin: 0 auto;
  padding: 42px 0 72px;
}

.bank-brief {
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

.brief-copy h1 {
  margin: 8px 0 12px;
  font-size: clamp(34px, 5.8vw, 68px);
  line-height: 1;
  font-weight: 900;
}

.brief-copy span {
  max-width: 760px;
  display: block;
  color: var(--muted);
  font-size: 17px;
  line-height: 1.8;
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

.bank-stats {
  margin-top: 32px;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  border: 1px solid var(--line);
  background: var(--panel);
}

.bank-stats article {
  padding: 20px;
  border-left: 1px solid var(--line);
}

.bank-stats article:first-child {
  border-left: none;
}

.bank-stats span,
.bank-side p,
.question-main p,
.question-meta,
.empty-list span {
  color: var(--muted);
}

.bank-stats strong {
  display: block;
  margin-top: 8px;
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  font-size: 30px;
}

.question-layout {
  margin-top: 28px;
  display: grid;
  grid-template-columns: 300px minmax(0, 1fr);
  gap: 22px;
  align-items: start;
}

.bank-side {
  position: sticky;
  top: 96px;
  padding: 22px;
  border: 1px solid var(--ink);
  border-radius: 8px;
  background: var(--panel);
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.16);
}

.bank-side h2 {
  margin: 8px 0 12px;
  font-size: 26px;
}

.bank-side p {
  line-height: 1.8;
}

.status-tag {
  width: fit-content;
  margin-top: 18px;
  padding: 7px 10px;
  display: inline-flex;
  border-radius: 6px;
  color: #fffaf0;
  background: var(--orange);
  font-size: 12px;
  font-weight: 900;
}

.status-tag.neutral {
  background: var(--teal);
}

.question-list {
  display: grid;
  gap: 14px;
}

.question-card {
  padding: 18px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 160px;
  gap: 18px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.question-card:hover {
  transform: translateY(-3px);
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.13);
}

.question-main {
  cursor: pointer;
}

.difficulty {
  width: fit-content;
  padding: 6px 9px;
  display: inline-flex;
  border-radius: 6px;
  color: var(--ink);
  background: rgba(14, 159, 143, 0.14);
  font-size: 12px;
  font-weight: 900;
}

.difficulty.medium {
  background: rgba(255, 107, 53, 0.14);
}

.difficulty.hard {
  color: #fffaf0;
  background: var(--ink);
}

.question-main h3 {
  margin: 12px 0 8px;
  font-size: 19px;
  line-height: 1.45;
}

.question-main p {
  margin: 0;
  line-height: 1.7;
}

.question-meta {
  margin-top: 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 13px;
}

.question-actions {
  display: grid;
  gap: 10px;
  align-content: center;
}

.icon-action.active {
  color: var(--orange);
  border-color: rgba(255, 107, 53, 0.4);
  background: rgba(255, 107, 53, 0.1);
}

.empty-list {
  min-height: 260px;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 10px;
  border: 1px dashed var(--line);
  border-radius: 8px;
  background: var(--panel);
  text-align: center;
}

.empty-list i {
  color: var(--orange);
  font-size: 30px;
}

.pagination-line {
  padding: 16px 0 0;
  display: flex;
  justify-content: flex-end;
}

:deep(.el-pagination button),
:deep(.el-pagination .el-pager li),
:deep(.el-select__wrapper),
:deep(.el-input__wrapper) {
  border-radius: 6px;
}

.ghost-action:hover,
.back-link:hover,
.primary-action:hover,
.icon-action:hover {
  transform: translateY(-2px);
}

@media (max-width: 980px) {
  .studio-nav {
    flex-wrap: wrap;
  }

  .bank-brief,
  .question-layout {
    grid-template-columns: 1fr;
  }

  .bank-side {
    position: static;
  }
}

@media (max-width: 720px) {
  .bank-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .bank-stats article:nth-child(odd) {
    border-left: none;
  }

  .question-card {
    grid-template-columns: 1fr;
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


