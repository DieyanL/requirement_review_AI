<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">用户管理</h2>
      <el-button type="primary" @click="openCreateDialog">新增用户</el-button>
    </div>

    <div class="search-bar">
      <el-select v-model="searchForm.role" placeholder="用户角色" clearable style="width: 140px" @change="fetchUsers">
        <el-option label="学生" value="student" />
        <el-option label="教师" value="teacher" />
      </el-select>
      <el-input
        v-model="searchForm.keyword"
        placeholder="搜索用户名/姓名/学号"
        clearable
        style="width: 240px"
        @keyup.enter="fetchUsers"
      />
      <el-button type="primary" @click="fetchUsers">搜索</el-button>
    </div>

    <div class="card-container">
      <el-table :data="userList" v-loading="loading" style="width: 100%">
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="realName" label="姓名" width="100" />
        <el-table-column label="角色" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.role === 'student'" type="success" size="small">学生</el-tag>
            <el-tag v-else-if="row.role === 'teacher'" type="warning" size="small">教师</el-tag>
            <el-tag v-else-if="row.role === 'admin'" type="danger" size="small">管理员</el-tag>
          </template>
        </el-table-column>
        <el-table-column v-if="searchForm.role === 'student' || !searchForm.role" prop="studentNo" label="学号" width="130" />
        <el-table-column prop="email" label="邮箱" width="180" />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.status === 'active'" type="success" size="small">正常</el-tag>
            <el-tag v-else type="danger" size="small">禁用</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="创建时间" width="160" />
        <el-table-column label="操作" width="220" align="center" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button text type="warning" size="small" @click="handleResetPassword(row)">重置密码</el-button>
            <el-popconfirm title="确定删除该用户吗？" @confirm="handleDelete(row)">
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
          @change="fetchUsers"
        />
      </div>
    </div>

    <!-- 新增/编辑用户弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑用户' : '新增用户'"
      width="550px"
      :close-on-click-modal="false"
    >
      <el-form ref="userFormRef" :model="userForm" :rules="userRules" label-width="90px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="userForm.username" :disabled="isEdit" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item v-if="!isEdit" label="密码" prop="password">
          <el-input v-model="userForm.password" type="password" show-password placeholder="请输入密码" />
        </el-form-item>
        <el-form-item label="姓名" prop="realName">
          <el-input v-model="userForm.realName" placeholder="请输入真实姓名" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-radio-group v-model="userForm.role" :disabled="isEdit">
            <el-radio value="student">学生</el-radio>
            <el-radio value="teacher">教师</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="userForm.role === 'student'" label="学号" prop="studentNo">
          <el-input v-model="userForm.studentNo" placeholder="请输入学号" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="userForm.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="userForm.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch
            v-model="userForm.status"
            :active-value="'active'"
            :inactive-value="'disabled'"
            active-text="正常"
            inactive-text="禁用"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSaveUser">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getUsersApi, createUserApi, updateUserApi, deleteUserApi, resetPasswordApi } from '@/api'

const loading = ref(false)
const userList = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const userFormRef = ref(null)

const searchForm = reactive({
  role: '',
  keyword: ''
})

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const userForm = reactive({
  id: '',
  username: '',
  password: '',
  realName: '',
  role: 'student',
  studentNo: '',
  email: '',
  phone: '',
  status: 'active'
})

const userRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur', min: 6 }],
  realName: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
  studentNo: [{ required: true, message: '请输入学号', trigger: 'blur' }]
}

const fetchUsers = async () => {
  loading.value = true
  try {
    const res = await getUsersApi({
      ...searchForm,
      page: pagination.page,
      size: pagination.size
    })
    userList.value = res.data.records || []
    pagination.total = res.data.total || 0
  } catch (error) {
    console.error('获取用户列表失败:', error)
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  Object.assign(userForm, {
    id: '',
    username: '',
    password: '',
    realName: '',
    role: 'student',
    studentNo: '',
    email: '',
    phone: '',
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
  Object.assign(userForm, {
    id: row.id,
    username: row.username,
    password: '',
    realName: row.realName,
    role: row.role,
    studentNo: row.studentNo || '',
    email: row.email || '',
    phone: row.phone || '',
    status: row.status
  })
  dialogVisible.value = true
}

const handleSaveUser = async () => {
  const valid = await userFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (isEdit.value) {
      await updateUserApi(userForm.id, {
        realName: userForm.realName,
        studentNo: userForm.studentNo,
        email: userForm.email,
        phone: userForm.phone,
        status: userForm.status
      })
      ElMessage.success('用户更新成功')
    } else {
      await createUserApi({
        username: userForm.username,
        password: userForm.password,
        realName: userForm.realName,
        role: userForm.role,
        studentNo: userForm.studentNo,
        email: userForm.email,
        phone: userForm.phone
      })
      ElMessage.success('用户创建成功')
    }
    dialogVisible.value = false
    fetchUsers()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  } finally {
    submitting.value = false
  }
}

const handleResetPassword = (row) => {
  ElMessageBox.confirm(`确定重置用户"${row.realName}"的密码吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await resetPasswordApi(row.id)
      ElMessage.success('密码已重置')
    } catch (error) {
      ElMessage.error('重置失败')
    }
  }).catch(() => {})
}

const handleDelete = async (row) => {
  try {
    await deleteUserApi(row.id)
    ElMessage.success('删除成功')
    fetchUsers()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
</style>
