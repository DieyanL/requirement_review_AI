<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">项目统计分析</h2>
    </div>

    <!-- 筛选 -->
    <div class="search-bar">
      <el-select v-model="searchForm.courseId" placeholder="选择课程" style="width: 240px" @change="fetchStats">
        <el-option
          v-for="course in courseOptions"
          :key="course.id"
          :label="course.courseName"
          :value="course.id"
        />
      </el-select>
      <el-button type="primary" @click="fetchStats">查询</el-button>
    </div>

    <div v-if="!searchForm.courseId" class="card-container flex-center" style="min-height: 300px">
      <el-empty description="请选择课程查看统计数据" :image-size="120" />
    </div>

    <template v-else>
      <!-- 总览统计 -->
      <el-row :gutter="20" class="mb-20">
        <el-col :xs="24" :sm="8">
          <div class="stat-card" style="text-align: center">
            <div class="stat-label">项目总数</div>
            <div class="stat-value">{{ stats.projectCount || 0 }}</div>
          </div>
        </el-col>
        <el-col :xs="24" :sm="8">
          <div class="stat-card" style="text-align: center">
            <div class="stat-label">功能点总数</div>
            <div class="stat-value" style="color: #e6a23c">{{ stats.featurePointCount || 0 }}</div>
          </div>
        </el-col>
        <el-col :xs="24" :sm="8">
          <div class="stat-card" style="text-align: center">
            <div class="stat-label">创新点总数</div>
            <div class="stat-value" style="color: #67c23a">{{ stats.innovationCount || 0 }}</div>
          </div>
        </el-col>
      </el-row>

      <!-- 项目-功能点-创新点表格 -->
      <div class="card-container mb-20">
        <h3 class="mb-10">项目详情统计</h3>
        <el-table :data="stats.projectDetails || []" v-loading="loading" style="width: 100%" row-key="id">
          <el-table-column type="expand">
            <template #default="{ row }">
              <div style="padding: 20px">
                <el-row :gutter="20">
                  <!-- 功能点列表 -->
                  <el-col :span="12">
                    <h4 class="mb-10">功能点列表</h4>
                    <el-table :data="row.featurePoints || []" size="small" border>
                      <el-table-column prop="name" label="功能点名称" />
                      <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
                      <el-table-column prop="type" label="类型" width="80">
                        <template #default="{ row: fp }">
                          <el-tag size="small">{{ fp.type }}</el-tag>
                        </template>
                      </el-table-column>
                    </el-table>
                  </el-col>

                  <!-- 创新点列表 -->
                  <el-col :span="12">
                    <h4 class="mb-10">创新点列表</h4>
                    <el-table :data="row.innovations || []" size="small" border>
                      <el-table-column prop="name" label="创新点名称" />
                      <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
                      <el-table-column prop="level" label="级别" width="80">
                        <template #default="{ row: inn }">
                          <el-tag v-if="inn.level === 'high'" type="danger" size="small">高级</el-tag>
                          <el-tag v-else-if="inn.level === 'medium'" type="warning" size="small">中级</el-tag>
                          <el-tag v-else type="info" size="small">普通</el-tag>
                        </template>
                      </el-table-column>
                    </el-table>
                  </el-col>
                </el-row>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="projectName" label="项目名称" min-width="180" />
          <el-table-column prop="groupName" label="所属小组" width="120" />
          <el-table-column prop="featurePointCount" label="功能点数" width="100" align="center">
            <template #default="{ row }">
              <el-tag type="warning">{{ row.featurePointCount || 0 }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="innovationCount" label="创新点数" width="100" align="center">
            <template #default="{ row }">
              <el-tag type="success">{{ row.innovationCount || 0 }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="score" label="项目成绩" width="100" align="center">
            <template #default="{ row }">
              <span :style="{ fontWeight: 'bold', color: row.score >= 60 ? '#67c23a' : '#f56c6c' }">
                {{ row.score ?? '-' }}
              </span>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 功能点分布图表区域 -->
      <el-row :gutter="20">
        <el-col :span="12">
          <div class="card-container">
            <h3 class="mb-10">功能点类型分布</h3>
            <div class="chart-placeholder flex-center" style="height: 300px">
              <div v-if="(stats.featureTypeDistribution || []).length > 0">
                <div v-for="item in stats.featureTypeDistribution" :key="item.type" class="distribution-item">
                  <span class="distribution-label">{{ item.type }}</span>
                  <el-progress
                    :percentage="item.percentage"
                    :color="getProgressColor(item.percentage)"
                    :stroke-width="16"
                    style="width: 300px"
                  >
                    <span>{{ item.count }}个</span>
                  </el-progress>
                </div>
              </div>
              <el-empty v-else description="暂无数据" :image-size="80" />
            </div>
          </div>
        </el-col>

        <el-col :span="12">
          <div class="card-container">
            <h3 class="mb-10">创新点级别分布</h3>
            <div class="chart-placeholder flex-center" style="height: 300px">
              <div v-if="(stats.innovationLevelDistribution || []).length > 0">
                <div v-for="item in stats.innovationLevelDistribution" :key="item.level" class="distribution-item">
                  <span class="distribution-label">
                    <el-tag v-if="item.level === 'high'" type="danger" size="small">高级</el-tag>
                    <el-tag v-else-if="item.level === 'medium'" type="warning" size="small">中级</el-tag>
                    <el-tag v-else type="info" size="small">普通</el-tag>
                  </span>
                  <el-progress
                    :percentage="item.percentage"
                    :color="item.level === 'high' ? '#f56c6c' : item.level === 'medium' ? '#e6a23c' : '#909399'"
                    :stroke-width="16"
                    style="width: 300px"
                  >
                    <span>{{ item.count }}个</span>
                  </el-progress>
                </div>
              </div>
              <el-empty v-else description="暂无数据" :image-size="80" />
            </div>
          </div>
        </el-col>
      </el-row>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getProjectStatsApi, getTeacherCoursesApi } from '@/api'

const loading = ref(false)
const courseOptions = ref([])
const stats = ref({})

const searchForm = reactive({
  courseId: ''
})

const fetchCourses = async () => {
  try {
    const res = await getTeacherCoursesApi({ size: 100 })
    courseOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取课程列表失败:', error)
  }
}

const fetchStats = async () => {
  if (!searchForm.courseId) return

  loading.value = true
  try {
    const res = await getProjectStatsApi({ courseId: searchForm.courseId })
    stats.value = res.data || {}
  } catch (error) {
    console.error('获取统计数据失败:', error)
  } finally {
    loading.value = false
  }
}

const getProgressColor = (percentage) => {
  if (percentage >= 50) return '#67c23a'
  if (percentage >= 30) return '#e6a23c'
  return '#409eff'
}

onMounted(() => {
  fetchCourses()
})
</script>

<style scoped>
.chart-placeholder {
  padding: 20px;
}

.distribution-item {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
}

.distribution-label {
  width: 60px;
  text-align: right;
  font-size: 14px;
  color: #606266;
  flex-shrink: 0;
}
</style>
