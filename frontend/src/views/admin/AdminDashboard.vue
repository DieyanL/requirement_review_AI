<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">管理员工作台</h2>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="mb-20">
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/admin/users')">
          <div class="stat-label">学生总数</div>
          <div class="stat-value">{{ dashboardData.studentCount || 0 }}</div>
          <el-icon :size="40" color="#409eff"><User /></el-icon>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/admin/users')">
          <div class="stat-label">教师总数</div>
          <div class="stat-value" style="color: #e6a23c">{{ dashboardData.teacherCount || 0 }}</div>
          <el-icon :size="40" color="#e6a23c"><School /></el-icon>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/admin/courses')">
          <div class="stat-label">课程总数</div>
          <div class="stat-value" style="color: #67c23a">{{ dashboardData.courseCount || 0 }}</div>
          <el-icon :size="40" color="#67c23a"><Notebook /></el-icon>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="6">
        <div class="stat-card" @click="$router.push('/admin/semesters')">
          <div class="stat-label">学期数</div>
          <div class="stat-value" style="color: #f56c6c">{{ dashboardData.semesterCount || 0 }}</div>
          <el-icon :size="40" color="#f56c6c"><Calendar /></el-icon>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <!-- 系统概况 -->
      <el-col :xs="24" :lg="12">
        <div class="card-container">
          <h3 class="mb-10">系统概况</h3>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="系统版本">v1.0.0</el-descriptions-item>
            <el-descriptions-item label="当前学期">{{ dashboardData.currentSemester || '-' }}</el-descriptions-item>
            <el-descriptions-item label="注册学生数">{{ dashboardData.studentCount || 0 }}</el-descriptions-item>
            <el-descriptions-item label="注册教师数">{{ dashboardData.teacherCount || 0 }}</el-descriptions-item>
            <el-descriptions-item label="总课程数">{{ dashboardData.courseCount || 0 }}</el-descriptions-item>
            <el-descriptions-item label="总提交数">{{ dashboardData.totalSubmissions || 0 }}</el-descriptions-item>
            <el-descriptions-item label="评阅完成率">
              <el-progress
                :percentage="dashboardData.reviewRate || 0"
                :color="'#67c23a'"
                :stroke-width="12"
                style="width: 200px"
              />
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </el-col>

      <!-- 快捷操作 -->
      <el-col :xs="24" :lg="12">
        <div class="card-container">
          <h3 class="mb-10">快捷操作</h3>
          <el-row :gutter="15">
            <el-col :span="12" class="mb-20">
              <el-card shadow="hover" @click="$router.push('/admin/users')">
                <div style="text-align: center; padding: 20px">
                  <el-icon :size="40" color="#409eff"><UserFilled /></el-icon>
                  <div class="mt-10" style="font-size: 16px; font-weight: 500">用户管理</div>
                  <div style="font-size: 12px; color: #909399; margin-top: 5px">管理学生和教师账号</div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="12" class="mb-20">
              <el-card shadow="hover" @click="$router.push('/admin/semesters')">
                <div style="text-align: center; padding: 20px">
                  <el-icon :size="40" color="#e6a23c"><Calendar /></el-icon>
                  <div class="mt-10" style="font-size: 16px; font-weight: 500">学期管理</div>
                  <div style="font-size: 12px; color: #909399; margin-top: 5px">创建和管理学期</div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card shadow="hover" @click="$router.push('/admin/courses')">
                <div style="text-align: center; padding: 20px">
                  <el-icon :size="40" color="#67c23a"><Notebook /></el-icon>
                  <div class="mt-10" style="font-size: 16px; font-weight: 500">课程管理</div>
                  <div style="font-size: 12px; color: #909399; margin-top: 5px">管理课程和分配教师</div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card shadow="hover" @click="handleSystemConfig">
                <div style="text-align: center; padding: 20px">
                  <el-icon :size="40" color="#f56c6c"><Setting /></el-icon>
                  <div class="mt-10" style="font-size: 16px; font-weight: 500">系统设置</div>
                  <div style="font-size: 12px; color: #909399; margin-top: 5px">系统参数配置</div>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { User, School, Notebook, Calendar, UserFilled, Setting } from '@element-plus/icons-vue'
import { getAdminDashboardApi } from '@/api'

const dashboardData = reactive({
  studentCount: 0,
  teacherCount: 0,
  courseCount: 0,
  semesterCount: 0,
  currentSemester: '',
  totalSubmissions: 0,
  reviewRate: 0
})

const fetchDashboard = async () => {
  try {
    const res = await getAdminDashboardApi()
    Object.assign(dashboardData, res.data)
  } catch (error) {
    console.error('获取首页数据失败:', error)
  }
}

const handleSystemConfig = () => {
  ElMessage.info('系统设置功能开发中')
}

onMounted(() => {
  fetchDashboard()
})
</script>

<style scoped>
</style>
