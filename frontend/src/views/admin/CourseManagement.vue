<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">课程管理</h2>
      <el-button type="primary" @click="openCreateDialog">新增课程</el-button>
    </div>

    <div class="search-bar">
      <el-select v-model="searchForm.semesterId" placeholder="选择学期" clearable style="width: 200px" @change="fetchCourses">
        <el-option
          v-for="semester in semesterOptions"
          :key="semester.id"
          :label="semester.name"
          :value="semester.id"
        />
      </el-select>
      <el-input
        v-model="searchForm.keyword"
        placeholder="搜索课程名称/编号"
        clearable
        style="width: 220px"
        @keyup.enter="fetchCourses"
      />
      <el-button type="primary" @click="fetchCourses">搜索</el-button>
    </div>

    <div class="card-container">
      <el-table :data="courseList" v-loading="loading" style="width: 100%">
        <el-table-column prop="courseName" label="课程名称" min-width="180" />
        <el-table-column prop="courseCode" label="课程编号" width="120" />
        <el-table-column prop="semester" label="学期" width="160" />
        <el-table-column prop="teacherName" label="授课教师" width="100">
          <template #default="{ row }">
            <span v-if="row.teacherName">{{ row.teacherName }}</span>
            <el-tag v-else type="info" size="small">未分配</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="studentCount" label="学生人数" width="90" align="center" />
        <el-table-column prop="projectCount" label="项目数量" width="90" align="center" />
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'active'" type="success" size="small">进行中</el-tag>
            <el-tag v-else type="info" size="small">已结束</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="300" align="center" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button text type="success" size="small" @click="openAssignTeacher(row)">分配教师</el-button>
            <el-button text type="warning" size="small" @click="openStudentsDialog(row)">管理学生</el-button>
            <el-popconfirm title="确定删除该课程吗？" @confirm="handleDelete(row)">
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
          @change="fetchCourses"
        />
      </div>
    </div>

    <!-- 新增/编辑课程弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑课程' : '新增课程'"
      width="550px"
      :close-on-click-modal="false"
    >
      <el-form ref="courseFormRef" :model="courseForm" :rules="courseRules" label-width="100px">
        <el-form-item label="课程名称" prop="courseName">
          <el-input v-model="courseForm.courseName" placeholder="请输入课程名称" />
        </el-form-item>
        <el-form-item label="课程编号" prop="courseCode">
          <el-input v-model="courseForm.courseCode" placeholder="请输入课程编号" />
        </el-form-item>
        <el-form-item label="所属学期" prop="semesterId">
          <el-select v-model="courseForm.semesterId" placeholder="请选择学期" style="width: 100%">
            <el-option
              v-for="semester in semesterOptions"
              :key="semester.id"
              :label="semester.name"
              :value="semester.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="课程描述">
          <el-input
            v-model="courseForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入课程描述"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="courseForm.status">
            <el-radio value="active">进行中</el-radio>
            <el-radio value="finished">已结束</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSaveCourse">保存</el-button>
      </template>
    </el-dialog>

    <!-- 分配教师弹窗 -->
    <el-dialog v-model="teacherDialogVisible" title="分配授课教师" width="500px">
      <el-form label-width="100px">
        <el-form-item label="当前教师">
          <span v-if="assignForm.currentTeacher">{{ assignForm.currentTeacher }}</span>
          <el-tag v-else type="info" size="small">未分配</el-tag>
        </el-form-item>
        <el-form-item label="选择教师">
          <el-select v-model="assignForm.teacherId" placeholder="请选择教师" style="width: 100%">
            <el-option
              v-for="teacher in teacherOptions"
              :key="teacher.id"
              :label="teacher.realName"
              :value="teacher.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="teacherDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="assigning" @click="handleAssignTeacher">确认分配</el-button>
      </template>
    </el-dialog>

    <!-- 管理学生弹窗 -->
    <el-dialog v-model="studentsDialogVisible" title="管理课程学生" width="700px">
      <div class="mb-20">
        <el-select
          v-model="addStudentForm.studentId"
          placeholder="选择要添加的学生"
          filterable
          style="width: 300px; margin-right: 10px"
        >
          <el-option
            v-for="student in availableStudents"
            :key="student.id"
            :label="`${student.realName} (${student.studentNo})`"
            :value="student.id"
          />
        </el-select>
        <el-button type="primary" @click="handleAddStudent">添加</el-button>
      </div>

      <el-table :data="courseStudents" v-loading="studentsLoading" style="width: 100%">
        <el-table-column prop="realName" label="姓名" width="100" />
        <el-table-column prop="studentNo" label="学号" width="130" />
        <el-table-column prop="email" label="邮箱" width="180" />
        <el-table-column label="操作" align="center">
          <template #default="{ row }">
            <el-popconfirm title="确定移除该学生吗？" @confirm="handleRemoveStudent(row)">
              <template #reference>
                <el-button text type="danger" size="small">移除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  getCoursesApi, createCourseApi, updateCourseApi, deleteCourseApi,
  getSemestersApi, getUsersApi, assignTeacherApi,
  getStudentsByCourseApi, addStudentToCourseApi
} from '@/api'

const loading = ref(false)
const courseList = ref([])
const semesterOptions = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const courseFormRef = ref(null)

