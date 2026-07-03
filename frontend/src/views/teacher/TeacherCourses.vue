<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">我教授的课程</h2>
    </div>

    <div class="search-bar">
      <el-input
        v-model="searchForm.keyword"
        placeholder="搜索课程名称"
        clearable
        style="width: 240px"
        @keyup.enter="fetchCourses"
      />
      <el-select v-model="searchForm.semesterId" placeholder="选择学期" clearable style="width: 180px">
        <el-option
          v-for="semester in semesterOptions"
          :key="semester.id"
          :label="semester.name"
          :value="semester.id"
        />
      </el-select>
      <el-button type="primary" @click="fetchCourses">搜索</el-button>
    </div>

    <div class="card-container">
      <el-table :data="courseList" v-loading="loading" style="width: 100%">
        <el-table-column prop="courseName" label="课程名称" min-width="180" />
        <el-table-column prop="courseCode" label="课程编号" width="120" />
        <el-table-column prop="semester" label="学期" width="140" />
        <el-table-column prop="studentCount" label="学生人数" width="90" align="center" />
        <el-table-column prop="projectCount" label="项目数量" width="90" align="center" />
        <el-table-column prop="submissionCount" label="提交数" width="80" align="center" />
        <el-table-column label="操作" width="280" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="goReview(row)">评阅作业</el-button>
            <el-button size="small" @click="goGroupReview(row)">分组评分</el-button>
            <el-button size="small" @click="goScores(row)">成绩管理</el-button>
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
          @change="fetchCourses"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getTeacherCoursesApi } from '@/api'

const router = useRouter()
const loading = ref(false)
const courseList = ref([])
const semesterOptions = ref([])

const searchForm = reactive({
  keyword: '',
  semesterId: ''
})

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const fetchCourses = async () => {
  loading.value = true
  try {
    const res = await getTeacherCoursesApi({
      ...searchForm,
      page: pagination.page,
      size: pagination.size
    })
    courseList.value = res.data.records || []
    pagination.total = res.data.total || 0
  } catch (error) {
    console.error('获取课程列表失败:', error)
  } finally {
    loading.value = false
  }
}

const goReview = (row) => {
  router.push({ path: '/teacher/review', query: { courseId: row.id } })
}

const goGroupReview = (row) => {
  router.push({ path: '/teacher/group-review', query: { courseId: row.id } })
}

const goScores = (row) => {
  router.push({ path: '/teacher/scores', query: { courseId: row.id } })
}

onMounted(() => {
  fetchCourses()
})
</script>

<style scoped>
</style>
