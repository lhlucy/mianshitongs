<template>
  <div class="interview-create-page">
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

      <nav class="studio-nav" aria-label="模拟面试导航">
        <router-link v-for="item in navItems" :key="item.path" :to="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="studio-actions">
        <router-link class="ghost-link" to="/user/history">查看复盘</router-link>
        <button type="button" class="ink-link" @click="startInterview">
          <el-icon><VideoPlay /></el-icon>
          开始面试
        </button>
      </div>
    </header>

    <main class="create-main">
      <section class="create-hero" aria-labelledby="create-title">
        <div class="hero-copy">
          <span class="section-kicker">AI Mock Interview</span>
          <h1 id="create-title">把面试准备，压缩成一场真实追问</h1>
          <p>
            选择岗位、技术栈和简历后，系统会生成一场岗位化模拟面试。这里强调当前任务、下一步动作和可复盘记录，减少无关装饰。
          </p>
        </div>

        <aside class="interview-orb" aria-label="模拟面试启动控件">
          <button type="button" class="orb-trigger" @click="startInterview" aria-label="开始模拟面试">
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
            <span>{{ selectedRoleName }}</span>
            <strong>{{ techSummary }}</strong>
            <p>{{ previewQuestion }}</p>
          </div>
        </aside>
      </section>

      <section class="setup-layout" aria-label="模拟面试配置">
        <aside class="readiness-panel">
          <div class="readiness-head">
            <span>Readiness</span>
            <strong>{{ readinessScore }}</strong>
          </div>

          <div class="readiness-meter" aria-hidden="true">
            <i :style="{ width: `${readinessScore}%` }"></i>
          </div>

          <div class="signal-grid">
            <article>
              <strong>{{ roleBanks.length || 0 }}</strong>
              <span>岗位方向</span>
            </article>
            <article>
              <strong>{{ currentTechOptions.length }}</strong>
              <span>可选技术</span>
            </article>
            <article>
              <strong>{{ resumes.length }}</strong>
              <span>已存简历</span>
            </article>
          </div>

          <div class="interviewer-note">
            <span>AI 追问预览</span>
            <p>{{ previewQuestion }}</p>
          </div>
        </aside>

        <section class="setup-panel" aria-labelledby="setup-title">
          <div class="panel-head">
            <div>
              <span>Interview Setup</span>
              <h2 id="setup-title">配置本次面试</h2>
            </div>
            <small>{{ selectedRoleName }}</small>
          </div>

          <div class="field-block">
            <strong>目标岗位</strong>
            <div class="role-strip">
              <button
                v-for="role in roleBanks"
                :key="role.code"
                type="button"
                :class="{ active: form.role === role.code }"
                @click="selectRole(role.code)"
              >
                {{ role.name }}
              </button>
            </div>
          </div>

          <div class="field-block">
            <strong>面试名称</strong>
            <el-input
              v-model="form.interviewName"
              maxlength="100"
              show-word-limit
              placeholder="例如：前端工程师二面模拟、Java 后端查漏补缺"
            />
          </div>

          <div class="field-block">
            <strong>技术选择</strong>
            <div class="tech-grid">
              <button
                v-for="tech in currentTechOptions"
                :key="tech"
                type="button"
                :class="{ active: form.techStacks.includes(tech) }"
                @click="toggleTech(tech)"
              >
                <el-icon><Connection /></el-icon>
                {{ tech }}
              </button>
            </div>
          </div>

          <section class="resume-section" aria-label="简历配置">
            <div class="resume-copy">
              <strong>简历（可选）</strong>
              <p>选择已有简历或上传新简历，AI 会结合经历进行追问与评估。</p>
            </div>
            <div class="resume-actions">
              <el-select v-model="selectedResumeId" clearable placeholder="选择已有简历" class="resume-select">
                <el-option
                  v-for="resume in resumes"
                  :key="resume.id"
                  :label="resume.originalFileName"
                  :value="resume.id"
                />
              </el-select>
              <el-upload :auto-upload="false" :show-file-list="false" accept=".pdf,.docx,.txt,.md" :on-change="handleResume">
                <el-button class="upload-btn" :loading="resumeUploading">
                  <el-icon><Upload /></el-icon>
                  上传新简历
                </el-button>
              </el-upload>
            </div>
          </section>

          <div v-if="selectedResume" class="resume-preview">
            <div>
              <strong>{{ selectedResume.originalFileName }}</strong>
              <p>{{ selectedResume.summary || '已选择简历，将用于面试评估。' }}</p>
            </div>
            <dl>
              <div>
                <dt>岗位</dt>
                <dd>{{ selectedResume.intentionJob || '-' }}</dd>
              </div>
              <div>
                <dt>类型</dt>
                <dd>{{ selectedResume.recruitmentType || '-' }}</dd>
              </div>
              <div>
                <dt>城市</dt>
                <dd>{{ selectedResume.intentionCity || '-' }}</dd>
              </div>
              <div>
                <dt>薪资</dt>
                <dd>{{ selectedResume.expectedSalary || '-' }}</dd>
              </div>
            </dl>
          </div>

          <div class="start-row">
            <button type="button" class="primary-action" @click="startInterview">
              <el-icon><VideoPlay /></el-icon>
              开始一场真实节奏的模拟面试
            </button>
            <router-link class="secondary-action" to="/user/history">查看历史复盘</router-link>
          </div>
        </section>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Clock, Collection, Connection, House, Monitor, Star, Upload, User, VideoPlay } from '@element-plus/icons-vue'
