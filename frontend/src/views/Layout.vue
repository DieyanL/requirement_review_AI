<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="layout-aside">
      <div class="logo-container" @click="goHome">
        <img src="@/assets/logo.svg" class="logo-img" alt="logo" v-if="false" />
        <span v-show="!isCollapse" class="logo-text">需求分析系统</span>
      </div>

      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :collapse-transition="false"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409eff"
        router
      >
        <template v-for="item in menuItems" :key="item.path">
          <!-- 单级菜单 -->
          <el-menu-item v-if="!item.children" :index="item.path">
            <el-icon><component :is="item.icon" /></el-icon>
            <template #title>{{ item.title }}</template>
          </el-menu-item>

          <!-- 多级菜单 -->
          <el-sub-menu v-else :index="item.path">
            <template #title>
              <el-icon><component :is="item.icon" /></el-icon>
              <span>{{ item.title }}</span>
            </template>
            <el-menu-item
              v-for="child in item.children"
              :key="child.path"
              :index="child.path"
            >
              <el-icon><component :is="child.icon" /></el-icon>
              <template #title>{{ child.title }}</template>
            </el-menu-item>
          </el-sub-menu>
        </template>
      </el-menu>
    </el-aside>

    <!-- 右侧主体 -->
    <el-container>
      <!-- 顶部导航 -->
      <el-header class="layout-header">
        <div class="header-left">
          <el-icon
            class="collapse-btn"
            @click="isCollapse = !isCollapse"
          >
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentTitle">{{ currentTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="header-right">
          <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="mr-10">
            <el-icon :size="20" style="cursor: pointer" @click="$router.push('/notifications')">
              <Bell />
            </el-icon>
          </el-badge>

          <el-dropdown trigger="click" @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="32" icon="UserFilled" />
              <span class="username">{{ userStore.realName || userStore.username }}</span>
              <el-tag size="small" :type="roleTagType">{{ userStore.roleLabel }}</el-tag>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人信息</el-dropdown-item>
                <el-dropdown-item command="password">修改密码</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 内容区 -->
      <el-main class="layout-main">
        <router-view />
      </el-main>
    </el-container>

    <!-- 修改密码弹窗 -->
    <el-dialog v-model="passwordDialogVisible" title="修改密码" width="450px">
      <el-form ref="passwordFormRef" :model="passwordForm" :rules="passwordRules" label-width="80px">
        <el-form-item label="旧密码" prop="oldPassword">
          <el-input v-model="passwordForm.oldPassword" type="password" show-password />
        </el-form-item>
        <el-form-item label="新密码" prop="newPassword">
          <el-input v-model="passwordForm.newPassword" type="password" show-password />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="passwordForm.confirmPassword" type="password" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="passwordDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleChangePassword">确认修改</el-button>
      </template>
    </el-dialog>
  </el-container>
</template>

<script setup>
import { ref, computed, reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Fold, Expand, Bell, HomeFilled, Reading, Upload,
  Document, Trophy, UserFilled, FolderOpened,
  EditPen, Share, DataAnalysis, TrendCharts,
  User, Calendar, Notebook, School,
  Setting, MagicStick
} from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { updatePasswordApi } from '@/api'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const isCollapse = ref(false)
const passwordDialogVisible = ref(false)
const passwordFormRef = ref(null)
const unreadCount = ref(0)

const activeMenu = computed(() => {
  // 如果是子菜单路径，返回父级 path 以展开子菜单
  const path = route.path
  const teacherSubMenus = ['/teacher/ai-review-config', '/teacher/ai-review-execute']
  if (teacherSubMenus.includes(path)) return path
  return path
})
const currentTitle = computed(() => route.meta?.title || '')

const roleTagType = computed(() => {
  const map = { student: 'success', teacher: 'warning', admin: 'danger' }
  return map[userStore.role] || 'info'
})

