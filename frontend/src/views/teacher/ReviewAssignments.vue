<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">评阅作业</h2>
    </div>

    <!-- 筛选区域 -->
    <div class="search-bar">
      <el-select v-model="searchForm.courseId" placeholder="选择课程" clearable style="width: 200px" @change="fetchReviews">
        <el-option
          v-for="course in courseOptions"
          :key="course.id"
          :label="course.courseName"
          :value="course.id"
        />
      </el-select>
      <el-select v-model="searchForm.status" placeholder="评阅状态" clearable style="width: 140px" @change="fetchReviews">
        <el-option label="待评阅" value="pending" />
        <el-option label="已评阅" value="reviewed" />
      </el-select>
      <el-input
        v-model="searchForm.keyword"
        placeholder="搜索学生/项目名"
        clearable
        style="width: 200px"
        @keyup.enter="fetchReviews"
      />
      <el-button type="primary" @click="fetchReviews">搜索</el-button>
    </div>

    <!-- 提交列表 -->
    <div class="card-container">
      <el-table :data="reviewList" v-loading="loading" style="width: 100%">
        <el-table-column prop="studentName" label="学生姓名" width="100" />
        <el-table-column prop="studentNo" label="学号" width="120" />
        <el-table-column prop="projectName" label="项目名称" min-width="160" />
        <el-table-column prop="courseName" label="所属课程" min-width="150" />
        <el-table-column prop="submitTime" label="提交时间" width="160" />
        <el-table-column label="评阅状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'pending'" type="warning" size="small">待评阅</el-tag>
            <el-tag v-else-if="row.status === 'reviewed'" type="success" size="small">已评阅</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="成绩" width="80" align="center">
          <template #default="{ row }">
            <span v-if="row.score !== null">{{ row.score }}</span>
            <span v-else style="color:#c0c4cc">-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="openReview(row)">
              {{ row.status === 'reviewed' ? '修改评阅' : '评阅' }}
            </el-button>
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
          @change="fetchReviews"
        />
      </div>
    </div>

    <!-- 评阅弹窗 -->
    <el-dialog
      v-model="reviewVisible"
      :title="reviewForm.id ? '修改评阅' : '作业评阅'"
      width="900px"
      :close-on-click-modal="false"
    >
      <div v-if="currentReview">
        <!-- 学生信息和文档 -->
        <el-descriptions :column="2" border class="mb-20">
          <el-descriptions-item label="学生">{{ currentReview.studentName }}</el-descriptions-item>
          <el-descriptions-item label="项目">{{ currentReview.projectName }}</el-descriptions-item>
          <el-descriptions-item label="课程">{{ currentReview.courseName }}</el-descriptions-item>
          <el-descriptions-item label="提交时间">{{ currentReview.submitTime }}</el-descriptions-item>
        </el-descriptions>

        <!-- 在线文档查看 -->
        <el-tabs v-model="docTab" class="mb-20">
          <el-tab-pane label="需求规格说明书" name="spec" v-if="currentReview.specificationDocUrl">
            <iframe :src="currentReview.specificationDocUrl" class="doc-viewer" frameborder="0"></iframe>
          </el-tab-pane>
          <el-tab-pane label="数据流图" name="dfd" v-if="currentReview.dfdDocUrl">
            <iframe :src="currentReview.dfdDocUrl" class="doc-viewer" frameborder="0"></iframe>
          </el-tab-pane>
          <el-tab-pane label="数据字典" name="dict" v-if="currentReview.dataDictDocUrl">
            <iframe :src="currentReview.dataDictDocUrl" class="doc-viewer" frameborder="0"></iframe>
          </el-tab-pane>
          <el-tab-pane label="E-R图" name="er" v-if="currentReview.erDocUrl">
            <iframe :src="currentReview.erDocUrl" class="doc-viewer" frameborder="0"></iframe>
          </el-tab-pane>
        </el-tabs>

        <el-divider />

        <!-- 评分表单 -->
        <el-form ref="reviewFormRef" :model="reviewForm" :rules="reviewRules" label-width="100px">
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="需求规格说明" prop="specScore">
                <el-input-number v-model="reviewForm.specScore" :min="0" :max="25" :step="1" controls-position="right" />
                <span class="score-hint">/ 25</span>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="数据流图" prop="dfdScore">
                <el-input-number v-model="reviewForm.dfdScore" :min="0" :max="25" :step="1" controls-position="right" />
                <span class="score-hint">/ 25</span>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="数据字典" prop="dictScore">
                <el-input-number v-model="reviewForm.dictScore" :min="0" :max="25" :step="1" controls-position="right" />
                <span class="score-hint">/ 25</span>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="E-R图" prop="erScore">
                <el-input-number v-model="reviewForm.erScore" :min="0" :max="25" :step="1" controls-position="right" />
                <span class="score-hint">/ 25</span>
              </el-form-item>
            </el-col>
          </el-row>

          <el-form-item label="总分">
            <span class="total-score">{{ totalScore }}</span>
          </el-form-item>

          <el-form-item label="评语" prop="comment">
            <el-input
              v-model="reviewForm.comment"
              type="textarea"
              :rows="4"
              placeholder="请输入评语"
              maxlength="500"
              show-word-limit
            />
          </el-form-item>
        </el-form>
      </div>

      <template #footer>
        <el-button @click="reviewVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitReview">提交评阅</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getPendingReviewsApi, getReviewDetailApi, submitReviewApi, updateReviewApi, getTeacherCoursesApi } from '@/api'