import type { AIInterviewCreatePayload } from '@/api/aiInterview'
import jobRoleApi, { type JobRoleConfig, type JobRoleOption } from '@/api/jobRoles'
import resumeApi, { type UserResume } from '@/api/resumes'

const router = useRouter()
const roleBanks = ref<JobRoleOption[]>([])
const currentRoleConfig = ref<JobRoleConfig | null>(null)
const resumes = ref<UserResume[]>([])
const selectedResumeId = ref<number | null>(null)
const resumeUploading = ref(false)
const navItems = [
  { label: '首页', path: '/user', icon: House },
  { label: '岗位刷题', path: '/user/practice', icon: Collection },
  { label: '模拟面试', path: '/user/interview/ai/create', icon: Monitor },
  { label: '历史记录', path: '/user/history', icon: Clock },
  { label: '我的收藏', path: '/user/favorites', icon: Star },
  { label: '个人中心', path: '/user/profile', icon: User }
]

const form = reactive({
  role: '',
  techStacks: [] as string[],
  interviewName: ''
})

const currentTechOptions = computed(() => {
  const role = roleBanks.value.find((item) => item.code === form.role)
  const config = currentRoleConfig.value?.role
  if (config?.typicalTechStack?.length) {
    return config.typicalTechStack
  }
  if (config?.interviewFocus?.length) {
    return config.interviewFocus
  }
  return role?.typicalTechStack || role?.interviewFocus || []
})
const selectedResume = computed(() => resumes.value.find((resume) => resume.id === selectedResumeId.value) || null)
const selectedRole = computed(() => roleBanks.value.find((item) => item.code === form.role))
const selectedRoleName = computed(() => selectedRole.value?.name || '岗位化模拟面试')
const techSummary = computed(() => form.techStacks.length ? `${form.techStacks.length} 项技术已选` : '请选择技术栈')
const readinessScore = computed(() => {
  let score = 24
  if (form.role) score += 24
  if (form.interviewName.trim()) score += 20
  score += Math.min(24, form.techStacks.length * 8)
  if (selectedResume.value) score += 8
  return Math.min(100, score)
})
const previewQuestion = computed(() => {
  const focus = currentRoleConfig.value?.role?.interviewFocus || selectedRole.value?.interviewFocus || []
  if (focus.length) {
    return `请结合你的项目经历，围绕 ${focus[0]} 说说一次你解决技术问题的过程。`
  }
  return '请结合你的项目经历，说明一次你解决复杂技术问题的过程。'
})
const LOADING_DRAFT_PREFIX = 'mianshitong-ai-interview-draft:'

