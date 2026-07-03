<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">AI 评阅结果</h2>
    </div>

    <div v-loading="loading" class="result-container">
      <template v-if="result">
        <!-- 顶部总分 -->
        <div class="result-header">
          <div class="total-score-section">
            <div class="total-label">AI 评分总分</div>
            <div class="total-score" :class="scoreColorClass">
              {{ result.totalScore }}
              <span class="total-suffix">/ {{ result.maxScore || 100 }}</span>
            </div>
          </div>
          <div class="result-meta">
            <div class="meta-item">
              <span class="meta-label">项目：</span>
              <span>{{ result.projectName }}</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">课程：</span>
              <span>{{ result.courseName }}</span>
            </div>
            <div class="meta-item">
              <span class="meta-label">评分配置：</span>
              <span>{{ result.configName }}</span>
            </div>
          </div>
          <div class="adopt-status">
            <el-tag v-if="result.adopted" type="success" size="large" effect="dark">
              <el-icon><Check /></el-icon>
              教师已采纳
            </el-tag>
            <el-tag v-else type="info" size="large">
              <el-icon><Clock /></el-icon>
              等待教师审核
            </el-tag>
          </div>
        </div>

        <!-- 评分点明细 -->
        <div class="card-container detail-card">
          <h4 class="section-title">评分点明细</h4>
          <el-table :data="result.items" style="width: 100%" stripe>
            <el-table-column prop="name" label="评分点" min-width="160" />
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
            <el-table-column label="AI评语" min-width="200">
              <template #default="{ row }">
                <div class="ai-comment-cell">{{ row.comment || '-' }}</div>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 得分分布图 -->
        <div class="card-container chart-card">
          <h4 class="section-title">得分分布</h4>
          <div class="score-bars">
            <div
              v-for="item in result.items"
              :key="item.id"
              class="score-bar-item"
            >
              <div class="bar-label">
                <span class="bar-name">{{ item.name }}</span>
                <span class="bar-score">{{ item.score }}/{{ item.maxScore }}</span>
              </div>
              <el-progress
                :percentage="getPercentage(item)"
                :color="getBarColor(item)"
                :stroke-width="14"
              />
            </div>
          </div>
        </div>

        <!-- AI综合评语 -->
        <div class="card-container comment-card">
          <h4 class="section-title">AI 综合评语</h4>
          <div class="ai-overall-comment">
            <el-icon :size="20" color="#6c5ce7" class="comment-icon"><ChatDotRound /></el-icon>
            <div class="comment-content">
              <p>{{ result.overallComment || '暂无综合评语' }}</p>
            </div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="result-footer">
          <el-button @click="$router.back()">
            <el-icon><ArrowLeft /></el-icon>
            返回
          </el-button>
        </div>
      </template>

      <!-- 空状态 -->
      <div v-else-if="!loading" class="empty-state">
        <el-empty description="暂无AI评阅结果" :image-size="120">
          <template v-if="!submissionId">
            <p class="empty-hint">请从提交记录中选择一条查看AI评阅结果</p>
          </template>
        </el-empty>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Check, Clock, ChatDotRound, ArrowLeft } from '@element-plus/icons-vue'
import { getAIReviewResultApi } from '@/api'

const route = useRoute()

const submissionId = computed(() => route.query.submissionId)

const loading = ref(false)
const result = ref(null)

const scoreColorClass = computed(() => {
  if (!result.value) return ''
  const score = result.value.totalScore
  if (score >= 80) return 'score-green'
  if (score >= 60) return 'score-yellow'
  return 'score-red'
})

const getPercentage = (item) => {
  if (!item.maxScore) return 0
  return Math.round((item.score / item.maxScore) * 100)
}

const getBarColor = (item) => {
  const pct = getPercentage(item)
  if (pct >= 80) return '#67c23a'
  if (pct >= 60) return '#e6a23c'
  return '#f56c6c'
}

const fetchResult = async () => {
  if (!submissionId.value) return

  loading.value = true
  try {
    const res = await getAIReviewResultApi(submissionId.value)
    result.value = res.data
  } catch (error) {
    ElMessage.error(error.message || '获取评阅结果失败')
    result.value = null
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchResult()
})
</script>

<style scoped>
.result-container {
  max-width: 1000px;
  margin: 0 auto;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 30px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;
}

.total-score-section {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.total-label {
  font-size: 16px;
  color: #909399;
  margin-bottom: 8px;
}

.total-score {
  font-size: 64px;
  font-weight: 800;
  line-height: 1;
}

.total-suffix {
  font-size: 20px;
  font-weight: 400;
  color: #c0c4cc;
}

.score-green { color: #67c23a; }
.score-yellow { color: #e6a23c; }
.score-red { color: #f56c6c; }

.result-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 0 30px;
}

.meta-item {
  font-size: 14px;
  color: #606266;
}

.meta-label {
  color: #909399;
}

.adopt-status {
  display: flex;
  align-items: center;
}

.card-container {
  padding: 20px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;
}

.section-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 16px 0;
  padding-left: 10px;
  border-left: 3px solid #6c5ce7;
}

.ai-comment-cell {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
}

/* 得分柱状图 */
.score-bars {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.score-bar-item {
  padding: 0 10px;
}

.bar-label {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
  font-size: 13px;
}

.bar-name {
  color: #303133;
}

.bar-score {
  color: #909399;
}

/* AI综合评语 */
.ai-overall-comment {
  display: flex;
  gap: 14px;
  padding: 20px 24px;
  background: linear-gradient(135deg, #f8f7ff 0%, #f0efff 100%);
  border: 1px solid #e8e5ff;
  border-radius: 10px;
  line-height: 1.9;
  color: #303133;
  font-size: 14px;
}

.comment-icon {
  flex-shrink: 0;
  margin-top: 3px;
}

.comment-content p {
  margin: 0;
}

.result-footer {
  text-align: center;
  padding: 20px 0;
}

.empty-state {
  padding: 60px 0;
}

.empty-hint {
  color: #909399;
  font-size: 14px;
  margin-top: 10px;
}

.text-muted {
  color: #c0c4cc;
}

.mr-5 {
  margin-right: 5px;
}

/* AI主题紫色系 */
:deep(.el-tag--primary) {
  background-color: rgba(108, 92, 231, 0.1);
  border-color: rgba(108, 92, 231, 0.3);
  color: #6c5ce7;
}
</style>
