<template>
  <div class="profile-page">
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

      <nav class="studio-nav" aria-label="个人中心导航">
        <router-link v-for="item in navItems" :key="item.path" :to="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="studio-actions">
        <button type="button" class="ghost-link" @click="openEdit">编辑资料</button>
        <button type="button" class="ink-link" @click="logout">
          <el-icon><User /></el-icon>
          退出登录
        </button>
      </div>
    </header>

    <main class="profile-main">
      <section class="profile-hero" aria-labelledby="profile-title">
        <div class="identity-panel">
          <el-avatar :size="78" :src="avatarUrl" class="avatar-ring">{{ userInitial }}</el-avatar>
          <div>
            <span class="section-kicker">Personal Console</span>
            <h1 id="profile-title">{{ displayName }}</h1>
            <p>意向岗位：{{ targetRoleName }} · {{ profile?.targetCity || '未设置意向城市' }}</p>
          </div>
        </div>

        <aside class="profile-stats" aria-label="训练统计">
          <article>
            <strong>{{ practiceStats.totalCount }}</strong>
            <span>刷题记录</span>
          </article>
          <article>
            <strong>{{ interviewStats.count }}</strong>
            <span>模拟面试</span>
          </article>
          <article>
            <strong>{{ interviewStats.averageScore || '待生成' }}</strong>
            <span>平均分</span>
          </article>
          <article>
            <strong>{{ resumes.length }}</strong>
            <span>简历资产</span>
          </article>
        </aside>
      </section>

      <section class="profile-grid" aria-label="个人中心工作区">
        <section class="info-panel" aria-labelledby="info-title">
          <div class="panel-head">
            <div>
              <span>Profile</span>
              <h2 id="info-title">个人信息</h2>
            </div>
            <button type="button" @click="openEdit">
              <el-icon><EditPen /></el-icon>
              编辑
            </button>
          </div>

          <dl class="info-list">
            <div><dt>用户名</dt><dd>{{ profile?.username || '-' }}</dd></div>
            <div><dt>昵称</dt><dd>{{ displayName }}</dd></div>
            <div><dt>邮箱</dt><dd>{{ profile?.email || '-' }}</dd></div>
            <div><dt>手机号</dt><dd>{{ profile?.phone || '-' }}</dd></div>
            <div><dt>意向岗位</dt><dd>{{ targetRoleName }}</dd></div>
            <div><dt>意向城市</dt><dd>{{ profile?.targetCity || '-' }}</dd></div>
            <div><dt>期望薪资</dt><dd>{{ profile?.expectedSalary || '-' }}</dd></div>
            <div><dt>招聘类型</dt><dd>{{ profile?.preferredCompanyType || '-' }}</dd></div>
          </dl>
        </section>

        <section class="training-panel" aria-labelledby="training-title">
          <div class="panel-head">
            <div>
              <span>Training Signal</span>
              <h2 id="training-title">训练信号</h2>
            </div>
            <small>最近 {{ recentScores.length }} 场</small>
          </div>

          <div class="chart-wrap">
            <svg viewBox="0 0 320 150" role="img" aria-label="最近模拟面试得分趋势">
              <polyline class="grid-line" points="0,120 320,120" />
              <polyline class="grid-line" points="0,80 320,80" />
              <polyline class="grid-line" points="0,40 320,40" />
              <polygon class="trend-fill" :points="trendFillPoints" />
              <polyline class="trend-line" :points="trendLinePoints" />
              <circle v-for="point in chartPoints" :key="point.x" :cx="point.x" :cy="point.y" r="4" />
            </svg>
            <div class="chart-labels">
              <span v-for="label in chartLabels" :key="label">{{ label }}</span>
            </div>
          </div>

          <div class="ability-bars">
            <div v-for="item in abilities" :key="item.label">
              <span>{{ item.label }}</span>
              <i><b :style="{ width: `${item.value}%`, background: item.color }"></b></i>
              <strong>{{ item.value }}</strong>
            </div>
          </div>
        </section>

        <section class="resume-panel" aria-labelledby="resume-title">
          <div class="panel-head">
            <div>
              <span>Resume Assets</span>
              <h2 id="resume-title">我的简历</h2>
            </div>
            <el-upload :auto-upload="false" :show-file-list="false" accept=".pdf,.docx,.txt,.md" :on-change="uploadResume">
              <button type="button" class="upload-main" :disabled="resumeUploading">
                <el-icon><Plus /></el-icon>
                {{ resumeUploading ? '解析中' : '上传简历' }}
              </button>
            </el-upload>
          </div>

          <div v-if="resumes.length" class="resume-list">
            <article v-for="resume in resumes" :key="resume.id" class="resume-row">
              <div class="file-icon">
                <el-icon><Document /></el-icon>
              </div>
              <div class="resume-body">
                <h3>{{ resume.originalFileName }}</h3>
                <p>{{ resume.summary || '已上传，暂无可展示摘要' }}</p>
                <div class="resume-tags">
                  <span>岗位：{{ resume.intentionJob || '-' }}</span>
                  <span>类型：{{ resume.recruitmentType || '-' }}</span>
                  <span>城市：{{ resume.intentionCity || '-' }}</span>
                  <span>薪资：{{ resume.expectedSalary || '-' }}</span>
                </div>
              </div>
              <div class="file-actions">
                <a :href="assetUrl(resume.fileUrl)" target="_blank" rel="noreferrer" title="查看简历">
                  <el-icon><Download /></el-icon>
                </a>
                <button type="button" title="删除简历" @click="removeResume(resume.id)">
                  <el-icon><Delete /></el-icon>
                </button>
              </div>
            </article>
          </div>

          <div v-else class="upload-zone">
            <el-icon><Upload /></el-icon>
            <strong>暂无简历</strong>
            <span>上传后会解析意向岗位、招聘类型、意向城市和期望薪资</span>
          </div>
        </section>
      </section>
    </main>

    <el-dialog v-model="editVisible" title="编辑个人信息" width="620px">
      <el-form label-width="88px" class="edit-form">
        <el-form-item label="头像">
          <div class="avatar-edit">
            <el-avatar :size="54" :src="assetUrl(editForm.avatar)">{{ userInitial }}</el-avatar>
            <el-upload :auto-upload="false" :show-file-list="false" accept=".jpg,.jpeg,.png,.webp,.gif" :on-change="uploadAvatar">
              <el-button :loading="avatarUploading">上传头像</el-button>
            </el-upload>
          </div>
        </el-form-item>
        <el-form-item label="昵称"><el-input v-model="editForm.nickname" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="editForm.email" /></el-form-item>
        <el-form-item label="手机号"><el-input v-model="editForm.phone" /></el-form-item>
        <el-form-item label="意向岗位">
          <el-select v-model="editForm.targetJobRoleId" clearable filterable placeholder="选择意向岗位">
            <el-option v-for="role in jobRoles" :key="role.id" :label="role.name" :value="role.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="意向城市"><el-input v-model="editForm.targetCity" placeholder="如：杭州、上海" /></el-form-item>
        <el-form-item label="招聘类型">
          <el-select v-model="editForm.preferredCompanyType" clearable placeholder="选择招聘类型">
            <el-option label="校招" value="校招" />
            <el-option label="社招" value="社招" />
            <el-option label="实习" value="实习" />
          </el-select>
        </el-form-item>
        <el-form-item label="期望薪资"><el-input v-model="editForm.expectedSalary" placeholder="如：15k-20k、面议" /></el-form-item>
        <el-form-item label="个人简介"><el-input v-model="editForm.bio" type="textarea" :rows="3" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveProfile">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import {
  Clock,
  Collection,
  Delete,
  Document,
  Download,
  EditPen,
  House,
  Monitor,
  Plus,
  Star,
  Upload,
  User
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import aiInterviewApi, { type AIInterviewHistoryItem } from '@/api/aiInterview'
import jobRoleApi, { type JobRoleOption } from '@/api/jobRoles'
import resumeApi, { type UserResume } from '@/api/resumes'
import userApi, { emptyPracticeStats } from '@/api/user'
import { authUser, clearAuthSession, getAvatarInitial, getDisplayName, loadCurrentUser, refreshAuthState, type AuthUser } from '@/utils/auth'