const selectRole = async (role: string) => {
  form.role = role
  try {
    currentRoleConfig.value = await jobRoleApi.getJobRoleConfig(role)
  } catch (error) {
    console.error('加载岗位配置失败:', error)
    currentRoleConfig.value = null
  }

  form.techStacks = currentTechOptions.value.slice(0, 3)
  if (!form.interviewName.trim() || form.interviewName.includes('模拟面试')) {
    const roleName = roleBanks.value.find((item) => item.code === role)?.name || '岗位'
    form.interviewName = `${roleName}模拟面试`
  }
}

const toggleTech = (tech: string) => {
  if (form.techStacks.includes(tech)) {
    form.techStacks = form.techStacks.filter((item) => item !== tech)
    return
  }
  form.techStacks.push(tech)
}

const handleResume = async (file: any) => {
  const raw = file.raw as File | undefined
  if (!raw) return
  resumeUploading.value = true
  try {
    const resume = await resumeApi.uploadResume(raw)
    if (resume) {
      resumes.value = [resume, ...resumes.value.filter((item) => item.id !== resume.id)]
      selectedResumeId.value = resume.id
      ElMessage.success('简历上传并解析完成')
    }
  } finally {
    resumeUploading.value = false
  }
}

watch(
  roleBanks,
  async (roles) => {
    if (!roles.length) return
    if (!roles.some((role) => role.code === form.role)) {
      await selectRole(roles[0].code)
    }
  },
  { immediate: true }
)

const startInterview = () => {
  const role = selectedRole.value
  const interviewName = form.interviewName.trim()
  if (!interviewName) {
    ElMessage.warning('请先填写面试名称')
    return
  }

  const payload: AIInterviewCreatePayload = {
    interviewName,
    jobRoleId: role?.id,
    targetPosition: selectedRoleName.value,
    interviewLanguage: 'zh-CN',
    techStacks: form.techStacks,
    resumeFileName: selectedResume.value?.originalFileName,
    resumeContent: selectedResume.value?.content,
    voiceEnabled: true
  }
  const draftKey = `${LOADING_DRAFT_PREFIX}${Date.now()}`

  try {
    sessionStorage.setItem(draftKey, JSON.stringify(payload))
    router.push({
      name: 'AIInterviewLoading',
      query: {
        draft: draftKey,
        role: selectedRoleName.value,
        name: interviewName,
        tech: form.techStacks.join(' / ')
      }
    })
  } catch {
    ElMessage.error('暂时无法创建加载任务，请稍后重试')
  }
}

onMounted(async () => {
  try {
    const [resumeList, roleList] = await Promise.all([
      resumeApi.listResumes(),
      jobRoleApi.listJobRoles()
    ])
    resumes.value = resumeList
    roleBanks.value = roleList
    if (roleList.length && !form.role) {
      await selectRole(roleList[0].code)
    }
  } catch (error) {
    console.error('加载面试创建页数据失败:', error)
    ElMessage.error('面试配置加载失败，请稍后重试')
  }
})
</script>

