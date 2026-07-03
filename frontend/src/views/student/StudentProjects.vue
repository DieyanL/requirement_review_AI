<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">{{ courseInfo.courseName || '项目列表' }}</h2>
      <el-button @click="$router.back()">返回课程列表</el-button>
    </div>

    <div class="card-container">
      <el-descriptions :column="2" border class="mb-20" v-if="courseInfo.id">
        <el-descriptions-item label="课程名称">{{ courseInfo.courseName }}</el-descriptions-item>
        <el-descriptions-item label="授课教师">{{ courseInfo.teacherName }}</el-descriptions-item>
        <el-descriptions-item label="学期">{{ courseInfo.semester }}</el-descriptions-item>
        <el-descriptions-item label="课程编号">{{ courseInfo.courseCode }}</el-descriptions-item>
      </el-descriptions>

      <el-table :data="projectList" v-loading="loading" style="width: 100%">
        <el-table-column prop="projectName" label="项目名称" min-width="180" />
        <el-table-column prop="description" label="项目描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="deadline" label="截止日期" width="160" />
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.submitted" type="success" size="small">已提交</el-tag>
            <el-tag v-else type="info" size="small">未提交</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="成绩" width="80" align="center">
          <template #default="{ row }">
            <span v-if="row.score !== null" :style="{ color: row.score >= 60 ? '#67c23a' : '#f56c6c' }">
              {{ row.score }}
            </span>
            <span v-else style="color: #c0c4cc">-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="submitAssignment(row)">提交作业</el-button>
            <el-button size="small" @click="viewSubmission(row)">查看提交</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getCourseProjectsApi } from '@/api'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const projectList = ref([])
const courseInfo = reactive({})

const courseId = computed(() => route.params.courseId)

const fetchProjects = async () => {
  loading.value = true
  try {
    const res = await getCourseProjectsApi(courseId.value)
    projectList.value = res.data.projects || []
    Object.assign(courseInfo, res.data.courseInfo || {})
  } catch (error) {
    console.error('获取项目列表失败:', error)
  } finally {
    loading.value = false
  }
}

const submitAssignment = (row) => {
  router.push({ path: '/submit', query: { projectId: row.id, courseId: courseId.value } })
}

const viewSubmission = (row) => {
  router.push(`/my-submissions?projectId=${row.id}`)
}

onMounted(() => {
  fetchProjects()
})
</script>

<style scoped>
</style>
