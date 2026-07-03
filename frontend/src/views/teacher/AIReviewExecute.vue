<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">AI 评阅执行</h2>
    </div>

    <!-- 顶部筛选 -->
    <div class="search-bar">
      <el-select v-model="filterCourseId" placeholder="选择课程" clearable style="width: 200px" @change="onFilterChange">
        <el-option
          v-for="course in courseOptions"
          :key="course.id"
          :label="course.courseName"
          :value="course.id"
        />
      </el-select>
      <el-select v-model="filterProjectId" placeholder="选择项目" clearable style="width: 200px" @change="fetchSubmissions">
        <el-option
          v-for="project in projectOptions"
          :key="project.id"
          :label="project.projectName"
          :value="project.id"
        />
      </el-select>
      <el-select
        v-model="filterConfigId"
        placeholder="选择AI评分配置"
        clearable
        style="width: 220px"
      >
        <el-option
          v-for="cfg in configOptions"
          :key="cfg.id"
          :label="cfg.name"
          :value="cfg.id"
        />
      </el-select>
      <el-button type="primary" class="ai-btn" :disabled="!selectedSubmissions.length" @click="batchReview">
        <el-icon><MagicStick /></el-icon>
        批量AI评阅 ({{ selectedSubmissions.length }})
      </el-button>
    </div>

    <el-row :gutter="20" class="review-main">
      <!-- 左侧：提交列表 -->
      <el-col :span="7">
        <div class="card-container submission-list-card">
          <div class="card-header">
            <span>待评阅提交</span>
            <span class="card-count">共 {{ submissions.length }} 条</span>
          </div>
          <div v-loading="submissionsLoading" class="submission-list-wrap">
            <template v-if="submissions.length > 0">
              <div
                v-for="item in submissions"
                :key="item.id"
                class="submission-item"
                :class="{ active: currentSubmission?.id === item.id }"
                @click="selectSubmission(item)"
              >
                <div class="submission-item-top">
                  <el-checkbox
                    :model-value="selectedIds.includes(item.id)"
                    @change="(val) => toggleSelect(item.id, val)"
                    @click.stop
                  />
                  <div class="submission-info">
                    <span class="student-name">{{ item.studentName }}</span>
                    <span class="project-name">{{ item.projectName }}</span>
                  </div>
                  <el-tag v-if="item.aiReviewed" type="success" size="small">已评阅</el-tag>
                </div>
                <div class="submission-item-bottom">
                  <span class="submission-time">{{ formatTime(item.submitTime) }}</span>
                  <span class="submission-course">{{ item.courseName }}</span>
                </div>
              </div>
            </template>
            <el-empty v-else description="暂无待评阅的提交" :image-size="100" />
          </div>
        </div>
      </el-col>

      <!-- 右侧 -->
      <el-col :span="17">
        <template v-if="currentSubmission">
          <!-- 文档预览区 -->
          <div class="card-container preview-card">
            <div class="card-header">
              <span>文档预览</span>
              <span class="submission-title">{{ currentSubmission.projectName }} - {{ currentSubmission.studentName }}</span>
            </div>
            <div class="preview-area">
              <iframe
                v-if="currentSubmission.fileUrl"
                :src="currentSubmission.fileUrl"
                class="preview-iframe"
                frameborder="0"
              />
              <div v-else class="preview-placeholder">
                <el-icon :size="48" color="#c0c4cc"><Document /></el-icon>
                <p>暂无文档预览</p>
              </div>
            </div>
          </div>

          <!-- AI评分配置选择 -->
          <div class="card-container action-card">
            <div class="card-header">
              <span>AI 评阅操作</span>
            </div>
            <div class="action-bar">
              <el-select
                v-model="selectedConfigId"
                placeholder="选择AI评分配置方案"
                style="width: 280px"
                @change="onConfigSelect"
              >
                <el-option
                  v-for="cfg in configOptions"
                  :key="cfg.id"
                  :label="`${cfg.name} (${cfg.totalScore}分)`"
                  :value="cfg.id"
                />
              </el-select>
              <el-button
                type="primary"
                class="ai-btn"
                :loading="reviewExecuting"
                :disabled="!selectedConfigId"
                @click="executeReview"
              >
                <el-icon><MagicStick /></el-icon>
                执行AI评阅
              </el-button>
              <el-button
                v-if="reviewResult"
                :loading="reviewExecuting"
                @click="executeReview"
              >
                <el-icon><Refresh /></el-icon>
                重新评阅
              </el-button>
            </div>
          </div>

          <!-- 评阅结果展示 -->
          <div v-if="reviewResult" class="card-container result-card">
            <!-- 总分 -->
            <div class="result-header">
              <div class="total-score-section">
                <span class="total-label">AI 评分总分</span>
                <div class="total-score" :class="scoreColorClass">
                  {{ reviewResult.totalScore }}
                  <span class="total-suffix">/ {{ reviewResult.maxScore || 100 }}</span>
                </div>
              </div>
              <div class="result-actions">
                <el-button
                  v-if="!reviewResult.adopted"
                  type="success"
                  :loading="adopting"
                  @click="adoptReview"
                >
                  <el-icon><Check /></el-icon>
                  采纳此评分
                </el-button>
                <el-tag v-else type="success" size="large">已采纳为教师评分</el-tag>
              </div>
            </div>

            <!-- 评分点明细 -->
            <div class="detail-section">
              <h4 class="section-title">评分点明细</h4>
              <el-table :data="reviewResult.items" style="width: 100%" stripe>
                <el-table-column prop="name" label="评分点" min-width="140" />
                <el-table-column label="满分" width="80" align="center">
                  <template #default="{ row }">{{ row.maxScore }}</template>
                </el-table-column>
                <el-table-column label="得分" width="80" align="center">
                  <template #default="{ row }">
                    <span :style="{ color: row.score >= row.maxScore * 0.6 ? '#67c23a' : '#f56c6c', fontWeight: 'bold' }">
                      {{ row.score }}
                    </span>
                  </template>
                </el-table-column>
                <el-table-column label="权重" width="80" align="center">
                  <template #default="{ row }">{{ row.weight }}%</template>
                </el-table-column>
                <el-table-column label="加权得分" width="100" align="center">
                  <template #default="{ row }">
                    <el-tag type="primary" size="small">{{ (row.score * row.weight / 100).toFixed(1) }}</el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="匹配关键词" min-width="140">
                  <template #default="{ row }">
                    <el-tag
                      v-for="(tag, idx) in (row.matchedKeywords || [])"
                      :key="idx"
                      size="small"
                      class="mr-5"
                    >{{ tag }}</el-tag>
                    <span v-if="!row.matchedKeywords || row.matchedKeywords.length === 0" class="text-muted">-</span>
                  </template>
                </el-table-column>
                <el-table-column label="AI评语" min-width="160">
                  <template #default="{ row }">
                    <div class="ai-comment-cell">{{ row.comment || '-' }}</div>
                  </template>
                </el-table-column>
              </el-table>
            </div>

            <!-- AI综合评语 -->
            <div class="comment-section">
              <h4 class="section-title">AI 综合评语</h4>
              <div class="ai-overall-comment">
                <el-icon :size="18" color="#6c5ce7" class="comment-icon"><ChatDotRound /></el-icon>
                <p>{{ reviewResult.overallComment || '暂无综合评语' }}</p>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <div v-if="!reviewResult && !reviewExecuting" class="card-container empty-result-card">
            <el-empty description="选择提交和AI评分配置后，点击「执行AI评阅」查看结果" :image-size="120" />
          </div>
        </template>

        <!-- 未选择提交 -->
        <div v-else class="card-container empty-state-card">
          <el-empty description="请在左侧选择一个待评阅的提交" :image-size="120" />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { MagicStick, Refresh, Check, Document, ChatDotRound } from '@element-plus/icons-vue'
