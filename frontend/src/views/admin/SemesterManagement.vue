<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">学期管理</h2>
      <el-button type="primary" @click="openCreateDialog">新增学期</el-button>
    </div>

    <div class="card-container">
      <el-table :data="semesterList" v-loading="loading" style="width: 100%">
        <el-table-column prop="name" label="学期名称" min-width="180" />
        <el-table-column prop="startDate" label="开始日期" width="130" />
        <el-table-column prop="endDate" label="结束日期" width="130" />
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'active'" type="success" size="small">进行中</el-tag>
            <el-tag v-else-if="row.status === 'upcoming'" type="warning" size="small">未开始</el-tag>
            <el-tag v-else type="info" size="small">已结束</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="是否当前" width="100" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.isCurrent" type="primary" size="small">当前学期</el-tag>
            <span v-else style="color: #c0c4cc">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="courseCount" label="课程数" width="80" align="center" />
        <el-table-column prop="studentCount" label="学生数" width="80" align="center" />
        <el-table-column prop="createTime" label="创建时间" width="160" />
        <el-table-column label="操作" width="200" align="center" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button
              v-if="!row.isCurrent"
              text
              type="success"
              size="small"
              @click="setCurrent(row)"
            >
              设为当前
            </el-button>
            <el-popconfirm title="确定删除该学期吗？" @confirm="handleDelete(row)">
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
          @change="fetchSemesters"
        />
      </div>
    </div>

    <!-- 新增/编辑学期弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑学期' : '新增学期'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form ref="semesterFormRef" :model="semesterForm" :rules="semesterRules" label-width="100px">
        <el-form-item label="学期名称" prop="name">
          <el-input v-model="semesterForm.name" placeholder="如：2024-2025学年第一学期" />
        </el-form-item>
        <el-form-item label="开始日期" prop="startDate">
          <el-date-picker
            v-model="semesterForm.startDate"
            type="date"
            placeholder="选择开始日期"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="结束日期" prop="endDate">
          <el-date-picker
            v-model="semesterForm.endDate"
            type="date"
            placeholder="选择结束日期"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="semesterForm.status">
            <el-radio value="upcoming">未开始</el-radio>
            <el-radio value="active">进行中</el-radio>
            <el-radio value="finished">已结束</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="设为当前">
          <el-switch v-model="semesterForm.isCurrent" active-text="是" inactive-text="否" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSaveSemester">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getSemestersApi, createSemesterApi, updateSemesterApi, deleteSemesterApi } from '@/api'

const loading = ref(false)
const semesterList = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const semesterFormRef = ref(null)

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const semesterForm = reactive({
  id: '',
  name: '',
  startDate: '',
  endDate: '',
  status: 'upcoming',
  isCurrent: false
})

const semesterRules = {
  name: [{ required: true, message: '请输入学期名称', trigger: 'blur' }],
  startDate: [{ required: true, message: '请选择开始日期', trigger: 'change' }],
  endDate: [{ required: true, message: '请选择结束日期', trigger: 'change' }]
}

const fetchSemesters = async () => {
  loading.value = true
  try {
    const res = await getSemestersApi({
      page: pagination.page,
      size: pagination.size
    })
    semesterList.value = res.data.records || []
    pagination.total = res.data.total || 0
  } catch (error) {
    console.error('获取学期列表失败:', error)
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  Object.assign(semesterForm, {
    id: '',
    name: '',
    startDate: '',
    endDate: '',
    status: 'upcoming',
    isCurrent: false
  })
}

const openCreateDialog = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  isEdit.value = true
  Object.assign(semesterForm, {
    id: row.id,
    name: row.name,
    startDate: row.startDate,
    endDate: row.endDate,
    status: row.status,
    isCurrent: row.isCurrent
  })
  dialogVisible.value = true
}

const handleSaveSemester = async () => {
  const valid = await semesterFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (isEdit.value) {
      await updateSemesterApi(semesterForm.id, {
        name: semesterForm.name,
        startDate: semesterForm.startDate,
        endDate: semesterForm.endDate,
        status: semesterForm.status,
        isCurrent: semesterForm.isCurrent
      })
      ElMessage.success('学期更新成功')
    } else {
      await createSemesterApi({
        name: semesterForm.name,
        startDate: semesterForm.startDate,
        endDate: semesterForm.endDate,
        status: semesterForm.status,
        isCurrent: semesterForm.isCurrent
      })
      ElMessage.success('学期创建成功')
    }
    dialogVisible.value = false
    fetchSemesters()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

const setCurrent = async (row) => {
  try {
    await updateSemesterApi(row.id, { isCurrent: true })
    ElMessage.success(`已将"${row.name}"设为当前学期`)
    fetchSemesters()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const handleDelete = async (row) => {
  try {
    await deleteSemesterApi(row.id)
    ElMessage.success('删除成功')
    fetchSemesters()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(() => {
  fetchSemesters()
})
</script>

<style scoped>
</style>