const router = useRouter()
const navItems = [
  { label: '首页', path: '/user', icon: House },
  { label: '岗位刷题', path: '/user/practice', icon: Collection },
  { label: '模拟面试', path: '/user/interview/ai/create', icon: Monitor },
  { label: '历史记录', path: '/user/history', icon: Clock },
  { label: '我的收藏', path: '/user/favorites', icon: Star },
  { label: '个人中心', path: '/user/profile', icon: User }
]

const profile = ref<AuthUser | null>(authUser.value)
const practiceStats = ref({ ...emptyPracticeStats })
const interviewHistory = ref<AIInterviewHistoryItem[]>([])
const resumes = ref<UserResume[]>([])
const jobRoles = ref<JobRoleOption[]>([])
const editVisible = ref(false)
const saving = ref(false)
const avatarUploading = ref(false)
const resumeUploading = ref(false)
const editForm = reactive<Partial<AuthUser>>({})
const AVATAR_MAX_SIZE = 2 * 1024 * 1024
const AVATAR_ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp', 'image/gif']

const displayName = computed(() => getDisplayName(profile.value || authUser.value))
const userInitial = computed(() => getAvatarInitial(profile.value || authUser.value))
const avatarUrl = computed(() => assetUrl(profile.value?.avatar))
const targetRoleName = computed(() => jobRoles.value.find((role) => role.id === profile.value?.targetJobRoleId)?.name || '暂未设置')
const scoredInterviews = computed(() => interviewHistory.value.filter((item) => typeof item.totalScore === 'number'))
const interviewStats = computed(() => {
  const scores = scoredInterviews.value.map((item) => Number(item.totalScore || 0))
  const average = scores.length ? Math.round(scores.reduce((sum, score) => sum + score, 0) / scores.length) : 0
  return { count: interviewHistory.value.length, averageScore: average }
})
const recentScores = computed(() => {
  const scores = scoredInterviews.value.slice(0, 6).reverse().map((item) => Number(item.totalScore || 0))
  return scores.length ? scores : [0]
})
const chartPoints = computed(() => {
  const scores = recentScores.value
  const step = scores.length > 1 ? 320 / (scores.length - 1) : 320
  return scores.map((score, index) => ({ x: Math.round(index * step), y: Math.max(18, Math.min(132, 132 - score * 1.05)) }))
})
const trendLinePoints = computed(() => chartPoints.value.map((point) => `${point.x},${point.y}`).join(' '))
const trendFillPoints = computed(() => `${trendLinePoints.value} 320,150 0,150`)
const chartLabels = computed(() => recentScores.value.map((_, index) => `第${index + 1}场`))
const abilities = computed(() => [
  { label: '完成率', value: Math.round(practiceStats.value.completionRate || 0), color: '#ff6b35' },
  { label: '查看答案', value: percent(practiceStats.value.viewAnswerCount, practiceStats.value.totalCount), color: '#0e9f8f' },
  { label: '面试均分', value: interviewStats.value.averageScore, color: '#151712' },
  { label: '等级经验', value: Math.min(100, Number(profile.value?.experience || 0)), color: '#cf4119' }
])