// 教师分配相关
const teacherDialogVisible = ref(false)
const teacherOptions = ref([])
const assigning = ref(false)
const assignForm = reactive({
  courseId: '',
  currentTeacher: '',
  teacherId: ''
})

// 学生管理相关
const studentsDialogVisible = ref(false)
const studentsLoading = ref(false)
const courseStudents = ref([])
const availableStudents = ref([])
const currentCourseId = ref('')
const addStudentForm = reactive({
  studentId: ''
})

const searchForm = reactive({
  semesterId: '',
  keyword: ''
})

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const courseForm = reactive({
  id: '',
  courseName: '',
  courseCode: '',
  semesterId: '',
  description: '',
  status: 'active'
})

const courseRules = {
  courseName: [{ required: true, message: '请输入课程名称', trigger: 'blur' }],
  courseCode: [{ required: true, message: '请输入课程编号', trigger: 'blur' }],
  semesterId: [{ required: true, message: '请选择学期', trigger: 'change' }]
}

const fetchCourses = async () => {
  loading.value = true
  try {
    const res = await getCoursesApi({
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

const fetchSemesters = async () => {
  try {
    const res = await getSemestersApi({ size: 100 })
    semesterOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取学期列表失败:', error)
  }
}

const fetchTeachers = async () => {
  try {
    const res = await getUsersApi({ role: 'teacher', size: 100 })
    teacherOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取教师列表失败:', error)
  }
}

const resetForm = () => {
  Object.assign(courseForm, {
    id: '',
    courseName: '',
    courseCode: '',
    semesterId: '',
    description: '',
    status: 'active'
  })
}

const openCreateDialog = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  isEdit.value = true
  Object.assign(courseForm, {
    id: row.id,
    courseName: row.courseName,
    courseCode: row.courseCode,
    semesterId: row.semesterId,
    description: row.description || '',
    status: row.status
  })
  dialogVisible.value = true
}

const handleSaveCourse = async () => {
  const valid = await courseFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (isEdit.value) {
      await updateCourseApi(courseForm.id, {
        courseName: courseForm.courseName,
        courseCode: courseForm.courseCode,
        semesterId: courseForm.semesterId,
        description: courseForm.description,
        status: courseForm.status
      })
      ElMessage.success('课程更新成功')
    } else {
      await createCourseApi({
        courseName: courseForm.courseName,
        courseCode: courseForm.courseCode,
        semesterId: courseForm.semesterId,
        description: courseForm.description
      })
      ElMessage.success('课程创建成功')
    }
    dialogVisible.value = false
    fetchCourses()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

const openAssignTeacher = (row) => {
  assignForm.courseId = row.id
  assignForm.currentTeacher = row.teacherName || ''
  assignForm.teacherId = ''
  teacherDialogVisible.value = true
}

const handleAssignTeacher = async () => {
  if (!assignForm.teacherId) {
    ElMessage.warning('请选择教师')
    return
  }

  assigning.value = true
  try {
    await assignTeacherApi({
      courseId: assignForm.courseId,
      teacherId: assignForm.teacherId
    })
    ElMessage.success('教师分配成功')
    teacherDialogVisible.value = false
    fetchCourses()
  } catch (error) {
    ElMessage.error(error.message || '分配失败')
  } finally {
    assigning.value = false
  }
}

const openStudentsDialog = async (row) => {
  currentCourseId.value = row.id
  studentsDialogVisible.value = true

  // 获取已选学生
  studentsLoading.value = true
  try {
    const res = await getStudentsByCourseApi(row.id)
    courseStudents.value = res.data || []
  } catch (error) {
    console.error('获取学生列表失败:', error)
  } finally {
    studentsLoading.value = false
  }

  // 获取可选学生
  try {
    const res = await getUsersApi({ role: 'student', size: 200 })
    const allStudents = res.data.records || []
    const enrolledIds = courseStudents.value.map(s => s.id)
    availableStudents.value = allStudents.filter(s => !enrolledIds.includes(s.id))
  } catch (error) {
    console.error('获取学生列表失败:', error)
  }
}

const handleAddStudent = async () => {
  if (!addStudentForm.studentId) {
    ElMessage.warning('请选择学生')
    return
  }

  try {
    await addStudentToCourseApi({
      courseId: currentCourseId.value,
      studentId: addStudentForm.studentId
    })
    ElMessage.success('学生添加成功')
    addStudentForm.studentId = ''

    // 刷新列表
    const student = availableStudents.value.find(s => s.id === addStudentForm.studentId)
    if (student) {
      courseStudents.value.push(student)
      availableStudents.value = availableStudents.value.filter(s => s.id !== addStudentForm.studentId)
    }
  } catch (error) {
    ElMessage.error(error.message || '添加失败')
  }
}

const handleRemoveStudent = async (row) => {
  try {
    // 使用移除学生的接口
    await addStudentToCourseApi({
      courseId: currentCourseId.value,
      studentId: row.id,
      action: 'remove'
    })
    ElMessage.success('学生已移除')
    courseStudents.value = courseStudents.value.filter(s => s.id !== row.id)
    availableStudents.value.push(row)
  } catch (error) {
    ElMessage.error('移除失败')
  }
}

const handleDelete = async (row) => {
  try {
    await deleteCourseApi(row.id)
    ElMessage.success('删除成功')
    fetchCourses()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(() => {
  fetchCourses()
  fetchSemesters()
  fetchTeachers()
})
</script>

<style scoped>
</style>
