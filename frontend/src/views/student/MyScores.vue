<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">我的成绩</h2>
    </div>

    <el-tabs v-model="activeTab" type="border-card">
      <!-- 单人作业成绩 -->
      <el-tab-pane label="单人作业成绩" name="individual">
        <div class="search-bar">
          <el-select v-model="searchForm.courseId" placeholder="选择课程" clearable style="width: 200px">
            <el-option
              v-for="course in courseOptions"
              :key="course.id"
              :label="course.courseName"
              :value="course.id"
            />
          </el-select>
          <el-button type="primary" @click="fetchScores">搜索</el-button>
        </div>

        <el-table :data="individualScores" v-loading="loading" style="width: 100%">
          <el-table-column prop="projectName" label="项目名称" min-width="160" />
          <el-table-column prop="courseName" label="所属课程" min-width="150" />
          <el-table-column prop="submitTime" label="提交时间" width="160" />
          <el-table-column prop="score" label="成绩" width="100" align="center">
            <template #default="{ row }">
              <span :style="{ color: row.score >= 60 ? '#67c23a' : '#f56c6c', fontWeight: 'bold', fontSize: '18px' }">
                {{ row.score }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="comment" label="教师评语" min-width="200" show-overflow-tooltip />
          <el-table-column label="详情" width="80" align="center">
            <template #default="{ row }">
              <el-button text type="primary" size="small" @click="viewDetail(row)">查看</el-button>
            </template>
          </el-table-column>
        </el-table>

        <div class="flex-center mt-20">
          <el-pagination
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.size"
            :total="pagination.total"
            :page-sizes="[10, 20, 50]"
            layout="total, sizes, prev, pager, next"
            @change="fetchScores"
          />
        </div>
      </el-tab-pane>

      <!-- 分组作业成绩 -->
      <el-tab-pane label="分组作业成绩" name="group">
        <el-table :data="groupScores" v-loading="groupLoading" style="width: 100%">
          <el-table-column prop="projectName" label="项目名称" min-width="160" />
          <el-table-column prop="courseName" label="所属课程" min-width="150" />
          <el-table-column prop="groupName" label="小组名称" width="120" />
          <el-table-column label="教师评分" width="100" align="center">
            <template #default="{ row }">
              <span :style="{ fontWeight: 'bold' }">{{ row.teacherScore ?? '-' }}</span>
            </template>
          </el-table-column>
          <el-table-column label="组内互评" width="100" align="center">
            <template #default="{ row }">
              <span :style="{ fontWeight: 'bold' }">{{ row.peerScore ?? '-' }}</span>
            </template>
          </el-table-column>
          <el-table-column label="总分" width="100" align="center">
            <template #default="{ row }">
              <span v-if="row.totalScore !== null" :style="{ color: row.totalScore >= 60 ? '#67c23a' : '#f56c6c', fontWeight: 'bold', fontSize: '18px' }">
                {{ row.totalScore }}
              </span>
              <span v-else style="color:#c0c4cc">-</span>
            </template>
          </el-table-column>
          <el-table-column prop="comment" label="教师评语" min-width="200" show-overflow-tooltip />
        </el-table>

        <div class="flex-center mt-20">
          <el-pagination
            v-model:current-page="groupPagination.page"
            v-model:page-size="groupPagination.size"
            :total="groupPagination.total"
            :page-sizes="[10, 20, 50]"
            layout="total, sizes, prev, pager, next"
            @change="fetchGroupScores"
          />
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 成绩详情弹窗 -->
    <el-dialog v-model="detailVisible" title="成绩详情" width="600px">
      <el-descriptions v-if="currentScore" :column="1" border>
        <el-descriptions-item label="项目名称">{{ currentScore.projectName }}</el-descriptions-item>
        <el-descriptions-item label="课程">{{ currentScore.courseName }}</el-descriptions-item>
        <el-descriptions-item label="提交时间">{{ currentScore.submitTime }}</el-descriptions-item>
        <el-descriptions-item label="成绩">
          <span :style="{ fontSize: '24px', fontWeight: 'bold', color: currentScore.score >= 60 ? '#67c23a' : '#f56c6c' }">
            {{ currentScore.score }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="评语">{{ currentScore.comment || '无' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getMyScoresApi, getStudentCoursesApi } from '@/api'

const activeTab = ref('individual')
const loading = ref(false)
const groupLoading = ref(false)
const individualScores = ref([])
const groupScores = ref([])
const courseOptions = ref([])
const detailVisible = ref(false)
const currentScore = ref(null)

const searchForm = reactive({
  courseId: ''
})

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const groupPagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const fetchScores = async () => {
  loading.value = true
  try {
    const res = await getMyScoresApi({
      type: 'individual',
      ...searchForm,
      page: pagination.page,
      size: pagination.size
    })
    individualScores.value = res.data.records || []
    pagination.total = res.data.total || 0
  } catch (error) {
    console.error('获取成绩失败:', error)
  } finally {
    loading.value = false
  }
}

const fetchGroupScores = async () => {
  groupLoading.value = true
  try {
    const res = await getMyScoresApi({
      type: 'group',
      page: groupPagination.page,
      size: groupPagination.size
    })
    groupScores.value = res.data.records || []
    groupPagination.total = res.data.total || 0
  } catch (error) {
    console.error('获取分组成绩失败:', error)
  } finally {
    groupLoading.value = false
  }
}

const fetchCourses = async () => {
  try {
    const res = await getStudentCoursesApi({ size: 100 })
    courseOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取课程列表失败:', error)
  }
}

const viewDetail = (row) => {
  currentScore.value = row
  detailVisible.value = true
}

onMounted(() => {
  fetchScores()
  fetchGroupScores()
  fetchCourses()
})
</script>

<style scoped>
</style>
