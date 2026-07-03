import { createRouter, createWebHistory } from 'vue-router'
import NProgress from 'nprogress'
import { useUserStore } from '@/stores/user'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/Login.vue'),
      meta: { title: '登录', noAuth: true }
    },
    {
      path: '/',
      component: () => import('@/views/Layout.vue'),
      redirect: '/dashboard',
      children: [
        // 学生端路由
        {
          path: 'dashboard',
          name: 'StudentDashboard',
          component: () => import('@/views/student/StudentDashboard.vue'),
          meta: { title: '首页', icon: 'HomeFilled', roles: ['student'] }
        },
        {
          path: 'courses',
          name: 'StudentCourses',
          component: () => import('@/views/student/StudentCourses.vue'),
          meta: { title: '我的课程', icon: 'Reading', roles: ['student'] }
        },
        {
          path: 'courses/:courseId/projects',
          name: 'StudentProjects',
          component: () => import('@/views/student/StudentProjects.vue'),
          meta: { title: '项目列表', icon: 'FolderOpened', roles: ['student'] }
        },
        {
          path: 'submit',
          name: 'SubmitAssignment',
          component: () => import('@/views/student/SubmitAssignment.vue'),
          meta: { title: '提交作业', icon: 'Upload', roles: ['student'] }
        },
        {
          path: 'my-submissions',
          name: 'MySubmissions',
          component: () => import('@/views/student/MySubmissions.vue'),
          meta: { title: '我的提交', icon: 'Document', roles: ['student'] }
        },
        {
          path: 'my-scores',
          name: 'MyScores',
          component: () => import('@/views/student/MyScores.vue'),
          meta: { title: '我的成绩', icon: 'Trophy', roles: ['student'] }
        },
        {
          path: 'group-info',
          name: 'GroupInfo',
          component: () => import('@/views/student/GroupInfo.vue'),
          meta: { title: '分组信息', icon: 'UserFilled', roles: ['student'] }
        },
        {
          path: 'notifications',
          name: 'Notifications',
          component: () => import('@/views/student/Notifications.vue'),
          meta: { title: '通知列表', icon: 'Bell', roles: ['student', 'teacher'] }
        },

        // 教师端路由
        {
          path: 'teacher/dashboard',
          name: 'TeacherDashboard',
          component: () => import('@/views/teacher/TeacherDashboard.vue'),
          meta: { title: '教师首页', icon: 'HomeFilled', roles: ['teacher'] }
        },
        {
          path: 'teacher/courses',
          name: 'TeacherCourses',
          component: () => import('@/views/teacher/TeacherCourses.vue'),
          meta: { title: '我的课程', icon: 'Reading', roles: ['teacher'] }
        },
        {
          path: 'teacher/review',
          name: 'ReviewAssignments',
          component: () => import('@/views/teacher/ReviewAssignments.vue'),
          meta: { title: '评阅作业', icon: 'EditPen', roles: ['teacher'] }
        },
        {
          path: 'teacher/group-review',
          name: 'GroupReview',
          component: () => import('@/views/teacher/GroupReview.vue'),
          meta: { title: '分组评分', icon: 'Share', roles: ['teacher'] }
        },
        {
          path: 'teacher/scores',
          name: 'ScoreManagement',
          component: () => import('@/views/teacher/ScoreManagement.vue'),
          meta: { title: '成绩管理', icon: 'DataAnalysis', roles: ['teacher'] }
        },
        {
          path: 'teacher/project-stats',
          name: 'ProjectStats',
          component: () => import('@/views/teacher/ProjectStats.vue'),
          meta: { title: '项目统计', icon: 'TrendCharts', roles: ['teacher'] }
        },
        {
          path: 'teacher/ai-review-config',
          name: 'AIReviewConfig',
          component: () => import('@/views/teacher/AIReviewConfig.vue'),
          meta: { title: 'AI评阅配置', icon: 'Setting', roles: ['teacher'] }
        },
        {
          path: 'teacher/ai-review-execute',
          name: 'AIReviewExecute',
          component: () => import('@/views/teacher/AIReviewExecute.vue'),
          meta: { title: 'AI评阅执行', icon: 'MagicStick', roles: ['teacher'] }
        },

        // 管理员端路由
        {
          path: 'admin/dashboard',
          name: 'AdminDashboard',
          component: () => import('@/views/admin/AdminDashboard.vue'),
          meta: { title: '管理员首页', icon: 'HomeFilled', roles: ['admin'] }
        },
        {
          path: 'admin/users',
          name: 'UserManagement',
          component: () => import('@/views/admin/UserManagement.vue'),
          meta: { title: '用户管理', icon: 'User', roles: ['admin'] }
        },
        {
          path: 'admin/semesters',
          name: 'SemesterManagement',
          component: () => import('@/views/admin/SemesterManagement.vue'),
          meta: { title: '学期管理', icon: 'Calendar', roles: ['admin'] }
        },
        {
          path: 'admin/courses',
          name: 'CourseManagement',
          component: () => import('@/views/admin/CourseManagement.vue'),
          meta: { title: '课程管理', icon: 'Notebook', roles: ['admin'] }
        }
      ]
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'NotFound',
      component: () => import('@/views/NotFound.vue'),
      meta: { title: '404', noAuth: true }
    }
  ]
})

// 路由守卫
router.beforeEach((to, from, next) => {
  NProgress.start()

  const userStore = useUserStore()

  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 需求分析课程作业系统` : '需求分析课程作业提交及在线评改系统'

  // 不需要认证的页面直接放行
  if (to.meta.noAuth) {
    NProgress.done()
    next()
    return
  }

  // 未登录跳转到登录页
  if (!userStore.isLoggedIn) {
    NProgress.done()
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }

  // 角色权限检查
  if (to.meta.roles && !to.meta.roles.includes(userStore.role)) {
    NProgress.done()
    // 根据角色跳转到对应首页
    const roleRoutes = {
      student: '/dashboard',
      teacher: '/teacher/dashboard',
      admin: '/admin/dashboard'
    }
    next(roleRoutes[userStore.role] || '/login')
    return
  }

  next()
})

router.afterEach(() => {
  NProgress.done()
})

export default router