function assetUrl(value?: string) {
  if (!value) return ''
  if (/^https?:\/\//.test(value)) return value
  return `http://localhost:8080${value}`
}

function percent(value: number, total: number) {
  return total > 0 ? Math.round((value / total) * 100) : 0
}

function openEdit() {
  Object.assign(editForm, {
    nickname: profile.value?.nickname || '',
    email: profile.value?.email || '',
    phone: profile.value?.phone || '',
    bio: profile.value?.bio || '',
    avatar: profile.value?.avatar || '',
    targetJobRoleId: profile.value?.targetJobRoleId,
    preferredCompanyType: profile.value?.preferredCompanyType || '',
    targetCity: profile.value?.targetCity || '',
    expectedSalary: profile.value?.expectedSalary || ''
  })
  editVisible.value = true
}

async function saveProfile() {
  saving.value = true
  try {
    const updated = await userApi.updateProfile(editForm)
    if (updated) {
      profile.value = updated
      localStorage.setItem('currentUser', JSON.stringify(updated))
      refreshAuthState()
    }
    editVisible.value = false
    ElMessage.success('个人信息已更新')
  } finally {
    saving.value = false
  }
}

async function uploadAvatar(file: any) {
  const raw = file.raw as File | undefined
  if (!raw) return

  if (!AVATAR_ALLOWED_TYPES.includes(raw.type)) {
    ElMessage.warning('头像仅支持 JPG、PNG、WEBP、GIF 格式')
    return
  }

  if (raw.size > AVATAR_MAX_SIZE) {
    ElMessage.warning('头像大小不能超过 2MB，请压缩后再上传')
    return
  }

  avatarUploading.value = true
  try {
    const updated = await userApi.uploadAvatar(raw)
    if (updated) {
      profile.value = updated
      editForm.avatar = updated.avatar
      localStorage.setItem('currentUser', JSON.stringify(updated))
      refreshAuthState()
      await loadCurrentUser().catch(() => null)
    }
    ElMessage.success('头像已更新')
  } catch (error: any) {
    console.error('头像上传失败:', error)
    ElMessage.error(error?.message || '头像上传失败，请稍后重试')
  } finally {
    avatarUploading.value = false
  }
}

async function uploadResume(file: any) {
  const raw = file.raw as File | undefined
  if (!raw) return
  resumeUploading.value = true
  try {
    const resume = await resumeApi.uploadResume(raw)
    if (resume) {
      resumes.value = [resume, ...resumes.value.filter((item) => item.id !== resume.id)]
      ElMessage.success('简历上传并解析完成')
    }
  } finally {
    resumeUploading.value = false
  }
}

async function removeResume(id: number) {
  try {
    await ElMessageBox.confirm('确定删除这份简历吗？', '删除简历', { type: 'warning' })
    await resumeApi.deleteResume(id)
    resumes.value = resumes.value.filter((item) => item.id !== id)
    ElMessage.success('简历已删除')
  } catch (error: any) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(error?.message || '删除简历失败，请稍后重试')
  }
}

