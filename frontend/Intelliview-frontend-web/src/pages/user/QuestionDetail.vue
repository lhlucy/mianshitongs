<template>
  <div class="question-detail-container">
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
      <button class="ghost-action" type="button" @click="fetchQuestion">
        <i class="fa-solid fa-rotate-right"></i>
        重新加载
      </button>
    </header>

    <main class="detail-main">
      <section v-if="loading" class="state-panel">
        <el-skeleton :rows="10" animated />
      </section>

      <section v-else-if="error" class="state-panel empty-panel">
        <i class="fa-solid fa-triangle-exclamation"></i>
        <h1>{{ error }}</h1>
        <button class="primary-action" type="button" @click="fetchQuestion">重试</button>
      </section>

      <template v-else-if="question">
        <section class="question-hero">
          <button class="back-link" type="button" @click="goBack">
            <i class="fa-solid fa-arrow-left"></i>
            返回首页
          </button>
          <div class="hero-copy">
            <p class="eyebrow">QUESTION DETAIL</p>
            <h1>{{ question.title }}</h1>
            <div class="tag-line">
              <span class="difficulty-tag">
                {{ question.difficultyLabel || (question.difficulty === 'EASY' ? '简单' : question.difficulty === 'MEDIUM' ? '中等' : '困难') }}
              </span>
              <span v-if="question.category?.name">{{ question.category.name }}</span>
              <span v-for="tag in question.tags" :key="tag?.id">{{ tag?.name }}</span>
            </div>
          </div>
        </section>

        <section class="toolbar-strip">
          <button type="button" :class="{ active: question.isFavorited }" @click="toggleFavorite">
            <el-icon v-if="question.isFavorited"><StarFilled /></el-icon>
            <el-icon v-else><Star /></el-icon>
            {{ question.isFavorited ? '已收藏' : '收藏' }}
          </button>
          <button type="button" :class="{ active: question.isLiked }" @click="toggleLike">
            <i class="fa-solid fa-thumbs-up"></i>
            {{ question.likeCount || 0 }}
          </button>
          <button type="button" @click="shareQuestion">
            <el-icon><Share /></el-icon>
            分享
          </button>
          <button type="button" @click="showAnswer = !showAnswer">
            <el-icon v-if="showAnswer"><Hide /></el-icon>
            <el-icon v-else><View /></el-icon>
            {{ showAnswer ? '隐藏答案' : '展示答案' }}
          </button>
        </section>

        <section class="detail-layout">
          <article class="content-column">
            <section class="reading-panel">
              <div class="section-head">
                <p class="eyebrow">PROMPT</p>
                <h2>题目描述</h2>
              </div>
              <div v-if="question.questionText" class="markdown-preview" v-html="formattedQuestionText"></div>
              <p v-else class="empty-copy">暂无题目描述。</p>
            </section>

            <section class="answer-panel">
              <div class="section-head compact">
                <p class="eyebrow">REFERENCE ANSWER</p>
                <h2>推荐答案</h2>
              </div>
              <div v-if="!showAnswer" class="answer-hidden">
                <el-icon><Hide /></el-icon>
                <strong>答案已隐藏</strong>
                <span>先在脑中组织回答，再展开答案做对照。</span>
                <button class="primary-action" type="button" @click="showAnswer = true">显示答案</button>
              </div>
              <div v-else class="markdown-preview answer-content" v-html="formattedContent"></div>
            </section>

            <section v-if="relatedQuestions.length > 0" class="related-panel">
              <div class="section-head compact">
                <p class="eyebrow">NEXT QUESTIONS</p>
                <h2>相关题目</h2>
              </div>
              <article v-for="item in relatedQuestions" :key="item.id" class="related-item" @click="goToQuestion(item.id)">
                <span>{{ item.id }}</span>
                <strong>{{ item.title }}</strong>
                <em>{{ item.difficulty === 'EASY' ? '简单' : item.difficulty === 'MEDIUM' ? '中等' : '困难' }}</em>
              </article>
            </section>
          </article>

          <aside class="side-column">
            <section class="stat-panel">
              <p class="eyebrow">QUESTION SIGNAL</p>
              <h2>题目统计</h2>
              <div class="stat-grid">
                <article><span>浏览量</span><strong>{{ question.viewCount || 0 }}</strong></article>
                <article><span>点赞数</span><strong>{{ question.likeCount || 0 }}</strong></article>
                <article><span>回答数</span><strong>{{ question.answerCount || 0 }}</strong></article>
                <article><span>收藏数</span><strong>{{ question.markCount || 0 }}</strong></article>
              </div>
            </section>

            <section class="share-panel">
              <h2>分享题目</h2>
              <p>把这道题发给同伴，形成一次互相追问的练习。</p>
              <div class="share-actions">
                <button type="button" @click="copyLink"><el-icon><Link /></el-icon>复制链接</button>
                <button type="button" @click="shareToWechat"><el-icon><ChatDotRound /></el-icon>微信</button>
                <button type="button" @click="shareToMobile"><el-icon><Cellphone /></el-icon>手机</button>
              </div>
            </section>
          </aside>
        </section>
      </template>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import MarkdownIt from 'markdown-it'