const route = useRoute()

const loading = ref(false)
const reviewList = ref([])
const courseOptions = ref([])
const reviewVisible = ref(false)
const currentReview = ref(null)
const submitting = ref(false)
const reviewFormRef = ref(null)
const docTab = ref('spec')

const searchForm = reactive({
  courseId: '',
  status: '',
  keyword: ''
})

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const reviewForm = reactive({
  id: '',
  submissionId: '',
  specScore: 0,
  dfdScore: 0,
  dictScore: 0,
  erScore: 0,
  comment: ''
})

const reviewRules = {
  specScore: [{ required: true, message: '请评分', trigger: 'change' }],
  dfdScore: [{ required: true, message: '请评分', trigger: 'change' }],
  dictScore: [{ required: true, message: '请评分', trigger: 'change' }],
  erScore: [{ required: true, message: '请评分', trigger: 'change' }]
}

const totalScore = computed(() => {
  return reviewForm.specScore + reviewForm.dfdScore + reviewForm.dictScore + reviewForm.erScore
})

const fetchCourses = async () => {
  try {
    const res = await getTeacherCoursesApi({ size: 100 })
    courseOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取课程列表失败:', error)
  }
}

const fetchReviews = async () => {
  loading.value = true
  try {
    const res = await getPendingReviewsApi({
      ...searchForm,
      page: pagination.page,
      size: pagination.size
    })
    reviewList.value = res.data.records || []
    pagination.total = res.data.total || 0
  } catch (error) {
    console.error('获取评阅列表失败:', error)
  } finally {
    loading.value = false
  }
}

const openReview = async (row) => {
  try {
    const res = await getReviewDetailApi(row.submissionId || row.id)
    currentReview.value = res.data

    // 重置或填充表单
    reviewForm.id = res.data.reviewId || ''
    reviewForm.submissionId = row.submissionId || row.id
    reviewForm.specScore = res.data.specScore || 0
    reviewForm.dfdScore = res.data.dfdScore || 0
    reviewForm.dictScore = res.data.dictScore || 0
    reviewForm.erScore = res.data.erScore || 0
    reviewForm.comment = res.data.comment || ''

    reviewVisible.value = true
  } catch (error) {
    ElMessage.error('获取评阅详情失败')
  }
}

const submitReview = async () => {
  const valid = await reviewFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    const data = {
      submissionId: reviewForm.submissionId,
      specScore: reviewForm.specScore,
      dfdScore: reviewForm.dfdScore,
      dictScore: reviewForm.dictScore,
      erScore: reviewForm.erScore,
      totalScore: totalScore.value,
      comment: reviewForm.comment
    }

    if (reviewForm.id) {
      await updateReviewApi(reviewForm.id, data)
    } else {
      await submitReviewApi(data)
    }

    ElMessage.success('评阅提交成功')
    reviewVisible.value = false
    fetchReviews()
  } catch (error) {
    ElMessage.error(error.message || '评阅失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchCourses()

  if (route.query.courseId) {
    searchForm.courseId = route.query.courseId
  }

  fetchReviews()
})
</script>

<style scoped>
.doc-viewer {
  width: 100%;
  height: 400px;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
}

.score-hint {
  margin-left: 8px;
  color: #909399;
  font-size: 13px;
}

.total-score {
  font-size: 24px;
  font-weight: 700;
  color: #409eff;
}
</style>