const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.newPassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  oldPassword: [{ required: true, message: '请输入旧密码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度为6-20位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

// 菜单配置
const studentMenus = [
  { path: '/dashboard', title: '首页', icon: 'HomeFilled' },
  { path: '/courses', title: '我的课程', icon: 'Reading' },
  { path: '/submit', title: '提交作业', icon: 'Upload' },
  { path: '/my-submissions', title: '我的提交', icon: 'Document' },
  { path: '/my-scores', title: '我的成绩', icon: 'Trophy' },
  { path: '/group-info', title: '分组信息', icon: 'UserFilled' },
  { path: '/notifications', title: '通知列表', icon: 'Bell' }
]

const teacherMenus = [
  { path: '/teacher/dashboard', title: '首页', icon: 'HomeFilled' },
  { path: '/teacher/courses', title: '我的课程', icon: 'Reading' },
  { path: '/teacher/review', title: '评阅作业', icon: 'EditPen' },
  { path: '/teacher/group-review', title: '分组评分', icon: 'Share' },
  { path: '/teacher/scores', title: '成绩管理', icon: 'DataAnalysis' },
  { path: '/teacher/project-stats', title: '项目统计', icon: 'TrendCharts' },
  {
    path: 'ai-review',
    title: 'AI评阅',
    icon: 'MagicStick',
    children: [
      { path: '/teacher/ai-review-config', title: '评分配置', icon: 'Setting' },
      { path: '/teacher/ai-review-execute', title: '评阅执行', icon: 'MagicStick' }
    ]
  },
  { path: '/notifications', title: '通知列表', icon: 'Bell' }
]

const adminMenus = [
  { path: '/admin/dashboard', title: '首页', icon: 'HomeFilled' },
  { path: '/admin/users', title: '用户管理', icon: 'User' },
  { path: '/admin/semesters', title: '学期管理', icon: 'Calendar' },
  { path: '/admin/courses', title: '课程管理', icon: 'Notebook' }
]

const menuItems = computed(() => {
  const map = { student: studentMenus, teacher: teacherMenus, admin: adminMenus }
  return map[userStore.role] || []
})

const goHome = () => {
  const homeMap = { student: '/dashboard', teacher: '/teacher/dashboard', admin: '/admin/dashboard' }
  router.push(homeMap[userStore.role] || '/')
}

const handleCommand = (command) => {
  switch (command) {
    case 'profile':
      ElMessage.info('个人信息功能开发中')
      break
    case 'password':
      passwordForm.oldPassword = ''
      passwordForm.newPassword = ''
      passwordForm.confirmPassword = ''
      passwordDialogVisible.value = true
      break
    case 'logout':
      ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        userStore.logout()
        router.push('/login')
        ElMessage.success('已退出登录')
      }).catch(() => {})
      break
  }
}

const handleChangePassword = async () => {
  const valid = await passwordFormRef.value.validate().catch(() => false)
  if (!valid) return

  try {
    await updatePasswordApi({
      oldPassword: passwordForm.oldPassword,
      newPassword: passwordForm.newPassword
    })
    ElMessage.success('密码修改成功，请重新登录')
    passwordDialogVisible.value = false
    userStore.logout()
    router.push('/login')
  } catch (error) {
    ElMessage.error(error.message || '修改失败')
  }
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.layout-aside {
  background-color: #304156;
  overflow: hidden;
  transition: width 0.3s;
}

.logo-container {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo-text {
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  white-space: nowrap;
}

.layout-header {
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  height: 60px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 15px;
}

.collapse-btn {
  font-size: 20px;
  cursor: pointer;
  color: #606266;
}

.collapse-btn:hover {
  color: #409eff;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
}

.user-info:hover {
  background: #f5f7fa;
}

.username {
  font-size: 14px;
  color: #303133;
}

.layout-main {
  background: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}

/* Element Plus menu overrides */
:deep(.el-menu) {
  border-right: none;
}

:deep(.el-menu--collapse) {
  width: 64px;
}
</style>