import DOMPurify from 'dompurify'

// 创建axios实例
const service = axios.create({
  baseURL: 'http://localhost:8080', // 后端服务地址
  timeout: 10000, // 请求超时时间
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
service.interceptors.request.use(
  config => {
    // 从localStorage获取token
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    console.log('请求配置:', config)
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  response => {
    const res = response.data
    console.log('响应数据:', res)
    return res
  },
  error => {
    console.error('响应错误:', error)
    console.error('错误详情:', error.response)
    return Promise.reject(error)
  }
)
import { ElMessage, ElMessageBox } from 'element-plus'
import { Star, Share, StarFilled, View, Hide, Link, ChatDotRound, Cellphone } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

interface Question {
  id: number
  title: string
  questionText: string
  answerText: string
  difficulty: string
  difficultyLabel: string
  tags: Array<{
    id: number
    name: string
  }>
  category: {
    id: number
    name: string
  }
  viewCount: number
  likeCount: number
  answerCount: number
  markCount: number
  shareCount: number
  createdAt: string
  isLiked: boolean
  isFavorited: boolean
  description: string
  slug: string
  browseCount: number
  lastBrowseTime: string
  keyPoints: any[]
  categoryId: number
  submitCount: number
  acceptCount: number
  acceptRate: number
  isVisible: boolean
  sortOrder: number
  createdBy: number
  updatedAt: string
}

interface RelatedQuestion {
  id: number
  title: string
  difficulty: string
  tags: Array<{
    id: number
    name: string
  }>
}

const question = ref<Question | null>(null)
const relatedQuestions = ref<RelatedQuestion[]>([])
const loading = ref(false)
const error = ref('')
const showAnswer = ref(false)

const markdown = new MarkdownIt({
  html: false,
  linkify: true,
  breaks: true,
  typographer: false
})

const renderMarkdown = (content?: string, hiddenTitles: string[] = []) => {
  if (!content) return ''

  const normalizedContent = hiddenTitles.reduce((result, title) => {
    const escapedTitle = title.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    return result
      .replace(new RegExp(`^#\\s*${escapedTitle}\\s*$`, 'gim'), '')
      .replace(new RegExp(`^##\\s*${escapedTitle}\\s*$`, 'gim'), '')
      .replace(new RegExp(`^###\\s*${escapedTitle}\\s*$`, 'gim'), '')
      .replace(new RegExp(`^${escapedTitle}\\s*$`, 'gim'), '')
  }, content).trim()

  return DOMPurify.sanitize(markdown.render(normalizedContent))
}

// 刷题统计数据
const studyStats = ref({
  startTime: 0,
  endTime: 0,
  duration: 0,
  viewAnswer: false,
  questionId: 0
})

const goBack = () => {
  router.push('/user')
}

const goToQuestion = (id: number) => {
  router.push(`/question/${id}`)
}

// 初始化刷题统计数据
const initStudyStats = (questionId: number) => {
  const startTime = Date.now()
  
  studyStats.value = {
    startTime: startTime,
    endTime: 0,
    duration: 0,
    viewAnswer: false,
    questionId: questionId
  }
}

// 计算题目所需的最小停留时长（毫秒）
const calculateRequiredDuration = (question: Question): number => {
  // 基础时长（毫秒）
  let baseDuration = 30000; // 默认30秒
  
  // 根据难度调整基础时长
  switch (question.difficulty) {
    case 'EASY':
      baseDuration = 30000; // 简单题30秒
      break;
    case 'MEDIUM':
      baseDuration = 60000; // 中等题60秒
      break;
    case 'HARD':
      baseDuration = 120000; // 困难题120秒
      break;
  }
  
  // 计算内容长度（题目+答案）
  const contentLength = (question.questionText?.length || 0) + (question.answerText?.length || 0);
  
  // 每100个字符增加10秒
  const extraDuration = Math.floor(contentLength / 100) * 10000;
  
  // 最大调整不超过基础时长的2倍
  const maxExtraDuration = baseDuration * 2;
  const actualExtraDuration = Math.min(extraDuration, maxExtraDuration);
  
  return baseDuration + actualExtraDuration;
}

// 记录刷题行为
const recordPractice = async () => {
  if (!studyStats.value.questionId || !question.value) return
  
  const endTime = Date.now()
  studyStats.value.endTime = endTime
  studyStats.value.duration = endTime - studyStats.value.startTime
  
  // 计算所需的最小停留时长
  const requiredDuration = calculateRequiredDuration(question.value);
  
  // 标记题目为已完成（根据刷题规则：查看答案或刷题时长达到要求）
  const completed = studyStats.value.viewAnswer || studyStats.value.duration >= requiredDuration;
  
  try {
    const token = localStorage.getItem('token')
    const response = await service.post('/api/practice-history/record', {
      questionId: studyStats.value.questionId,
      completed: completed,
      viewAnswer: studyStats.value.viewAnswer,
      duration: studyStats.value.duration
    }, {
      headers: {
        'Authorization': token ? `Bearer ${token}` : ''
      }
    }) as any
    
    if (response.success) {
      console.log('刷题记录提交成功:', response)
    }
  } catch (err: any) {
    console.error('刷题记录提交失败:', err)
  }
}

// 格式化题目正文内容，支持Markdown语法
const formattedQuestionText = computed(() => {
  return renderMarkdown(question.value?.questionText, ['题目描述'])
})

// 格式化答案内容，支持Markdown语法
const formattedContent = computed(() => {
  return renderMarkdown(question.value?.answerText, ['回答重点'])
})



// 从API获取题目详情
const fetchQuestion = async () => {
  const questionId = route.params.id as string
  console.log('获取题目详情，题目ID:', questionId)
  
  loading.value = true
  error.value = ''
  
  try {
    console.log('发送API请求到:', `/api/questions/detail/${questionId}`)
    
    // 添加超时处理
    const timeoutPromise = new Promise((_, reject) => {
      setTimeout(() => reject(new Error('请求超时，请检查网络连接')), 15000)
    })
    
    const response = await Promise.race([
      service.get(`/api/questions/detail/${questionId}`),
      timeoutPromise
    ]) as any
    
    console.log('获取题目详情成功，响应数据:', response)
    
    // 检查 response 是否是有效的对象
    if (typeof response === 'object' && response !== null && 'success' in response) {
      if (response.success) {
        question.value = response.data
        console.log('题目详情数据:', question.value)
        fetchRelatedQuestions(questionId)
        
        // 初始化刷题统计数据
        if (question.value) {
          initStudyStats(question.value.id)
          // 增加浏览量
          incrementViewCount(question.value.id)
        }
      } else {
        error.value = response.message || '获取题目详情失败'
        console.error('获取题目详情失败:', error.value)
        ElMessage.error(error.value)
      }
    } else {
      throw new Error('无效的响应数据格式')
    }
  } catch (err: any) {
    console.error('获取题目详情失败:', err)
    console.error('错误详情:', err.response)
    error.value = err.message || '网络错误，请检查后端服务是否正常'
    ElMessage.error(error.value)
  } finally {
    loading.value = false
  }
}

// 获取相关题目
const fetchRelatedQuestions = async (questionId: string) => {
  try {
    const response = await service.get(`/api/questions/detail/${questionId}/related`) as any
    
    if (response.success) {
      relatedQuestions.value = response.data
    }
  } catch (err: any) {
    console.error('获取相关题目失败:', err)
  }
}

// 点赞题目
const toggleLike = async () => {
  if (!question.value) return
  
  try {
    const token = localStorage.getItem('token')
    if (!token) {
      ElMessage.warning('请先登录')
      return
    }
    
    const endpoint = question.value.isLiked 
      ? `/api/questions/detail/${question.value.id}/unlike` 
      : `/api/questions/detail/${question.value.id}/like`
    
    const response = await service.post(endpoint, {}) as any
    
    if (response.success) {
      question.value.isLiked = !question.value.isLiked
      question.value.likeCount += question.value.isLiked ? 1 : -1
      ElMessage.success(response.message)
    }
  } catch (err: any) {
    console.error('点赞操作失败:', err)
    ElMessage.error('操作失败，请稍后重试')
  }
}

// 收藏题目
const toggleFavorite = async () => {
  console.log('开始收藏操作')
  if (!question.value) {
    console.log('题目信息为空')
    return
  }
  
  try {
    console.log('获取token')
    const token = localStorage.getItem('token')
    console.log('token:', token)
    if (!token) {
      console.log('未登录')
      ElMessage.warning('请先登录')
      return
    }
    
    // 调用后端API实现收藏/取消收藏
    const endpoint = `/api/favorites/${question.value.id}`
    const method = question.value.isFavorited ? 'delete' : 'post'
    console.log('收藏操作，方法:', method, '，端点:', endpoint)
    
    console.log('发送请求')
    
    // 使用已配置好的service实例发送请求
    let response: any
    if (method === 'post') {
      response = await service.post(endpoint, {})
    } else {
      response = await service.delete(endpoint, { data: {} })
    }
    console.log('收藏操作响应:', response)
    
    if (response.success) {
      console.log('收藏操作成功')
      question.value.isFavorited = !question.value.isFavorited
      question.value.markCount += question.value.isFavorited ? 1 : -1
      ElMessage.success(response.message || (question.value.isFavorited ? '收藏成功' : '取消收藏成功'))
    } else {
      console.log('收藏操作失败，后端返回错误:', response.message)
      // 处理后端返回的错误
      ElMessage.error(response.message || '操作失败，请稍后重试')
    }
  } catch (err: any) {
    console.error('收藏操作失败:', err)
    console.error('错误详情:', err.response)
    // 处理网络错误或其他错误
    if (err.response) {
      console.log('后端返回错误:', err.response.data)
      // 后端返回的错误
      ElMessage.error(err.response.data.message || '操作失败，请稍后重试')
    } else {
      console.log('网络错误或其他错误:', err.message)
      // 网络错误或其他错误
      ElMessage.error('网络错误，请检查后端服务是否正常')
    }
  }
}

// 分享题目
const shareQuestion = async () => {
  if (!question.value) return
  
  try {
    const response = await service.post(`/api/questions/detail/${question.value.id}/share`, {}) as any
    
    if (response.success) {
      question.value.shareCount += 1
      ElMessage.success('分享成功')
      
      // 显示分享链接
      const shareUrl = `${window.location.origin}/question/${question.value.id}`
      await ElMessageBox.alert(
        `<p>分享链接：</p><p style="word-break: break-all;">${shareUrl}</p>`,
        '分享题目',
        {
          dangerouslyUseHTMLString: true,
          confirmButtonText: '复制链接',
          callback: async () => {
            try {
              await navigator.clipboard.writeText(shareUrl)
              ElMessage.success('链接已复制到剪贴板')
            } catch {
              ElMessage.error('复制失败，请手动复制')
            }
          }
        }
      )
    }
  } catch (err: any) {
    console.error('分享操作失败:', err)
    ElMessage.error('操作失败，请稍后重试')
  }
}

// 复制链接
const copyLink = async () => {
  if (!question.value) return
  
  try {
    const shareUrl = `${window.location.origin}/question/${question.value.id}`
    await navigator.clipboard.writeText(shareUrl)
    ElMessage.success('链接已复制到剪贴板')
  } catch {
    ElMessage.error('复制失败，请手动复制')
  }
}

// 分享到微信
const shareToWechat = () => {
  ElMessage.info('请使用微信扫描二维码分享')
}

// 增加浏览量
const incrementViewCount = async (questionId: number) => {
  try {
    const token = localStorage.getItem('token')
    const response = await service.post(`/api/questions/detail/${questionId}/view`, {}, {
      headers: {
        'Authorization': token ? `Bearer ${token}` : ''
      }
    }) as any
    
    if (response.success && question.value) {
      // 更新本地浏览量
      question.value.viewCount += 1
      console.log('浏览量增加成功')
    }
  } catch (error: any) {
    console.error('增加浏览量失败:', error)
    // 静默失败，不影响用户体验
  }
}

// 分享到手机
const shareToMobile = () => {
  ElMessage.info('请使用手机浏览器打开链接')
}

// 监听答案显示状态变化
watch(() => showAnswer.value, (newValue) => {
  if (newValue) {
    studyStats.value.viewAnswer = true
  }
})

// 页面卸载时提交刷题记录
onUnmounted(() => {
  recordPractice()
})

onMounted(() => {
  fetchQuestion()
})
</script>

<style scoped>
.question-detail-container {
  min-height: 100vh;
  background: #f5f5f5;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  position: relative;
  overflow-x: hidden;
}

/* 顶部导航样式 */
.top-nav {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  padding: 16px 24px;
  margin-bottom: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

/* 回退按钮统一样式 */
:deep(.el-page-header) {
  padding: 0 !important;
}

:deep(.el-page-header__left) {
  display: flex;
  align-items: center;
  gap: 12px;
}

:deep(.el-page-header__back) {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  color: #666;
}

:deep(.el-page-header__back:hover) {
  background: rgba(102, 126, 234, 0.1);
  color: #667eea;
  transform: translateY(-1px);
}

:deep(.el-page-header__title) {
  font-size: 18px;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
}

/* 顶部渐变背景 */
.top-gradient {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 400px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  opacity: 0.08;
  z-index: 0;
  border-radius: 0 0 32px 32px;
}

.main-content {
  display: flex;
  gap: 24px;
  max-width: 1200px;
  margin: 0 auto 60px;
  padding: 40px 24px 0;
  position: relative;
  z-index: 1;
}

.left-content {
  flex: 1;
  min-width: 0;
}

.right-content {
  width: 300px;
  flex-shrink: 0;
}

.loading-state,
.error-state {
  background: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  padding: 40px;
  margin-bottom: 24px;
}

.question-content {
  background: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  padding: 32px;
}

.question-header {
  margin-bottom: 32px;
  border-bottom: 1px solid #e0e0e0;
  padding-bottom: 24px;
}

.title-section {
  margin-bottom: 16px;
}

.question-title {
  font-size: 24px;
  font-weight: 700;
  color: #2c3e50;
  margin: 0 0 16px 0;
  line-height: 1.5;
  letter-spacing: 0.5px;
}

.question-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.difficulty-tag {
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 2px;
}

.category-tag {
  font-size: 11px;
  padding: 2px 6px;
  background-color: #f0f0f0;
  color: #666666;
  border-radius: 2px;
}

.question-meta {
  display: flex;
  gap: 16px;
  align-items: center;
}

.meta-btn {
  font-size: 12px;
  padding: 4px 8px;
  color: #666666;
}

.favorite-btn {
  transition: all 0.3s ease;
}

.favorite-btn.favorited {
  color: #F56C6C;
}

.favorite-btn.favorited i {
  color: #F56C6C;
}

.action-buttons {
  margin-bottom: 32px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e0e0e0;
}

.all-buttons {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.right-buttons {
  display: flex;
  gap: 8px;
  margin-left: auto;
}

.action-btn {
  font-size: 13px;
  padding: 6px 14px;
  color: #666666;
  border-radius: 4px;
}

.action-btn.active {
  color: #409EFF;
  border-bottom: 2px solid #409EFF;
  background-color: #f8f9fa;
}

.right-buttons .action-btn {
  font-size: 12px;
  padding: 4px 10px;
}

.answer-section {
  margin-bottom: 32px;
}

.answer-hidden {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 80px 20px;
  background-color: #f9f9f9;
  border-radius: 8px;
  border: 1px solid #e0e0e0;
}

.hidden-icon {
  margin-bottom: 24px;
  opacity: 0.6;
}

.hide-icon {
  font-size: 100px;
  color: #c0c4cc;
}

.hidden-text {
  font-size: 20px;
  color: #909399;
  margin-bottom: 32px;
  font-weight: 500;
}

.show-answer-btn {
  font-size: 16px;
  padding: 10px 40px;
  font-weight: 500;
}

.answer-content {
  padding: 0;
}

/* Markdown渲染样式 */
.markdown-preview {
  line-height: 1.8;
  color: #333333;
  font-size: 14px;
}

:deep(.markdown-preview h1),
:deep(.markdown-preview h2),
:deep(.markdown-preview h3),
:deep(.markdown-preview h4),
:deep(.markdown-preview h5),
:deep(.markdown-preview h6) {
  color: #2c3e50;
  font-weight: 700;
  line-height: 1.45;
  margin: 24px 0 14px;
}

:deep(.markdown-preview h1) {
  font-size: 24px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e0e0e0;
}

:deep(.markdown-preview h2) {
  font-size: 20px;
  padding-bottom: 6px;
  border-bottom: 1px solid #f0f0f0;
}

:deep(.markdown-preview h3) {
  font-size: 18px;
}

:deep(.markdown-preview p) {
  margin: 0 0 16px;
  text-align: justify;
}

:deep(.markdown-preview strong) {
  font-weight: 700;
  color: #2c3e50;
}

:deep(.markdown-preview em) {
  font-style: italic;
  color: #666666;
}

:deep(.markdown-preview ul),
:deep(.markdown-preview ol) {
  margin: 0 0 16px;
  padding-left: 24px;
}

:deep(.markdown-preview li) {
  margin: 6px 0;
  line-height: 1.7;
}

:deep(.markdown-preview pre) {
  background-color: #f5f5f5;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 14px 16px;
  margin: 16px 0;
  overflow-x: auto;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 13px;
  line-height: 1.6;
  color: #333333;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

:deep(.markdown-preview code) {
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 0.92em;
  background: rgba(64, 158, 255, 0.08);
  padding: 2px 6px;
  border-radius: 4px;
}

:deep(.markdown-preview pre code) {
  background: transparent;
  padding: 0;
  border-radius: 0;
}

:deep(.markdown-preview img),
:deep(.content-image) {
  max-width: 100%;
  height: auto;
  border-radius: 4px;
  margin: 16px 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

:deep(.markdown-preview a) {
  color: #1890ff;
  text-decoration: none;
  border-bottom: 1px solid #1890ff;
  padding-bottom: 1px;
  transition: all 0.3s;
}

:deep(.markdown-preview a:hover) {
  color: #40a9ff;
  border-bottom-color: #40a9ff;
}

:deep(.markdown-preview blockquote) {
  margin: 16px 0;
  padding: 12px 16px;
  color: #5f6b7a;
  background: #f7faff;
  border-left: 4px solid #91caff;
  border-radius: 0 8px 8px 0;
}

:deep(.markdown-preview hr) {
  border: 0;
  border-top: 1px solid #e5e7eb;
  margin: 24px 0;
}

:deep(.markdown-preview table) {
  width: 100%;
  border-collapse: collapse;
  margin: 16px 0;
  overflow: hidden;
  border-radius: 8px;
  box-shadow: 0 0 0 1px #ebeef5 inset;
}

:deep(.markdown-preview th),
:deep(.markdown-preview td) {
  padding: 10px 12px;
  text-align: left;
  border: 1px solid #ebeef5;
  vertical-align: top;
}

:deep(.markdown-preview th) {
  font-weight: 600;
  color: #2c3e50;
  background: #f8fafc;
}

.related-questions {
  margin-top: 40px;
  padding-top: 24px;
  border-top: 1px solid #e0e0e0;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #2c3e50;
  margin: 0 0 16px 0;
}

.related-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.related-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background-color: #f9f9f9;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.related-item:hover {
  background-color: #f0f0f0;
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.related-id {
  font-size: 12px;
  color: #909399;
  width: 40px;
  flex-shrink: 0;
}

.related-title {
  flex: 1;
  font-size: 14px;
  color: #333333;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.related-difficulty {
  font-size: 10px;
  padding: 1px 6px;
  flex-shrink: 0;
}

.share-reward {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  background-color: #f0f7ff;
  border-radius: 8px;
  border: 1px solid #e0e0e0;
  margin-top: 32px;
}

.reward-text {
  font-size: 14px;
  color: #666666;
  font-weight: 500;
}

.share-buttons {
  display: flex;
  gap: 12px;
}

.share-btn {
  width: 36px;
  height: 36px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
  background-color: #ffffff;
  border: 1px solid #e0e0e0;
  color: #666666;
  font-size: 16px;
}

.share-btn:hover {
  background-color: #f5f5f5;
  color: #409EFF;
  border-color: #409EFF;
}

/* 右侧边栏 */
.sidebar {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.stats-card,
.category-card {
  background: #ffffff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  padding: 20px;
}

.card-title {
  font-size: 14px;
  font-weight: 600;
  color: #2c3e50;
  margin: 0 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 1px solid #e0e0e0;
}

.stats-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stat-label {
  font-size: 13px;
  color: #666666;
}

.stat-value {
  font-size: 13px;
  font-weight: 500;
  color: #333333;
}

.category-info {
  display: flex;
  align-items: center;
}

.category-name {
  font-size: 13px;
  color: #333333;
  background-color: #f0f0f0;
  padding: 4px 8px;
  border-radius: 4px;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .main-content {
    flex-direction: column;
  }
  
  .right-content {
    width: 100%;
  }
  
  .sidebar {
    flex-direction: row;
    flex-wrap: wrap;
  }
  
  .stats-card,
  .category-card {
    flex: 1;
    min-width: 250px;
  }
}

@media (max-width: 768px) {
  .top-nav {
    padding: 0 16px;
  }
  
  .main-content {
    padding: 0 16px 32px;
    gap: 16px;
  }
  
  .question-content {
    padding: 20px;
  }
  
  .question-title {
    font-size: 20px;
  }
  
  .all-buttons {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .right-buttons {
    margin-left: 0;
    align-self: stretch;
    justify-content: flex-end;
  }
  
  .action-btn {
    font-size: 12px;
    padding: 6px 12px;
  }
  
  .answer-section {
    min-height: 300px;
  }
  
  .answer-content {
    padding: 20px;
  }
  
  .answer-title {
    font-size: 18px;
  }
  
  .hidden-icon {
    font-size: 80px;
  }
  
  .hidden-text {
    font-size: 16px;
  }
  
  .show-answer-btn {
    font-size: 14px;
    padding: 8px 32px;
  }
  
  .sidebar {
    flex-direction: column;
  }
  
  .stats-card,
  .category-card {
    width: 100%;
  }
  
  .share-reward {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
  
  .share-buttons {
    align-self: stretch;
    justify-content: flex-end;
  }
}

.question-detail-container {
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

.detail-main {
  width: min(1180px, calc(100% - 36px));
  margin: 0 auto;
  padding: 42px 0 72px;
}

.state-panel {
  padding: 28px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
}

.empty-panel {
  min-height: 300px;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 14px;
  text-align: center;
}

.empty-panel i {
  color: var(--orange);
  font-size: 32px;
}

.question-hero {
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
  margin: 8px 0 16px;
  max-width: 920px;
  font-size: clamp(32px, 5.4vw, 62px);
  line-height: 1.06;
  font-weight: 900;
}

.tag-line {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tag-line span,
.difficulty-tag {
  padding: 7px 10px;
  border: 1px solid var(--line);
  border-radius: 6px;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.38);
  font-size: 12px;
  font-weight: 900;
}

.difficulty-tag {
  color: #fffaf0;
  border-color: var(--ink);
  background: var(--ink);
}

.ghost-action,
.back-link,
.toolbar-strip button,
.share-actions button,
.primary-action {
  min-height: 44px;
  border-radius: 8px;
  font-weight: 900;
  cursor: pointer;
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.ghost-action,
.back-link,
.toolbar-strip button,
.share-actions button {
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

.toolbar-strip {
  margin-top: 28px;
  padding: 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
}

.toolbar-strip button.active {
  color: var(--orange);
  border-color: rgba(255, 107, 53, 0.42);
  background: rgba(255, 107, 53, 0.1);
}

.detail-layout {
  margin-top: 22px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 318px;
  gap: 22px;
  align-items: start;
}

.content-column,
.side-column {
  display: grid;
  gap: 18px;
}

.reading-panel,
.answer-panel,
.related-panel,
.stat-panel,
.share-panel {
  padding: 24px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
}

.section-head {
  margin-bottom: 18px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--line);
}

.section-head h2,
.stat-panel h2,
.share-panel h2 {
  margin: 6px 0 0;
  color: var(--ink);
  font-size: 25px;
  line-height: 1.25;
  font-weight: 900;
}

.markdown-preview {
  color: var(--ink-2);
  font-size: 16px;
  line-height: 1.9;
}

.markdown-preview :deep(h1),
.markdown-preview :deep(h2),
.markdown-preview :deep(h3) {
  margin: 24px 0 10px;
  color: var(--ink);
  line-height: 1.35;
}

.markdown-preview :deep(p) {
  margin: 0 0 14px;
}

.markdown-preview :deep(pre) {
  padding: 16px;
  overflow-x: auto;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(21, 23, 18, 0.06);
}

.markdown-preview :deep(code) {
  font-family: "SFMono-Regular", Consolas, "Liberation Mono", monospace;
}

.markdown-preview :deep(ul),
.markdown-preview :deep(ol) {
  padding-left: 22px;
}

.empty-copy {
  color: var(--muted);
}

.answer-hidden {
  min-height: 260px;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 12px;
  border: 1px dashed var(--line);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.3);
  text-align: center;
}

.answer-hidden .el-icon {
  color: var(--orange);
  font-size: 32px;
}

.answer-hidden span,
.share-panel p {
  color: var(--muted);
  line-height: 1.7;
}

.related-item {
  padding: 14px 0;
  display: grid;
  grid-template-columns: 48px minmax(0, 1fr) 58px;
  gap: 12px;
  align-items: center;
  border-top: 1px solid var(--line);
  cursor: pointer;
}

.related-item:first-of-type {
  border-top: none;
}

.related-item span,
.stat-grid strong {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
}

.related-item span {
  color: var(--orange);
  font-size: 24px;
  font-weight: 900;
}

.related-item strong {
  line-height: 1.5;
}

.related-item em {
  color: var(--muted);
  font-style: normal;
  font-size: 13px;
  font-weight: 800;
}

.side-column {
  position: sticky;
  top: 96px;
}

.stat-panel {
  border-color: var(--ink);
  box-shadow: 10px 10px 0 rgba(255, 107, 53, 0.16);
}

.stat-grid {
  margin-top: 18px;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.stat-grid article {
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.34);
}

.stat-grid span {
  color: var(--muted);
  font-size: 12px;
}

.stat-grid strong {
  display: block;
  margin-top: 6px;
  font-size: 28px;
}

.share-actions {
  margin-top: 16px;
  display: grid;
  gap: 10px;
}

.ghost-action:hover,
.back-link:hover,
.toolbar-strip button:hover,
.share-actions button:hover,
.primary-action:hover,
.related-item:hover {
  transform: translateY(-2px);
}

@media (max-width: 980px) {
  .studio-nav {
    flex-wrap: wrap;
  }

  .question-hero,
  .detail-layout {
    grid-template-columns: 1fr;
  }

  .side-column {
    position: static;
  }
}

@media (max-width: 620px) {
  .toolbar-strip button,
  .share-actions button,
  .primary-action,
  .back-link,
  .ghost-action {
    width: 100%;
  }

  .stat-grid {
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