<style scoped>
.interview-create-page {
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

.create-main {
  width: min(1180px, calc(100% - 36px));
  margin: 0 auto;
  padding: clamp(38px, 6vw, 74px) 0 76px;
}

.create-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(330px, 0.74fr);
  align-items: center;
  gap: clamp(34px, 6vw, 82px);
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
  max-width: 780px;
  color: var(--ink);
  font-size: clamp(42px, 7vw, 80px);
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

.interview-orb {
  min-height: 450px;
  padding: 28px;
  display: grid;
  align-content: center;
  justify-items: center;
  gap: 24px;
  border: 1px solid rgba(21, 23, 18, 0.14);
  border-radius: 8px;
  background: rgba(255, 250, 240, 0.58);
  box-shadow: 18px 18px 0 rgba(21, 23, 18, 0.07);
  overflow: hidden;
}

.orb-trigger {
  position: relative;
  width: min(250px, 70vw);
  aspect-ratio: 1;
  border: none;
  border-radius: 50%;
  background: transparent;
  cursor: pointer;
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
  font-size: 38px;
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
  max-width: 380px;
  display: grid;
  gap: 9px;
  text-align: center;
}

.orb-copy span {
  color: var(--orange-dark);
  font-size: 12px;
  font-weight: 950;
}

.orb-copy strong {
  color: var(--ink);
  font-size: 28px;
  line-height: 1.14;
  font-weight: 950;
}

.orb-copy p {
  color: var(--muted);
  font-size: 14px;
  line-height: 1.8;
  font-weight: 700;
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

.setup-layout {
  margin-top: 38px;
  display: grid;
  grid-template-columns: minmax(280px, 0.42fr) minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}

.readiness-panel,
.setup-panel {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--panel);
}

.readiness-panel {
  position: sticky;
  top: 88px;
  padding: 22px;
  display: grid;
  gap: 20px;
  box-shadow: 12px 12px 0 rgba(21, 23, 18, 0.05);
}

.readiness-head {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 16px;
}

.readiness-head span,
.interviewer-note span,
.panel-head span {
  color: var(--orange-dark);
  font-size: 12px;
  font-weight: 950;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.readiness-head strong {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  color: var(--ink);
  font-size: 52px;
  line-height: 0.9;
  font-weight: 900;
}

.readiness-meter,
.readiness-meter i {
  height: 8px;
  border-radius: 999px;
}

.readiness-meter {
  overflow: hidden;
  background: rgba(21, 23, 18, 0.1);
}

.readiness-meter i {
  display: block;
  background: linear-gradient(90deg, var(--teal), var(--orange));
}

.signal-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.signal-grid article {
  min-width: 0;
  padding: 14px 10px;
  display: grid;
  gap: 4px;
  border-right: 1px solid var(--line);
}

.signal-grid article:last-child {
  border-right: none;
}

.signal-grid strong {
  font-family: "DIN Alternate", "Avenir Next", sans-serif;
  color: var(--ink);
  font-size: 28px;
  line-height: 1;
  font-weight: 900;
}

.signal-grid span {
  color: var(--muted);
  font-size: 12px;
  font-weight: 850;
}

.interviewer-note {
  padding: 16px;
  display: grid;
  gap: 10px;
  border: 1px dashed rgba(21, 23, 18, 0.18);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.42);
}

.interviewer-note p {
  color: var(--ink-2);
  font-size: 14px;
  line-height: 1.8;
  font-weight: 650;
}

.setup-panel {
  padding: 24px;
  display: grid;
  gap: 22px;
}

.panel-head {
  padding-bottom: 18px;
  display: flex;
  align-items: start;
  justify-content: space-between;
  gap: 16px;
  border-bottom: 1px solid var(--line);
}

.panel-head h2 {
  margin-top: 8px;
  color: var(--ink);
  font-size: 28px;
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

.field-block {
  display: grid;
  gap: 11px;
}

.field-block strong,
.resume-copy strong {
  color: var(--ink);
  font-size: 14px;
  font-weight: 950;
}

.role-strip,
.tech-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
}

.role-strip button,
.tech-grid button {
  min-height: 36px;
  border: 1px solid rgba(21, 23, 18, 0.13);
  border-radius: 8px;
  color: var(--ink-2);
  background: rgba(255, 255, 255, 0.5);
  cursor: pointer;
  font-size: 13px;
  font-weight: 850;
  transition: transform 0.22s ease, background 0.22s ease, color 0.22s ease, border-color 0.22s ease;
}

.role-strip button {
  padding: 0 15px;
}

.tech-grid button {
  padding: 0 12px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.role-strip button:hover,
.tech-grid button:hover {
  transform: translateY(-2px);
}

.role-strip button.active,
.tech-grid button.active {
  border-color: var(--ink);
  color: #ffffff;
  background: var(--ink);
  box-shadow: 4px 4px 0 var(--orange);
}

:deep(.el-input__wrapper),
:deep(.resume-select .el-select__wrapper) {
  min-height: 44px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.64);
  box-shadow: 0 0 0 1px rgba(21, 23, 18, 0.12) inset;
}

.resume-section {
  padding: 18px;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 18px;
  align-items: center;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.42);
}