function logout() {
  clearAuthSession()
  router.push('/login')
}

onMounted(async () => {
  refreshAuthState()
  const [currentProfile, stats, history, resumeList, roles] = await Promise.allSettled([
    loadCurrentUser(),
    userApi.getPracticeStats(),
    aiInterviewApi.getInterviewHistory(20),
    resumeApi.listResumes(),
    jobRoleApi.listJobRoles()
  ])

  if (currentProfile.status === 'fulfilled') profile.value = currentProfile.value
  if (stats.status === 'fulfilled') practiceStats.value = stats.value
  if (history.status === 'fulfilled') interviewHistory.value = history.value
  if (resumeList.status === 'fulfilled') resumes.value = resumeList.value
  if (roles.status === 'fulfilled') jobRoles.value = roles.value
})
</script>

<style scoped>
.profile-page {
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
.file-actions a {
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
  cursor: pointer;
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

.profile-main {
  width: min(1180px, calc(100% - 36px));
  margin: 0 auto;
  padding: clamp(38px, 6vw, 72px) 0 76px;
}

.profile-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(360px, 0.62fr);
  gap: clamp(30px, 5vw, 70px);
  align-items: end;
}

.identity-panel {
  display: flex;
  align-items: center;
  gap: 22px;
  min-width: 0;
}

.avatar-ring {
  flex: none;
  border: 2px solid rgba(255, 250, 240, 0.95);
  background: var(--ink);
  color: #ffffff;
  box-shadow: 8px 8px 0 var(--orange);
  font-size: 30px;
  font-weight: 950;
}

.section-kicker,
.panel-head span {
  color: var(--orange-dark);
  font-size: 12px;
  font-weight: 950;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.identity-panel h1 {
  margin-top: 10px;
  color: var(--ink);
  font-size: clamp(42px, 7vw, 76px);
  line-height: 0.98;
  font-weight: 950;
  letter-spacing: 0;
}

.identity-panel p {
  margin-top: 14px;
  color: var(--ink-2);
  font-size: 16px;
  line-height: 1.8;
  font-weight: 650;
}

.profile-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 250, 240, 0.58);
  box-shadow: 12px 12px 0 rgba(21, 23, 18, 0.05);
  overflow: hidden;
}

