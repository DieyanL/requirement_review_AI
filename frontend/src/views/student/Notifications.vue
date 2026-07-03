<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">通知列表</h2>
      <el-button type="primary" @click="markAllRead" :disabled="unreadCount === 0">
        全部标记为已读
      </el-button>
    </div>

    <div class="card-container">
      <el-table :data="notificationList" v-loading="loading" style="width: 100%" @row-click="handleRowClick">
        <el-table-column label="" width="50" align="center">
          <template #default="{ row }">
            <div class="unread-dot" v-if="!row.read"></div>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="标题" min-width="250">
          <template #default="{ row }">
            <span :style="{ fontWeight: row.read ? 'normal' : 'bold' }">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="120" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.type === 'assignment'" type="warning" size="small">作业通知</el-tag>
            <el-tag v-else-if="row.type === 'review'" type="success" size="small">评阅通知</el-tag>
            <el-tag v-else-if="row.type === 'group'" type="primary" size="small">分组通知</el-tag>
            <el-tag v-else-if="row.type === 'system'" type="info" size="small">系统通知</el-tag>
            <el-tag v-else size="small">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="时间" width="160" />
        <el-table-column label="操作" width="100" align="center" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="!row.read"
              text
              type="primary"
              size="small"
              @click.stop="markRead(row)"
            >
              标记已读
            </el-button>
            <span v-else style="color: #c0c4cc; font-size: 12px">已读</span>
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
          @change="fetchNotifications"
        />
      </div>
    </div>

    <!-- 通知详情弹窗 -->
    <el-dialog v-model="detailVisible" title="通知详情" width="600px">
      <div v-if="currentNotification">
        <h3>{{ currentNotification.title }}</h3>
        <div class="notice-meta mt-10">
          <el-tag v-if="currentNotification.type === 'assignment'" type="warning" size="small">作业通知</el-tag>
          <el-tag v-else-if="currentNotification.type === 'review'" type="success" size="small">评阅通知</el-tag>
          <el-tag v-else-if="currentNotification.type === 'group'" type="primary" size="small">分组通知</el-tag>
          <el-tag v-else-if="currentNotification.type === 'system'" type="info" size="small">系统通知</el-tag>
          <span style="color: #909399; margin-left: 10px">{{ currentNotification.createTime }}</span>
        </div>
        <el-divider />
        <div class="notice-body" v-html="currentNotification.content || '暂无内容'"></div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getNotificationsApi, markNotificationReadApi } from '@/api'

const loading = ref(false)
const notificationList = ref([])
const detailVisible = ref(false)
const currentNotification = ref(null)
const unreadCount = ref(0)

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const fetchNotifications = async () => {
  loading.value = true
  try {
    const res = await getNotificationsApi({
      page: pagination.page,
      size: pagination.size
    })
    notificationList.value = res.data.records || []
    pagination.total = res.data.total || 0
    unreadCount.value = res.data.unreadCount || 0
  } catch (error) {
    console.error('获取通知列表失败:', error)
  } finally {
    loading.value = false
  }
}

const handleRowClick = (row) => {
  currentNotification.value = row
  detailVisible.value = true

  if (!row.read) {
    markRead(row)
  }
}

const markRead = async (row) => {
  try {
    await markNotificationReadApi(row.id)
    row.read = true
    unreadCount.value = Math.max(0, unreadCount.value - 1)
  } catch (error) {
    console.error('标记已读失败:', error)
  }
}

const markAllRead = async () => {
  try {
    // 批量标记已读
    const unreadIds = notificationList.value.filter(n => !n.read).map(n => n.id)
    for (const id of unreadIds) {
      await markNotificationReadApi(id)
    }
    notificationList.value.forEach(n => n.read = true)
    unreadCount.value = 0
    ElMessage.success('已全部标记为已读')
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

onMounted(() => {
  fetchNotifications()
})
</script>

<style scoped>
.unread-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #f56c6c;
}

.notice-meta {
  display: flex;
  align-items: center;
}

.notice-body {
  line-height: 1.8;
  color: #606266;
  min-height: 100px;
}
</style>
