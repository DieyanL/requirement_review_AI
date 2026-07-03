<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">教师工作台</h2>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="mb-20">
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/teacher/courses')">
          <div class="stat-label">教授课程</div>
          <div class="stat-value">{{ dashboardData.courseCount || 0 }}</div>
          <el-icon :size="40" color="#409eff"><Reading /></el-icon>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/teacher/review')">
          <div class="stat-label">待评阅作业</div>
          <div class="stat-value" style="color: #e6a23c">{{ dashboardData.pendingReviewCount || 0 }}</div>
          <el-icon :size="40" color="#e6a23c"><Clock /></el-icon>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card">
          <div class="stat-label">已评阅作业</div>
          <div class="stat-value" style="color: #67c23a">{{ dashboardData.reviewedCount || 0 }}</div>
          <el-icon :size="40" color="#67c23a"><Checked /></el-icon>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/teacher/group-review')">
          <div class="stat-label">待评分小组</div>
          <div class="stat-value" style="color: #f56c6c">{{ dashboardData.pendingGroupCount || 0 }}</div>
          <el-icon :size="40" color="#f56c6c"><Share /></el-icon>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <!-- 课程统计 -->
      <el-col :xs="24" :lg="14">
        <div class="card-container">
          <h3 class="mb-10">课程统计</h3>
          <el-table :data="dashboardData.courseStats || []" v-loading="loading" style="width: 100%">
            <el-table-column prop="courseName" label="课程名称" min-width="150" />
            <el-table-column prop="studentCount" label="学生人数" width="100" align="center" />
            <el-table-column prop="projectCount" label="项目数量" width="100" align="center" />
            <el-table-column prop="submissionCount" label="提交数量" width="100" align="center" />
            <el-table-column prop="reviewedCount" label="已评阅" width="80" align="center" />
            <el-table-column label="评阅率" width="100" align="center">
              <template #default="{ row }">
                <el-progress
                  :percentage="row.reviewRate || 0"
                  :color="row.reviewRate === 100 ? '#67c23a' : '#409eff'"
                  :stroke-width="8"
                />
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>

      <!-- 最近提交 -->
      <el-col :xs="24" :lg="10">
        <div class="card-container">
          <div class="flex-between mb-10">
            <h3>最近提交</h3>
            <el-button text type="primary" @click="$router.push('/teacher/review')">查看全部</el-button>
          </div>
          <div v-if="(dashboardData.recentSubmissions || []).length === 0" class="empty-state">
            <el-empty description="暂无提交" :image-size="80" />
          </div>
          <div v-else class="recent-list">
            <div
              v-for="item in dashboardData.recentSubmissions"
              :key="item.id"
              class="recent-item"
              @click="$router.push('/teacher/review')"
            >
              <div class="recent-info">
                <div class="recent-title">{{ item.projectName }}</div>
                <div class="recent-sub">{{ item.studentName }} | {{ item.courseName }}</div>
              </div>
              <div class="recent-time">{{ item.submitTime }}</div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Reading, Clock, Checked, Share } from '@element-plus/icons-vue'
import { getTeacherDashboardApi } from '@/api'

const loading = ref(false)

const dashboardData = reactive({
  courseCount: 0,
  pendingReviewCount: 0,
  reviewedCount: 0,
  pendingGroupCount: 0,
  courseStats: [],
  recentSubmissions: []
})

const fetchDashboard = async () => {
  loading.value = true
  try {
    const res = await getTeacherDashboardApi()
    Object.assign(dashboardData, res.data)
  } catch (error) {
    console.error('获取首页数据失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchDashboard()
})
</script>

<style scoped>
.recent-list {
  max-height: 350px;
  overflow-y: auto;
}

.recent-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
}

.recent-item:last-child {
  border-bottom: none;
}

.recent-item:hover {
  background: #f5f7fa;
  margin: 0 -20px;
  padding: 12px 20px;
}

.recent-title {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

.recent-sub {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.recent-time {
  font-size: 12px;
  color: #c0c4cc;
  white-space: nowrap;
}
</style>