.profile-stats article {
  min-width: 0;
  padding: 20px;
  display: grid;
  gap: 6px;
  border-right: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.profile-stats article:nth-child(2n) {
  border-right: none;
}

.profile-stats article:nth-last-child(-n + 2) {
  border-bottom: none;
}

.profile-stats strong {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  color: var(--ink);
  font-size: 36px;
  line-height: 1;
  font-weight: 900;
}

.profile-stats span {
  color: var(--muted);
  font-size: 12px;
  font-weight: 850;
}

.profile-grid {
  margin-top: 38px;
  display: grid;
  grid-template-columns: minmax(290px, 0.42fr) minmax(0, 0.58fr);
  grid-template-areas:
    "info resume"
    "training resume";
  gap: 18px;
  align-items: start;
}

.info-panel,
.training-panel,
.resume-panel {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
}

.info-panel {
  grid-area: info;
  padding: 22px;
}

.training-panel {
  grid-area: training;
  padding: 22px;
}

.resume-panel {
  grid-area: resume;
  min-height: 640px;
}

.panel-head {
  padding-bottom: 16px;
  display: flex;
  align-items: start;
  justify-content: space-between;
  gap: 14px;
  border-bottom: 1px solid var(--line);
}

.resume-panel .panel-head {
  padding: 22px 22px 16px;
}

.panel-head h2 {
  margin-top: 8px;
  color: var(--ink);
  font-size: 24px;
  line-height: 1.18;
  font-weight: 950;
}

.panel-head small {
  padding: 7px 11px;
  border-radius: 999px;
  color: #096f66;
  background: rgba(14, 159, 143, 0.12);
  font-size: 12px;
  font-weight: 900;
  white-space: nowrap;
}

.panel-head button,
.upload-main {
  min-height: 36px;
  padding: 0 13px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid rgba(21, 23, 18, 0.14);
  border-radius: 8px;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.52);
  font-size: 12px;
  font-weight: 950;
  cursor: pointer;
}

.upload-main {
  color: #ffffff;
  border-color: var(--ink);
  background: var(--ink);
  box-shadow: 4px 4px 0 var(--orange);
}

.upload-main:disabled {
  opacity: 0.65;
  cursor: progress;
}

.info-list {
  margin-top: 16px;
  display: grid;
  gap: 13px;
}

.info-list div {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(21, 23, 18, 0.08);
}

.info-list div:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.info-list dt {
  flex: none;
  color: var(--muted);
  font-size: 13px;
  font-weight: 750;
}

.info-list dd {
  min-width: 0;
  margin: 0;
  color: var(--ink);
  overflow-wrap: anywhere;
  text-align: right;
  font-size: 13px;
  font-weight: 950;
}

.chart-wrap {
  margin-top: 18px;
  padding: 8px 4px 0;
}

.chart-wrap svg {
  width: 100%;
  height: auto;
  overflow: visible;
}

.grid-line {
  fill: none;
  stroke: rgba(21, 23, 18, 0.1);
  stroke-width: 1;
}

.trend-fill {
  fill: rgba(14, 159, 143, 0.12);
  stroke: none;
}

