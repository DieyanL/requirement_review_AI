<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">我的提交记录</h2>
    </div>

    <div class="search-bar">
      <el-select v-model="searchForm.courseId" placeholder="选择课程" clearable style="width: 200px">
        <el-option
          v-for="course in courseOptions"
          :key="course.id"
          :label="course.courseName"
          :value="course.id"
        />
      </el-select>
      <el-select v-model="searchForm.status" placeholder="评阅状态" clearable style="width: 140px">
        <el-option label="待评阅" value="pending" />
        <el-option label="已评阅" value="reviewed" />
        <el-option label="已退回" value="returned" />
      </el-select>
      <el-button type="primary" @click="fetchSubmissions">搜索</el-button>
    </div>

    <div class="card-container">
      <el-table :data="submissionList" v-loading="loading" style="width: 100%">
        <el-table-column prop="projectName" label="项目名称" min-width="160" />
        <el-table-column prop="courseName" label="所属课程" min-width="150" />
        <el-table-column label="提交时间" width="160">
          <template #default="{ row }">
            {{ row.submitTime }}
          </template>
        </el-table-column>
        <el-table-column label="文档状态" width="200">
          <template #default="{ row }">
            <el-tag v-if="row.hasSpecDoc" size="small" type="success" class="mr-10">规格说明书</el-tag>
            <el-tag v-if="row.hasDfdDoc" size="small" type="success" class="mr-10">数据流图</el-tag>
            <el-tag v-if="row.hasDictDoc" size="small" type="success" class="mr-10">数据字典</el-tag>
            <el-tag v-if="row.hasErDoc" size="small" type="success">E-R图</el-tag>
            <span v-if="!row.hasSpecDoc && !row.hasDfdDoc && !row.hasDictDoc && !row.hasErDoc" style="color:#c0c4cc">未上传</span>
          </template>
        </el-table-column>
        <el-table-column label="评阅状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'pending'" type="warning" size="small">待评阅</el-tag>
            <el-tag v-else-if="row.status === 'reviewed'" type="success" size="small">已评阅</el-tag>
            <el-tag v-else-if="row.status === 'returned'" type="danger" size="small">已退回</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="score" label="成绩" width="80" align="center">
          <template #default="{ row }">
            <span v-if="row.score !== null && row.score !== undefined" :style="{ color: row.score >= 60 ? '#67c23a' : '#f56c6c' }">
              {{ row.score }}
            </span>
            <span v-else style="color: #c0c4cc">-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" align="center" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="viewDetail(row)">详情</el-button>
            <el-button text type="primary" size="small" @click="editSubmission(row)" v-if="row.status !== 'reviewed'">修改</el-button>
            <el-popconfirm title="确定删除该提交记录吗？" @confirm="handleDelete(row)">
              <template #reference>
                <el-button text type="danger" size="small">删除</el-button>
              </template>
            </el-popconfirm>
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
          @change="fetchSubmissions"
        />
      </div>
    </div>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailVisible" title="提交详情" width="700px">
      <el-descriptions v-if="currentSubmission" :column="2" border>
        <el-descriptions-item label="项目名称">{{ currentSubmission.projectName }}</el-descriptions-item>
        <el-descriptions-item label="所属课程">{{ currentSubmission.courseName }}</el-descriptions-item>
        <el-descriptions-item label="提交时间">{{ currentSubmission.submitTime }}</el-descriptions-item>
        <el-descriptions-item label="评阅状态">
          <el-tag v-if="currentSubmission.status === 'pending'" type="warning" size="small">待评阅</el-tag>
          <el-tag v-else-if="currentSubmission.status === 'reviewed'" type="success" size="small">已评阅</el-tag>
          <el-tag v-else-if="currentSubmission.status === 'returned'" type="danger" size="small">已退回</el-tag>
        </el-descriptions-item>
        <el-descriptions-item v-if="currentSubmission.score !== null" label="成绩">
          {{ currentSubmission.score }}
        </el-descriptions-item>
        <el-descriptions-item v-if="currentSubmission.comment" label="评语" :span="2">
          {{ currentSubmission.comment }}
        </el-descriptions-item>
      </el-descriptions>

      <div class="mt-20" v-if="currentSubmission">
        <h4 class="mb-10">已上传文档</h4>
        <el-row :gutter="10">
          <el-col :span="12" v-if="currentSubmission.specificationDocUrl">
            <el-link :href="currentSubmission.specificationDocUrl" target="_blank" type="primary">
              <el-icon><Document /></el-icon> 需求规格说明书
            </el-link>
          </el-col>
          <el-col :span="12" v-if="currentSubmission.dfdDocUrl">
            <el-link :href="currentSubmission.dfdDocUrl" target="_blank" type="primary">
              <el-icon><Picture /></el-icon> 数据流图
            </el-link>
          </el-col>
          <el-col :span="12" v-if="currentSubmission.dataDictDocUrl">
            <el-link :href="currentSubmission.dataDictDocUrl" target="_blank" type="primary">
              <el-icon><Grid /></el-icon> 数据字典
            </el-link>
          </el-col>
          <el-col :span="12" v-if="currentSubmission.erDocUrl">
            <el-link :href="currentSubmission.erDocUrl" target="_blank" type="primary">
              <el-icon><Connection /></el-icon> E-R图
            </el-link>
          </el-col>
        </el-row>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Document, Picture, Grid, Connection } from '@element-plus/icons-vue'
import { getMySubmissionsApi, getSubmissionDetailApi, deleteSubmissionApi, getStudentCoursesApi } from '@/api'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const submissionList = ref([])
const courseOptions = ref([])
const detailVisible = ref(false)
const currentSubmission = ref(null)

const searchForm = reactive({
  courseId: '',
  status: ''
})

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const fetchSubmissions = async () => {
  loading.value = true
  try {
    const res = await getMySubmissionsApi({
      ...searchForm,
      page: pagination.page,
      size: pagination.size
    })
    submissionList.value = res.data.records || []
    pagination.total = res.data.total || 0
  } catch (error) {
    console.error('获取提交记录失败:', error)
  } finally {
    loading.value = false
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

const viewDetail = async (row) => {
  try {
    const res = await getSubmissionDetailApi(row.id)
    currentSubmission.value = res.data
    detailVisible.value = true
  } catch (error) {
    ElMessage.error('获取详情失败')
  }
}

const editSubmission = (row) => {
  router.push({ path: '/submit', query: { submissionId: row.id, courseId: row.courseId, projectId: row.projectId } })
}

const handleDelete = async (row) => {
  try {
    await deleteSubmissionApi(row.id)
    ElMessage.success('删除成功')
    fetchSubmissions()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(() => {
  if (route.query.projectId) {
    searchForm.projectId = route.query.projectId
  }
  fetchSubmissions()
  fetchCourses()
})
</script>

<style scoped>
</style>
