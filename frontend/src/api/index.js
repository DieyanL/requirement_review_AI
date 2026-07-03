import request from './request'

// ========== 认证相关 ==========
export const loginApi = (data) => request.post('/auth/login', data)
export const getUserInfoApi = () => request.get('/auth/userinfo')
export const updatePasswordApi = (data) => request.put('/auth/password', data)

// ========== 学生端接口 ==========
export const getStudentDashboardApi = () => request.get('/student/dashboard')
export const getStudentCoursesApi = (params) => request.get('/student/courses', { params })
export const getCourseProjectsApi = (courseId) => request.get(`/student/courses/${courseId}/projects`)
export const submitAssignmentApi = (data) => request.post('/student/submissions', data, {
  headers: { 'Content-Type': 'multipart/form-data' }
})
export const getMySubmissionsApi = (params) => request.get('/student/submissions', { params })
export const getSubmissionDetailApi = (id) => request.get(`/student/submissions/${id}`)
export const updateSubmissionApi = (id, data) => request.put(`/student/submissions/${id}`, data, {
  headers: { 'Content-Type': 'multipart/form-data' }
})
export const deleteSubmissionApi = (id) => request.delete(`/student/submissions/${id}`)
export const getMyScoresApi = (params) => request.get('/student/scores', { params })
export const getGroupInfoApi = (courseId) => request.get(`/student/groups/${courseId}`)
export const submitPeerReviewApi = (data) => request.post('/student/peer-review', data)
export const getNotificationsApi = (params) => request.get('/student/notifications', { params })
export const markNotificationReadApi = (id) => request.put(`/student/notifications/${id}/read`)

// ========== 教师端接口 ==========
export const getTeacherDashboardApi = () => request.get('/teacher/dashboard')
export const getTeacherCoursesApi = (params) => request.get('/teacher/courses', { params })
export const getPendingReviewsApi = (params) => request.get('/teacher/reviews/pending', { params })
export const getReviewDetailApi = (submissionId) => request.get(`/teacher/reviews/${submissionId}`)
export const submitReviewApi = (data) => request.post('/teacher/reviews', data)
export const updateReviewApi = (id, data) => request.put(`/teacher/reviews/${id}`, data)
export const getGroupListApi = (courseId) => request.get(`/teacher/groups/${courseId}`)
export const submitGroupScoreApi = (data) => request.post('/teacher/group-scores', data)
export const updateGroupScoreApi = (id, data) => request.put(`/teacher/group-scores/${id}`, data)
export const getScoreListApi = (params) => request.get('/teacher/scores', { params })
export const updateScoreApi = (id, data) => request.put(`/teacher/scores/${id}`, data)
export const exportScoresApi = (params) => request.get('/teacher/scores/export', { params, responseType: 'blob' })
export const getProjectStatsApi = (params) => request.get('/teacher/project-stats', { params })

// ========== 管理员端接口 ==========
export const getAdminDashboardApi = () => request.get('/admin/dashboard')
export const getUsersApi = (params) => request.get('/admin/users', { params })
export const createUserApi = (data) => request.post('/admin/users', data)
export const updateUserApi = (id, data) => request.put(`/admin/users/${id}`, data)
export const deleteUserApi = (id) => request.delete(`/admin/users/${id}`)
export const resetPasswordApi = (id) => request.put(`/admin/users/${id}/reset-password`)
export const getSemestersApi = (params) => request.get('/admin/semesters', { params })
export const createSemesterApi = (data) => request.post('/admin/semesters', data)
export const updateSemesterApi = (id, data) => request.put(`/admin/semesters/${id}`, data)
export const deleteSemesterApi = (id) => request.delete(`/admin/semesters/${id}`)
export const getCoursesApi = (params) => request.get('/admin/courses', { params })
export const createCourseApi = (data) => request.post('/admin/courses', data)
export const updateCourseApi = (id, data) => request.put(`/admin/courses/${id}`, data)
export const deleteCourseApi = (id) => request.delete(`/admin/courses/${id}`)
export const assignTeacherApi = (data) => request.post('/admin/courses/assign-teacher', data)
export const getStudentsByCourseApi = (courseId) => request.get(`/admin/courses/${courseId}/students`)
export const addStudentToCourseApi = (data) => request.post('/admin/courses/add-student', data)

// ========== AI评阅相关 ==========
// AI评分配置
export const getAIReviewConfigsApi = (params) => request.get('/ai-review/configs', { params })
export const createAIReviewConfigApi = (data) => request.post('/ai-review/configs', data)
export const getAIReviewConfigDetailApi = (id) => request.get(`/ai-review/configs/${id}`)
export const updateAIReviewConfigApi = (id, data) => request.put(`/ai-review/configs/${id}`, data)
export const deleteAIReviewConfigApi = (id) => request.delete(`/ai-review/configs/${id}`)

// AI评分点
export const getAIRubricItemsApi = (configId) => request.get(`/ai-review/configs/${configId}/items`)
export const addAIRubricItemApi = (configId, data) => request.post(`/ai-review/configs/${configId}/items`, data)
export const updateAIRubricItemApi = (id, data) => request.put(`/ai-review/items/${id}`, data)
export const deleteAIRubricItemApi = (id) => request.delete(`/ai-review/items/${id}`)
export const validateWeightsApi = (configId) => request.post(`/ai-review/configs/${configId}/validate`)

// AI评阅执行
export const executeAIReviewApi = (submissionId, data) => request.post(`/ai-review/execute/${submissionId}`, data)
export const batchExecuteAIReviewApi = (data) => request.post('/ai-review/batch-execute', data)
export const getAIReviewResultApi = (submissionId) => request.get(`/ai-review/results/${submissionId}`)
export const getAIReviewResultsApi = (params) => request.get('/ai-review/results', { params })
export const adoptAIReviewApi = (id) => request.post(`/ai-review/results/${id}/adopt`)