.trend-line {
  fill: none;
  stroke: var(--orange);
  stroke-width: 4;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.chart-wrap circle {
  fill: var(--paper-2);
  stroke: var(--orange);
  stroke-width: 3;
}

.chart-labels {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  color: var(--muted);
  font-size: 11px;
  font-weight: 750;
}

.ability-bars {
  margin-top: 20px;
  display: grid;
  gap: 12px;
}

.ability-bars div {
  display: grid;
  grid-template-columns: 64px minmax(0, 1fr) 32px;
  align-items: center;
  gap: 10px;
  color: var(--muted);
  font-size: 12px;
  font-weight: 800;
}

.ability-bars i {
  height: 7px;
  overflow: hidden;
  border-radius: 999px;
  background: rgba(21, 23, 18, 0.1);
}

.ability-bars b {
  display: block;
  height: 100%;
  border-radius: inherit;
}

.ability-bars strong {
  color: var(--ink);
  font-weight: 950;
}

.resume-list {
  max-height: 592px;
  overflow: auto;
}

.resume-row {
  min-height: 126px;
  padding: 18px 22px;
  display: grid;
  grid-template-columns: 44px minmax(0, 1fr) 70px;
  align-items: start;
  gap: 14px;
  border-bottom: 1px solid var(--line);
}

.file-icon {
  width: 42px;
  height: 42px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  color: var(--orange-dark);
  background: rgba(255, 107, 53, 0.1);
  font-size: 20px;
}

.resume-body h3 {
  color: var(--ink);
  overflow-wrap: anywhere;
  font-size: 15px;
  font-weight: 950;
}

.resume-body p {
  margin-top: 7px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.7;
  font-weight: 650;
}

.resume-tags {
  margin-top: 10px;
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.resume-tags span {
  min-height: 27px;
  padding: 0 9px;
  display: inline-flex;
  align-items: center;
  border-radius: 6px;
  color: var(--ink-2);
  background: rgba(255, 255, 255, 0.55);
  border: 1px solid rgba(21, 23, 18, 0.08);
  font-size: 12px;
  font-weight: 850;
}

.file-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.file-actions a,
.file-actions button {
  width: 34px;
  height: 34px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(21, 23, 18, 0.12);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.5);
  color: var(--ink-2);
  cursor: pointer;
}

.file-actions button {
  color: #b73434;
  border-color: rgba(183, 52, 52, 0.2);
  background: rgba(183, 52, 52, 0.08);
}

.upload-zone {
  min-height: 560px;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 10px;
  color: var(--muted);
  background: rgba(255, 255, 255, 0.38);
}

.upload-zone .el-icon {
  color: var(--orange-dark);
  font-size: 30px;
}

.upload-zone strong {
  color: var(--ink);
  font-size: 16px;
  font-weight: 950;
}

.upload-zone span {
  max-width: 320px;
  text-align: center;
  font-size: 13px;
  line-height: 1.7;
  font-weight: 650;
}

.avatar-edit {
  display: flex;
  align-items: center;
  gap: 14px;
}

.edit-form :deep(.el-select) {
  width: 100%;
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

  .profile-hero,
  .profile-grid {
    grid-template-columns: 1fr;
  }

  .profile-grid {
    grid-template-areas:
      "info"
      "training"
      "resume";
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

  .profile-main {
    width: min(100% - 28px, 1180px);
    padding-top: 38px;
  }

  .identity-panel,
  .resume-row,
  .info-list div {
    align-items: flex-start;
    grid-template-columns: 1fr;
    flex-direction: column;
  }

  .identity-panel h1 {
    font-size: 42px;
  }

  .profile-stats {
    grid-template-columns: 1fr;
  }

  .profile-stats article,
  .profile-stats article:nth-child(2n),
  .profile-stats article:nth-last-child(-n + 2) {
    border-right: none;
    border-bottom: 1px solid var(--line);
  }

  .profile-stats article:last-child {
    border-bottom: none;
  }

  .info-list dd {
    text-align: left;
  }

  .panel-head {
    align-items: stretch;
    flex-direction: column;
  }

  .chart-labels {
    grid-template-columns: repeat(3, 1fr);
    gap: 6px;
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


