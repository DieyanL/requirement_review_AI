<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">欢迎回来，{{ userStore.realName }}</h2>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="mb-20">
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/courses')">
          <div class="stat-label">我的课程</div>
          <div class="stat-value">{{ dashboardData.courseCount || 0 }}</div>
          <el-icon :size="40" color="#409eff"><Reading /></el-icon>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/my-submissions')">
          <div class="stat-label">待提交作业</div>
          <div class="stat-value" style="color: #e6a23c">{{ dashboardData.pendingCount || 0 }}</div>
          <el-icon :size="40" color="#e6a23c"><Clock /></el-icon>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/my-scores')">
          <div class="stat-label">已评阅作业</div>
          <div class="stat-value" style="color: #67c23a">{{ dashboardData.reviewedCount || 0 }}</div>
          <el-icon :size="40" color="#67c23a"><Checked /></el-icon>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/notifications')">
          <div class="stat-label">未读通知</div>
          <div class="stat-value" style="color: #f56c6c">{{ dashboardData.unreadNotices || 0 }}</div>
          <el-icon :size="40" color="#f56c6c"><Bell /></el-icon>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <!-- 我的课程 -->
      <el-col :xs="24" :lg="14">
        <div class="card-container">
          <div class="flex-between mb-10">
            <h3>我的课程</h3>
            <el-button text type="primary" @click="$router.push('/courses')">查看全部</el-button>
          </div>
          <el-table :data="dashboardData.courses || []" style="width: 100%" v-loading="loading">
            <el-table-column prop="courseName" label="课程名称" min-width="150" />
            <el-table-column prop="teacherName" label="授课教师" width="100" />
            <el-table-column prop="semester" label="学期" width="120" />
            <el-table-column prop="projectCount" label="项目数" width="80" align="center" />
            <el-table-column label="操作" width="100" align="center">
              <template #default="{ row }">
                <el-button text type="primary" size="small" @click="enterCourse(row)">进入</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>

      <!-- 最新通知 -->
      <el-col :xs="24" :lg="10">
        <div class="card-container">
          <div class="flex-between mb-10">
            <h3>最新通知</h3>
            <el-button text type="primary" @click="$router.push('/notifications')">查看全部</el-button>
          </div>
          <div v-if="(dashboardData.notices || []).length === 0" class="empty-state">
            <el-empty description="暂无通知" :image-size="80" />
          </div>
          <div v-else class="notice-list">
            <div
              v-for="notice in dashboardData.notices"
              :key="notice.id"
              class="notice-item"
              @click="$router.push('/notifications')"
            >
              <div class="notice-dot" :class="{ unread: !notice.read }"></div>
              <div class="notice-content">
                <div class="notice-title text-ellipsis">{{ notice.title }}</div>
                <div class="notice-time">{{ notice.createTime }}</div>
              </div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 待提交作业提醒 -->
    <el-row :gutter="20" class="mt-20">
      <el-col :span="24">
        <div class="card-container">
          <h3 class="mb-10">待提交作业</h3>
          <el-table :data="dashboardData.pendingAssignments || []" style="width: 100%" v-loading="loading">
            <el-table-column prop="projectName" label="项目名称" min-width="150" />
            <el-table-column prop="courseName" label="所属课程" min-width="150" />
            <el-table-column prop="deadline" label="截止日期" width="160" />
            <el-table-column label="剩余天数" width="100" align="center">
              <template #default="{ row }">
                <el-tag :type="row.remainingDays <= 3 ? 'danger' : 'warning'" size="small">
                  {{ row.remainingDays > 0 ? `剩余${row.remainingDays}天` : '已截止' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120" align="center">
              <template #default="{ row }">
                <el-button type="primary" size="small" @click="$router.push('/submit')">去提交</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { Reading, Clock, Checked, Bell } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { getStudentDashboardApi } from '@/api'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)

const dashboardData = reactive({
  courseCount: 0,
  pendingCount: 0,
  reviewedCount: 0,
  unreadNotices: 0,
  courses: [],
  notices: [],
  pendingAssignments: []
})

const fetchDashboard = async () => {
  loading.value = true
  try {
    const res = await getStudentDashboardApi()
    Object.assign(dashboardData, res.data)
  } catch (error) {
    console.error('获取首页数据失败:', error)
  } finally {
    loading.value = false
  }
}

const enterCourse = (row) => {
  router.push(`/courses/${row.id}/projects`)
}

onMounted(() => {
  fetchDashboard()
})
</script>

<style scoped>
.notice-list {
  max-height: 320px;
  overflow-y: auto;
}

.notice-item {
  display: flex;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
}

.notice-item:last-child {
  border-bottom: none;
}

.notice-item:hover {
  background: #f5f7fa;
  margin: 0 -20px;
  padding: 12px 20px;
}

.notice-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: 10px;
  flex-shrink: 0;
}

.notice-dot.unread {
  background: #f56c6c;
}

.notice-content {
  flex: 1;
  min-width: 0;
}

.notice-title {
  font-size: 14px;
  color: #303133;
}

.notice-time {
  font-size: 12px;
  color: #c0c4cc;
  margin-top: 4px;
}

.empty-state {
  padding: 20px 0;
}
</style>