import {
  getTeacherCoursesApi, getCourseProjectsApi,
  getPendingReviewsApi,
  getAIReviewConfigsApi,
  executeAIReviewApi, batchExecuteAIReviewApi, getAIReviewResultApi,
  adoptAIReviewApi
} from '@/api'

// 筛选
const filterCourseId = ref('')
const filterProjectId = ref('')
const filterConfigId = ref('')
const selectedConfigId = ref('')
const courseOptions = ref([])
const projectOptions = ref([])
const configOptions = ref([])

// 提交列表
const submissionsLoading = ref(false)
const submissions = ref([])
const currentSubmission = ref(null)
const selectedIds = ref([])
const selectedSubmissions = computed(() => submissions.value.filter(s => selectedIds.value.includes(s.id)))

// 评阅
const reviewExecuting = ref(false)
const reviewResult = ref(null)
const adopting = ref(false)

// 分数颜色
const scoreColorClass = computed(() => {
  if (!reviewResult.value) return ''
  const score = reviewResult.value.totalScore
  if (score >= 80) return 'score-green'
  if (score >= 60) return 'score-yellow'
  return 'score-red'
})

const formatTime = (time) => {
  if (!time) return '-'
  const d = new Date(time)
  const pad = n => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

// 获取课程
const fetchCourses = async () => {
  try {
    const res = await getTeacherCoursesApi({ size: 100 })
    courseOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取课程列表失败:', error)
  }
}

// 获取项目
const fetchProjects = async (courseId) => {
  if (!courseId) {
    projectOptions.value = []
    return
  }
  try {
    const res = await getCourseProjectsApi(courseId)
    projectOptions.value = res.data.projects || []
  } catch (error) {
    console.error('获取项目列表失败:', error)
  }
}

// 获取评分配置
const fetchConfigs = async () => {
  try {
    const params = { enabled: true }
    if (filterCourseId.value) params.courseId = filterCourseId.value
    const res = await getAIReviewConfigsApi(params)
    configOptions.value = res.data.records || res.data || []
  } catch (error) {
    console.error('获取评分配置失败:', error)
  }
}

// 获取提交列表
const fetchSubmissions = async () => {
  submissionsLoading.value = true
  try {
    const params = {}
    if (filterCourseId.value) params.courseId = filterCourseId.value
    if (filterProjectId.value) params.projectId = filterProjectId.value
    const res = await getPendingReviewsApi({ ...params, size: 200 })
    submissions.value = res.data.records || []
  } catch (error) {
    console.error('获取提交列表失败:', error)
    ElMessage.error('获取提交列表失败')
  } finally {
    submissionsLoading.value = false
  }
}

// 筛选变化
const onFilterChange = () => {
  filterProjectId.value = ''
  selectedConfigId.value = ''
  fetchProjects(filterCourseId.value)
  fetchSubmissions()
  fetchConfigs()
}

// 选择提交
const selectSubmission = (item) => {
  currentSubmission.value = item
  reviewResult.value = null
  // 如果已有AI评阅结果，尝试加载
  if (item.aiReviewed) {
    loadReviewResult(item.id)
  }
}

// 加载已有评阅结果
const loadReviewResult = async (submissionId) => {
  try {
    const res = await getAIReviewResultApi(submissionId)
    reviewResult.value = res.data
    if (res.data?.configId) {
      selectedConfigId.value = res.data.configId
    }
  } catch (error) {
    console.error('获取评阅结果失败:', error)
  }
}

// 切换选择
const toggleSelect = (id, val) => {
  if (val) {
    selectedIds.value.push(id)
  } else {
    selectedIds.value = selectedIds.value.filter(i => i !== id)
  }
}

// 执行评阅
const executeReview = async () => {
  if (!currentSubmission.value) {
    ElMessage.warning('请先选择提交')
    return
  }
  if (!selectedConfigId.value) {
    ElMessage.warning('请先选择AI评分配置方案')
    return
  }

  reviewExecuting.value = true
  reviewResult.value = null
  try {
    const res = await executeAIReviewApi(currentSubmission.value.id, {
      configId: selectedConfigId.value
    })
    reviewResult.value = res.data
    // 更新提交状态
    currentSubmission.value.aiReviewed = true
    const idx = submissions.value.findIndex(s => s.id === currentSubmission.value.id)
    if (idx >= 0) submissions.value[idx].aiReviewed = true
    ElMessage.success('AI评阅完成')
  } catch (error) {
    ElMessage.error(error.message || 'AI评阅失败')
  } finally {
    reviewExecuting.value = false
  }
}

// 批量评阅
const batchReview = async () => {
  if (selectedSubmissions.value.length === 0) {
    ElMessage.warning('请先选择要评阅的提交')
    return
  }
  if (!selectedConfigId.value) {
    ElMessage.warning('请先选择AI评分配置方案')
    return
  }

  ElMessageBox.confirm(
    `确定要对选中的 ${selectedSubmissions.value.length} 条提交执行批量AI评阅吗？`,
    '批量评阅确认',
    { confirmButtonText: '确定', cancelButtonText: '取消', type: 'info' }
  ).then(async () => {
    reviewExecuting.value = true
    try {
      await batchExecuteAIReviewApi({
        submissionIds: selectedIds.value,
        configId: selectedConfigId.value
      })
      ElMessage.success(`批量AI评阅完成，共处理 ${selectedIds.value.length} 条提交`)
      selectedIds.value = []
      fetchSubmissions()
    } catch (error) {
      ElMessage.error(error.message || '批量评阅失败')
    } finally {
      reviewExecuting.value = false
    }
  }).catch(() => {})
}

// 采纳评分
const adoptReview = async () => {
  if (!reviewResult.value) return

  ElMessageBox.confirm(
    '确定要采纳此AI评分吗？采纳后将转为教师评分并记录到学生成绩中。',
    '确认采纳',
    { confirmButtonText: '确定采纳', cancelButtonText: '取消', type: 'info' }
  ).then(async () => {
    adopting.value = true
    try {
      await adoptAIReviewApi(reviewResult.value.id)
      reviewResult.value.adopted = true
      ElMessage.success('AI评分已采纳为教师评分')
    } catch (error) {
      ElMessage.error(error.message || '采纳失败')
    } finally {
      adopting.value = false
    }
  }).catch(() => {})
}

const onConfigSelect = () => {
  // 配置切换时不清除已有结果，等用户点击执行
}

// 监听课程变化
watch(filterCourseId, (newVal) => {
  if (newVal) fetchProjects(newVal)
})

onMounted(() => {
  fetchCourses()
  fetchConfigs()
  fetchSubmissions()
})
</script>

<style scoped>
.review-main {
  margin-top: 15px;
}

.submission-list-card,
.preview-card,
.action-card,
.result-card,
.empty-result-card,
.empty-state-card {
  margin-bottom: 15px;
}

.submission-list-card {
  height: calc(100vh - 190px);
  display: flex;
  flex-direction: column;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
  margin-bottom: 12px;
  font-weight: 600;
  font-size: 14px;
  color: #303133;
}

.card-count {
  font-size: 12px;
  color: #909399;
  font-weight: normal;
}

.submission-title {
  font-size: 12px;
  color: #909399;
  font-weight: normal;
  max-width: 400px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.submission-list-wrap {
  flex: 1;
  overflow-y: auto;
}

.submission-item {
  padding: 12px 14px;
  margin-bottom: 8px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.submission-item:hover {
  border-color: #a29bfe;
  box-shadow: 0 2px 8px rgba(108, 92, 231, 0.1);
}

.submission-item.active {
  border-color: #6c5ce7;
  background-color: #f8f7ff;
}

.submission-item-top {
  display: flex;
  align-items: center;
  gap: 10px;
}

.submission-info {
  flex: 1;
  min-width: 0;
}

.student-name {
  display: block;
  font-weight: 600;
  font-size: 13px;
  color: #303133;
}

.project-name {
  display: block;
  font-size: 12px;
  color: #909399;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.submission-item-bottom {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px dashed #ebeef5;
}

.submission-time {
  font-size: 11px;
  color: #c0c4cc;
}

.submission-course {
  font-size: 11px;
  color: #909399;
}

/* 预览区 */
.preview-card {
  height: 320px;
  display: flex;
  flex-direction: column;
}

.preview-area {
  flex: 1;
  overflow: hidden;
  border: 1px solid #ebeef5;
  border-radius: 6px;
}

.preview-iframe {
  width: 100%;
  height: 100%;
  border: none;
}

.preview-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #c0c4cc;
}

.preview-placeholder p {
  margin-top: 10px;
  font-size: 14px;
}

/* 操作区 */
.action-card {
  padding-bottom: 15px;
}

.action-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-top: 5px;
}

/* 结果区 */
.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 0;
  border-bottom: 1px solid #ebeef5;
  margin-bottom: 20px;
}

