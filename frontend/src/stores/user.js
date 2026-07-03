import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { loginApi, getUserInfoApi } from '@/api'

export const useUserStore = defineStore('user', () => {
  // 状态
  const token = ref(localStorage.getItem('token') || '')
  const userId = ref('')
  const username = ref('')
  const realName = ref('')
  const role = ref('') // 'student' | 'teacher' | 'admin'
  const avatar = ref('')
  const permissions = ref([])

  // 计算属性
  const isLoggedIn = computed(() => !!token.value)
  const isStudent = computed(() => role.value === 'student')
  const isTeacher = computed(() => role.value === 'teacher')
  const isAdmin = computed(() => role.value === 'admin')

  // 角色中文映射
  const roleLabel = computed(() => {
    const map = { student: '学生', teacher: '教师', admin: '管理员' }
    return map[role.value] || ''
  })

  // 方法
  const login = async (loginForm) => {
    const res = await loginApi(loginForm)
    token.value = res.data.token
    localStorage.setItem('token', res.data.token)
    // 获取用户信息
    await fetchUserInfo()
  }

  const fetchUserInfo = async () => {
    const res = await getUserInfoApi()
    const user = res.data
    userId.value = user.id
    username.value = user.username
    realName.value = user.realName
    role.value = user.role
    avatar.value = user.avatar || ''
    permissions.value = user.permissions || []
  }

  const logout = () => {
    token.value = ''
    userId.value = ''
    username.value = ''
    realName.value = ''
    role.value = ''
    avatar.value = ''
    permissions.value = []
    localStorage.removeItem('token')
  }

  return {
    token, userId, username, realName, role, avatar, permissions,
    isLoggedIn, isStudent, isTeacher, isAdmin, roleLabel,
    login, fetchUserInfo, logout
  }
}, {
  persist: {
    key: 'user-store',
    storage: localStorage,
    pick: ['token', 'userId', 'username', 'realName', 'role', 'avatar']
  }
})