.resume-copy {
  display: grid;
  gap: 7px;
}

.resume-copy p {
  color: var(--muted);
  font-size: 13px;
  line-height: 1.7;
  font-weight: 650;
}

.resume-actions {
  min-width: 330px;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
}

.resume-select {
  width: 190px;
}

:deep(.upload-btn.el-button) {
  min-height: 44px;
  border-radius: 8px;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.5);
  border-color: rgba(21, 23, 18, 0.14);
  font-weight: 900;
}

.resume-preview {
  padding: 18px;
  display: grid;
  gap: 16px;
  border: 1px solid rgba(14, 159, 143, 0.24);
  border-radius: 8px;
  background: rgba(216, 239, 228, 0.48);
}

.resume-preview strong {
  color: var(--ink);
  font-size: 15px;
  font-weight: 950;
}

.resume-preview p {
  margin-top: 7px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  color: var(--ink-2);
  font-size: 13px;
  line-height: 1.7;
  font-weight: 650;
}

.resume-preview dl {
  margin: 0;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
}

.resume-preview dl div {
  min-width: 0;
  padding: 10px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.58);
}

.resume-preview dt,
.resume-preview dd {
  margin: 0;
}

.resume-preview dt {
  color: var(--muted);
  font-size: 12px;
  font-weight: 850;
}

.resume-preview dd {
  margin-top: 5px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--ink);
  font-size: 13px;
  font-weight: 900;
}

.start-row {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}

.primary-action,
.secondary-action {
  min-height: 50px;
  padding: 0 22px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 950;
  text-decoration: none;
  cursor: pointer;
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.primary-action {
  border: 1px solid var(--ink);
  color: #ffffff;
  background: var(--ink);
  box-shadow: 6px 6px 0 var(--orange);
}

.secondary-action {
  border: 1px solid rgba(21, 23, 18, 0.16);
  color: var(--ink);
  background: rgba(255, 255, 255, 0.52);
}

.primary-action:hover,
.secondary-action:hover {
  transform: translateY(-2px);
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
}

@media (max-width: 1080px) {
  .create-hero,
  .setup-layout {
    grid-template-columns: 1fr;
  }

  .readiness-panel {
    position: static;
  }

  .interview-orb {
    max-width: 680px;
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

  .create-main {
    width: min(100% - 28px, 1180px);
    padding-top: 38px;
  }

  .hero-copy h1 {
    font-size: 42px;
  }

  .resume-section,
  .resume-preview dl,
  .signal-grid {
    grid-template-columns: 1fr;
  }

  .signal-grid article {
    border-right: none;
    border-bottom: 1px solid var(--line);
  }

  .signal-grid article:last-child {
    border-bottom: none;
  }

  .resume-actions {
    min-width: 0;
    align-items: stretch;
    flex-direction: column;
  }

  .resume-select {
    width: 100%;
  }

  .setup-panel,
  .readiness-panel {
    padding: 18px;
  }

  .panel-head,
  .start-row {
    align-items: stretch;
    flex-direction: column;
  }

  .primary-action,
  .secondary-action {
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