.total-score-section {
  display: flex;
  align-items: baseline;
  gap: 15px;
}

.total-label {
  font-size: 16px;
  color: #606266;
}

.total-score {
  font-size: 56px;
  font-weight: 800;
  line-height: 1;
}

.total-suffix {
  font-size: 18px;
  font-weight: 400;
  color: #909399;
}

.score-green {
  color: #67c23a;
}

.score-yellow {
  color: #e6a23c;
}

.score-red {
  color: #f56c6c;
}

.result-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.detail-section {
  margin-bottom: 20px;
}

.section-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px 0;
  padding-left: 10px;
  border-left: 3px solid #6c5ce7;
}

.ai-comment-cell {
  font-size: 12px;
  color: #606266;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.comment-section {
  margin-top: 20px;
}

.ai-overall-comment {
  display: flex;
  gap: 12px;
  padding: 16px 20px;
  background: linear-gradient(135deg, #f8f7ff 0%, #f0efff 100%);
  border: 1px solid #e8e5ff;
  border-radius: 8px;
  line-height: 1.8;
  color: #303133;
  font-size: 14px;
}

.comment-icon {
  flex-shrink: 0;
  margin-top: 2px;
}

.ai-overall-comment p {
  margin: 0;
}

.text-muted {
  color: #c0c4cc;
}

.mr-5 {
  margin-right: 5px;
}

/* AI主题紫色系 */
.ai-btn {
  background-color: #6c5ce7 !important;
  border-color: #6c5ce7 !important;
}

.ai-btn:hover {
  background-color: #5a4bd1 !important;
  border-color: #5a4bd1 !important;
}

:deep(.el-button--primary) {
  --el-button-bg-color: #6c5ce7;
  --el-button-border-color: #6c5ce7;
  --el-button-hover-bg-color: #5a4bd1;
  --el-button-hover-border-color: #5a4bd1;
}

:deep(.el-tag--primary) {
  background-color: rgba(108, 92, 231, 0.1);
  border-color: rgba(108, 92, 231, 0.3);
  color: #6c5ce7;
}
</style>
