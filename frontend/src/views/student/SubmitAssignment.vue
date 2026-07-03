<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">提交作业</h2>
    </div>

    <div class="card-container" style="max-width: 800px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px" size="large">
        <el-form-item label="选择课程" prop="courseId">
          <el-select v-model="form.courseId" placeholder="请选择课程" style="width: 100%" @change="onCourseChange">
            <el-option
              v-for="course in courseOptions"
              :key="course.id"
              :label="`${course.courseName} (${course.semester})`"
              :value="course.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="选择项目" prop="projectId">
          <el-select v-model="form.projectId" placeholder="请选择项目" style="width: 100%">
            <el-option
              v-for="project in projectOptions"
              :key="project.id"
              :label="project.projectName"
              :value="project.id"
            />
          </el-select>
        </el-form-item>

        <el-divider content-position="left">上传文档（4类）</el-divider>

        <!-- 需求规格说明书 -->
        <el-form-item label="需求规格说明书" prop="specificationDoc">
          <el-upload
            v-model:file-list="specificationFileList"
            :auto-upload="false"
            :limit="1"
            accept=".pdf,.doc,.docx"
            :on-exceed="handleExceed"
            :before-remove="() => { form.specificationDoc = null; return true }"
            :on-change="(file) => handleFileChange(file, 'specificationDoc')"
            drag
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">拖拽文件到此处或 <em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">支持 PDF/DOC/DOCX 格式</div>
            </template>
          </el-upload>
        </el-form-item>

        <!-- 数据流图 -->
        <el-form-item label="数据流图" prop="dfdDoc">
          <el-upload
            v-model:file-list="dfdFileList"
            :auto-upload="false"
            :limit="1"
            accept=".pdf,.png,.jpg,.jpeg,.vsdx,.doc,.docx"
            :on-exceed="handleExceed"
            :before-remove="() => { form.dfdDoc = null; return true }"
            :on-change="(file) => handleFileChange(file, 'dfdDoc')"
            drag
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">拖拽文件到此处或 <em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">支持 PDF/PNG/JPG/VSDX/DOC/DOCX 格式</div>
            </template>
          </el-upload>
        </el-form-item>

        <!-- 数据字典 -->
        <el-form-item label="数据字典" prop="dataDictDoc">
          <el-upload
            v-model:file-list="dataDictFileList"
            :auto-upload="false"
            :limit="1"
            accept=".pdf,.doc,.docx,.xls,.xlsx"
            :on-exceed="handleExceed"
            :before-remove="() => { form.dataDictDoc = null; return true }"
            :on-change="(file) => handleFileChange(file, 'dataDictDoc')"
            drag
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">拖拽文件到此处或 <em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">支持 PDF/DOC/DOCX/XLS/XLSX 格式</div>
            </template>
          </el-upload>
        </el-form-item>

        <!-- ER图 -->
        <el-form-item label="E-R图" prop="erDoc">
          <el-upload
            v-model:file-list="erFileList"
            :auto-upload="false"
            :limit="1"
            accept=".pdf,.png,.jpg,.jpeg,.vsdx,.doc,.docx"
            :on-exceed="handleExceed"
            :before-remove="() => { form.erDoc = null; return true }"
            :on-change="(file) => handleFileChange(file, 'erDoc')"
            drag
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">拖拽文件到此处或 <em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">支持 PDF/PNG/JPG/VSDX/DOC/DOCX 格式</div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item label="备注">
          <el-input
            v-model="form.remark"
            type="textarea"
            :rows="3"
            placeholder="可选，输入备注信息"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">提交作业</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import { submitAssignmentApi, getStudentCoursesApi, getCourseProjectsApi } from '@/api'

const route = useRoute()
const router = useRouter()

const formRef = ref(null)
const submitting = ref(false)
const courseOptions = ref([])
const projectOptions = ref([])

const specificationFileList = ref([])
const dfdFileList = ref([])
const dataDictFileList = ref([])
const erFileList = ref([])

const form = reactive({
  courseId: '',
  projectId: '',
  specificationDoc: null,
  dfdDoc: null,
  dataDictDoc: null,
  erDoc: null,
  remark: ''
})

const rules = {
  courseId: [{ required: true, message: '请选择课程', trigger: 'change' }],
  projectId: [{ required: true, message: '请选择项目', trigger: 'change' }]
}

const fetchCourses = async () => {
  try {
    const res = await getStudentCoursesApi({ size: 100 })
    courseOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取课程列表失败:', error)
  }
}

const onCourseChange = async (courseId) => {
  form.projectId = ''
  projectOptions.value = []
  if (!courseId) return

  try {
    const res = await getCourseProjectsApi(courseId)
    projectOptions.value = res.data.projects || []
  } catch (error) {
    console.error('获取项目列表失败:', error)
  }
}

const handleExceed = () => {
  ElMessage.warning('每个类型只能上传一个文件，如需更换请先删除旧文件')
}

const handleFileChange = (file, field) => {
  form[field] = file.raw
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    const formData = new FormData()
    formData.append('courseId', form.courseId)
    formData.append('projectId', form.projectId)
    if (form.specificationDoc) formData.append('specificationDoc', form.specificationDoc)
    if (form.dfdDoc) formData.append('dfdDoc', form.dfdDoc)
    if (form.dataDictDoc) formData.append('dataDictDoc', form.dataDictDoc)
    if (form.erDoc) formData.append('erDoc', form.erDoc)
    if (form.remark) formData.append('remark', form.remark)

    await submitAssignmentApi(formData)
    ElMessage.success('作业提交成功')
    router.push('/my-submissions')
  } catch (error) {
    ElMessage.error(error.message || '提交失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchCourses()

  // 如果从项目页面跳转过来，预设参数
  if (route.query.courseId) {
    form.courseId = route.query.courseId
    onCourseChange(route.query.courseId)
  }
  if (route.query.projectId) {
    form.projectId = route.query.projectId
  }
})
</script>

<style scoped>
</style>
