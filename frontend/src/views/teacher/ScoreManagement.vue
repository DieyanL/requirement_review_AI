<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">成绩管理</h2>
      <div>
        <el-button type="success" @click="exportScores">导出成绩</el-button>
      </div>
    </div>

    <!-- 筛选区域 -->
    <div class="search-bar">
      <el-select v-model="searchForm.courseId" placeholder="选择课程" clearable style="width: 200px" @change="fetchScores">
        <el-option
          v-for="course in courseOptions"
          :key="course.id"
          :label="course.courseName"
          :value="course.id"
        />
      </el-select>
      <el-select v-model="searchForm.projectId" placeholder="选择项目" clearable style="width: 200px" @change="fetchScores">
        <el-option
          v-for="project in projectOptions"
          :key="project.id"
          :label="project.projectName"
          :value="project.id"
        />
      </el-select>
      <el-input
        v-model="searchForm.keyword"
        placeholder="搜索学生姓名/学号"
        clearable
        style="width: 200px"
        @keyup.enter="fetchScores"
      />
      <el-button type="primary" @click="fetchScores">搜索</el-button>
    </div>

    <!-- 成绩统计概览 -->
    <el-row :gutter="20" class="mb-20" v-if="scoreStats">
      <el-col :span="6">
        <div class="stat-card" style="text-align: center">
          <div class="stat-label">平均���</div>
          <div class="stat-value" style="font-size: 24px">{{ scoreStats.average || 0 }}</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card" style="text-align: center">
          <div class="stat-label">最高分</div>
          <div class="stat-value" style="font-size: 24px; color: #67c23a">{{ scoreStats.max || 0 }}</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card" style="text-align: center">
          <div class="stat-label">最低分</div>
          <div class="stat-value" style="font-size: 24px; color: #f56c6c">{{ scoreStats.min || 0 }}</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card" style="text-align: center">
          <div class="stat-label">及格率</div>
          <div class="stat-value" style="font-size: 24px">{{ scoreStats.passRate || 0 }}%</div>
        </div>
      </el-col>
    </el-row>

    <!-- 成绩列表 -->
    <div class="card-container">
      <el-table :data="scoreList" v-loading="loading" style="width: 100%">
        <el-table-column type="index" label="序号" width="60" align="center" />
        <el-table-column prop="studentName" label="学生姓名" width="100" />
        <el-table-column prop="studentNo" label="学号" width="120" />
        <el-table-column prop="projectName" label="项目名称" min-width="160" />
        <el-table-column prop="courseName" label="课程" min-width="140" />
        <el-table-column label="需求规格" width="90" align="center">
          <template #default="{ row }">
            {{ row.specScore ?? '-' }}
          </template>
        </el-table-column>
        <el-table-column label="数据流图" width="90" align="center">
          <template #default="{ row }">
            {{ row.dfdScore ?? '-' }}
          </template>
        </el-table-column>
        <el-table-column label="数据字典" width="90" align="center">
          <template #default="{ row }">
            {{ row.dictScore ?? '-' }}
          </template>
        </el-table-column>
        <el-table-column label="E-R图" width="80" align="center">
          <template #default="{ row }">
            {{ row.erScore ?? '-' }}
          </template>
        </el-table-column>
        <el-table-column label="总分" width="80" align="center">
          <template #default="{ row }">
            <span :style="{ fontWeight: 'bold', color: row.totalScore >= 60 ? '#67c23a' : '#f56c6c' }">
              {{ row.totalScore }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140" align="center" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="openEditScore(row)">修改</el-button>
            <el-button text type="primary" size="small" @click="viewDetail(row)">详情</el-button>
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
    </div>

    <!-- 修改成绩弹窗 -->
    <el-dialog v-model="editVisible" title="修改成绩" width="500px">
      <el-form v-if="editForm" ref="editFormRef" :model="editForm" label-width="100px">
        <el-row :gutter="15">
          <el-col :span="12">
            <el-form-item label="需求规格" prop="specScore">
              <el-input-number v-model="editForm.specScore" :min="0" :max="25" controls-position="right" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="数据流图" prop="dfdScore">
              <el-input-number v-model="editForm.dfdScore" :min="0" :max="25" controls-position="right" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="数据字典" prop="dictScore">
              <el-input-number v-model="editForm.dictScore" :min="0" :max="25" controls-position="right" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="E-R图" prop="erScore">
              <el-input-number v-model="editForm.erScore" :min="0" :max="25" controls-position="right" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="总分">
          <span style="font-size: 20px; font-weight: bold; color: #409eff">
            {{ editForm.specScore + editForm.dfdScore + editForm.dictScore + editForm.erScore }}
          </span>
        </el-form-item>
        <el-form-item label="评语">
          <el-input v-model="editForm.comment" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="saveScore">保存</el-button>
      </template>
    </el-dialog>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="成绩详情" width="600px">
      <el-descriptions v-if="currentDetail" :column="1" border>
        <el-descriptions-item label="学生">{{ currentDetail.studentName }} ({{ currentDetail.studentNo }})</el-descriptions-item>
        <el-descriptions-item label="项目">{{ currentDetail.projectName }}</el-descriptions-item>
        <el-descriptions-item label="课程">{{ currentDetail.courseName }}</el-descriptions-item>
        <el-descriptions-item label="需求规格说明书">{{ currentDetail.specScore ?? '-' }} / 25</el-descriptions-item>
        <el-descriptions-item label="数据流图">{{ currentDetail.dfdScore ?? '-' }} / 25</el-descriptions-item>
        <el-descriptions-item label="数据字典">{{ currentDetail.dictScore ?? '-' }} / 25</el-descriptions-item>
        <el-descriptions-item label="E-R图">{{ currentDetail.erScore ?? '-' }} / 25</el-descriptions-item>
        <el-descriptions-item label="总分">
          <span style="font-size: 20px; font-weight: bold; color: currentDetail.totalScore >= 60 ? '#67c23a' : '#f56c6c'">
            {{ currentDetail.totalScore }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="评语">{{ currentDetail.comment || '无' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getScoreListApi, updateScoreApi, exportScoresApi, getTeacherCoursesApi, getCourseProjectsApi } from '@/api'

const route = useRoute()

const loading = ref(false)
const scoreList = ref([])
const courseOptions = ref([])
const projectOptions = ref([])
const scoreStats = ref(null)
const editVisible = ref(false)
const detailVisible = ref(false)
const currentDetail = ref(null)
const editFormRef = ref(null)
const editForm = ref(null)
const submitting = ref(false)

const searchForm = reactive({
  courseId: '',
  projectId: '',
  keyword: ''
})

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const fetchCourses = async () => {
  try {
    const res = await getTeacherCoursesApi({ size: 100 })
    courseOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取课程列表失败:', error)
  }
}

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

const fetchScores = async () => {
  loading.value = true
  try {
    const res = await getScoreListApi({
      ...searchForm,
      page: pagination.page,
      size: pagination.size
    })
    scoreList.value = res.data.records || []
    pagination.total = res.data.total || 0
    scoreStats.value = res.data.stats || null
  } catch (error) {
    console.error('获取成绩列表失败:', error)
  } finally {
    loading.value = false
  }
}

const openEditScore = (row) => {
  editForm.value = {
    id: row.reviewId,
    specScore: row.specScore || 0,
    dfdScore: row.dfdScore || 0,
    dictScore: row.dictScore || 0,
    erScore: row.erScore || 0,
    comment: row.comment || ''
  }
  editVisible.value = true
}

const saveScore = async () => {
  submitting.value = true
  try {
    const form = editForm.value
    await updateScoreApi(form.id, {
      specScore: form.specScore,
      dfdScore: form.dfdScore,
      dictScore: form.dictScore,
      erScore: form.erScore,
      totalScore: form.specScore + form.dfdScore + form.dictScore + form.erScore,
      comment: form.comment
    })
    ElMessage.success('成绩修改成功')
    editVisible.value = false
    fetchScores()
  } catch (error) {
    ElMessage.error(error.message || '修改失败')
  } finally {
    submitting.value = false
  }
}

const viewDetail = (row) => {
  currentDetail.value = row
  detailVisible.value = true
}

const exportScores = async () => {
  try {
    const response = await exportScoresApi(searchForm)
    const blob = new Blob([response], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `成绩列表_${new Date().getTime()}.xlsx`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

// 监听课程变化，加载对应项目
const originalCourseChange = searchForm.courseId
// 使用watch监听课程选择变化
import { watch } from 'vue'
watch(() => searchForm.courseId, (newVal) => {
  searchForm.projectId = ''
  fetchProjects(newVal)
})

onMounted(() => {
  fetchCourses()

  if (route.query.courseId) {
    searchForm.courseId = route.query.courseId
    fetchProjects(route.query.courseId)
  }

  fetchScores()
})
</script>

<style scoped>
</style>
