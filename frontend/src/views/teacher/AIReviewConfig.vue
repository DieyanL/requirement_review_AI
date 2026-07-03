<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">AI 评分配置管理</h2>
    </div>

    <!-- 顶部筛选 -->
    <div class="search-bar">
      <el-select v-model="filterType" placeholder="作业类型" clearable style="width: 180px" @change="fetchConfigs">
        <el-option
          v-for="item in assignmentTypes"
          :key="item.value"
          :label="item.label"
          :value="item.value"
        />
      </el-select>
      <el-select v-model="filterCourseId" placeholder="选择课程" clearable style="width: 200px" @change="fetchConfigs">
        <el-option
          v-for="course in courseOptions"
          :key="course.id"
          :label="course.courseName"
          :value="course.id"
        />
      </el-select>
      <el-button type="primary" class="ai-btn" @click="openCreateDialog">
        <el-icon><Plus /></el-icon>
        新建方案
      </el-button>
    </div>

    <el-row :gutter="20" class="config-main">
      <!-- 左侧：配置方案列表 -->
      <el-col :span="8">
        <div class="card-container config-list-card">
          <div class="card-header">
            <span>配置方案列表</span>
            <span class="card-count">共 {{ configList.length }} 个</span>
          </div>
          <div v-loading="configLoading" class="config-list-wrap">
            <template v-if="configList.length > 0">
              <div
                v-for="item in configList"
                :key="item.id"
                class="config-card"
                :class="{ active: selectedConfig?.id === item.id }"
                @click="selectConfig(item)"
              >
                <div class="config-card-header">
                  <span class="config-name">{{ item.name }}</span>
                  <el-tag :type="item.enabled ? 'success' : 'info'" size="small">
                    {{ item.enabled ? '启用' : '禁用' }}
                  </el-tag>
                </div>
                <div class="config-card-body">
                  <div class="config-info">
                    <span class="info-item">
                      <el-icon><Document /></el-icon>
                      {{ getTypeLabel(item.assignmentType) }}
                    </span>
                    <span class="info-item">
                      <el-icon><List /></el-icon>
                      {{ item.itemCount ?? 0 }} 个评分点
                    </span>
                    <span class="info-item">
                      <el-icon><Trophy /></el-icon>
                      总分 {{ item.totalScore ?? 100 }}
                    </span>
                  </div>
                </div>
                <div class="config-card-actions">
                  <el-button text type="primary" size="small" @click.stop="openEditDialog(item)">
                    <el-icon><Edit /></el-icon>
                  </el-button>
                  <el-button text type="danger" size="small" @click.stop="handleDelete(item)">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                  <el-switch
                    :model-value="item.enabled"
                    size="small"
                    @click.stop
                    @change="toggleEnabled(item)"
                  />
                </div>
              </div>
            </template>
            <el-empty v-else description="暂无配置方案，请点击「新建方案」创建" :image-size="100" />
          </div>
        </div>
      </el-col>

      <!-- 右侧：评分点管理 -->
      <el-col :span="16">
        <div class="card-container rubric-list-card">
          <div class="card-header">
            <span>{{ selectedConfig ? `评分点管理 - ${selectedConfig.name}` : '请选择左侧配置方案' }}</span>
            <el-button
              v-if="selectedConfig"
              type="primary"
              size="small"
              class="ai-btn"
              @click="openAddItemDialog"
            >
              <el-icon><Plus /></el-icon>
              添加评分点
            </el-button>
          </div>

          <!-- 权重校验提示 -->
          <el-alert
            v-if="selectedConfig && !weightValid"
            :title="`权重校验不通过：当前评分点权重之和为 ${totalWeight}%，必须等于 100%`"
            type="error"
            :closable="false"
            show-icon
            class="mb-15"
          />

          <div v-loading="itemsLoading" class="rubric-table-wrap">
            <template v-if="selectedConfig">
              <el-table
                v-if="rubricItems.length > 0"
                :data="rubricItems"
                row-key="id"
                style="width: 100%"
              >
                <el-table-column label="序号" width="60" align="center">
                  <template #default="{ $index }">{{ $index + 1 }}</template>
                </el-table-column>
                <el-table-column prop="name" label="评分点名称" min-width="140" />
                <el-table-column label="满分" width="80" align="center">
                  <template #default="{ row }">{{ row.maxScore }}</template>
                </el-table-column>
                <el-table-column label="权重" width="80" align="center">
                  <template #default="{ row }">
                    <span :class="{ 'weight-error': totalWeight !== 100 }">{{ row.weight }}%</span>
                  </template>
                </el-table-column>
                <el-table-column label="加权得分" width="90" align="center">
                  <template #default="{ row }">
                    {{ (row.maxScore * row.weight / 100).toFixed(1) }}
                  </template>
                </el-table-column>
                <el-table-column label="关键词" min-width="120">
                  <template #default="{ row }">
                    <el-tag
                      v-for="(tag, idx) in (row.keywords || [])"
                      :key="idx"
                      size="small"
                      class="mr-5"
                    >{{ tag }}</el-tag>
                    <span v-if="!row.keywords || row.keywords.length === 0" class="text-muted">-</span>
                  </template>
                </el-table-column>
                <el-table-column label="正则模式" width="100" align="center">
                  <template #default="{ row }">
                    <el-tag v-if="row.regexPattern" type="warning" size="small">已设置</el-tag>
                    <span v-else class="text-muted">-</span>
                  </template>
                </el-table-column>
                <el-table-column label="最低字数" width="85" align="center">
                  <template #default="{ row }">{{ row.minWordCount ?? '-' }}</template>
                </el-table-column>
                <el-table-column label="结构检查" width="85" align="center">
                  <template #default="{ row }">
                    <el-icon v-if="row.checkStructure" color="#67c23a"><Check /></el-icon>
                    <el-icon v-else color="#c0c4cc"><Close /></el-icon>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="120" align="center" fixed="right">
                  <template #default="{ row, $index }">
                    <el-button text type="primary" size="small" @click="openEditItemDialog(row)">编辑</el-button>
                    <el-button text type="danger" size="small" @click="handleDeleteItem(row)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
              <el-empty v-else description="暂无评分点，请点击「添加评分点」" :image-size="80" />
            </template>
            <el-empty v-else description="请先在左侧选择或创建一个配置方案" :image-size="100" />
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 新建/编辑方案弹窗 -->
    <el-dialog
      v-model="configDialogVisible"
      :title="isEdit ? '编辑方案' : '新建方案'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form ref="configFormRef" :model="configForm" :rules="configRules" label-width="100px">
        <el-form-item label="方案名称" prop="name">
          <el-input v-model="configForm.name" placeholder="请输入方案名称" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="作业类型" prop="assignmentType">
          <el-select v-model="configForm.assignmentType" placeholder="请选择作业类型" style="width: 100%">
            <el-option
              v-for="item in assignmentTypes"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="关联课程" prop="courseId">
          <el-select v-model="configForm.courseId" placeholder="请选择课程（可选）" clearable style="width: 100%">
            <el-option
              v-for="course in courseOptions"
              :key="course.id"
              :label="course.courseName"
              :value="course.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="总分设置" prop="totalScore">
          <el-input-number v-model="configForm.totalScore" :min="1" :max="1000" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="configDialogVisible = false">取消</el-button>
        <el-button type="primary" class="ai-btn" :loading="configSubmitting" @click="saveConfig">保存</el-button>
      </template>
    </el-dialog>

    <!-- 评分点编辑弹窗 -->
    <el-dialog
      v-model="itemDialogVisible"
      :title="isItemEdit ? '编辑评分点' : '添加评分点'"
      width="550px"
      :close-on-click-modal="false"
    >
      <el-form ref="itemFormRef" :model="itemForm" :rules="itemRules" label-width="100px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="itemForm.name" placeholder="如：需求规格完整性" maxlength="30" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="itemForm.description"
            type="textarea"
            :rows="2"
            placeholder="评分点详细描述"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="满分" prop="maxScore">
              <el-input-number v-model="itemForm.maxScore" :min="1" :max="configForm.totalScore || 100" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="权重(%)" prop="weight">
              <el-input-number v-model="itemForm.weight" :min="0" :max="100" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="关键词标签">
          <div class="tag-input-wrap">
            <el-tag
              v-for="(tag, idx) in itemForm.keywords"
              :key="idx"
              closable
              size="small"
              @close="removeKeyword(idx)"
              class="mr-5"
            >{{ tag }}</el-tag>
            <el-input
              v-if="tagInputVisible"
              ref="tagInputRef"
              v-model="tagInputValue"
              size="small"
              style="width: 100px"
              @blur="addKeyword"
              @keyup.enter="addKeyword"
            />
            <el-button v-else size="small" @click="showTagInput">+ 添加关键词</el-button>
          </div>
        </el-form-item>
        <el-form-item label="正则模式">
          <el-input v-model="itemForm.regexPattern" placeholder="可选，匹配特定格式内容" />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="最低字数">
              <el-input-number v-model="itemForm.minWordCount" :min="0" :step="50" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="检查结构">
              <el-switch v-model="itemForm.checkStructure" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="itemDialogVisible = false">取消</el-button>
        <el-button type="primary" class="ai-btn" :loading="itemSubmitting" @click="saveItem">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, nextTick, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus, Edit, Delete, Document, List, Trophy, Check, Close
} from '@element-plus/icons-vue'
import {
  getAIReviewConfigsApi, createAIReviewConfigApi, updateAIReviewConfigApi, deleteAIReviewConfigApi,
  getAIRubricItemsApi, addAIRubricItemApi, updateAIRubricItemApi, deleteAIRubricItemApi,
  getTeacherCoursesApi
} from '@/api'

const assignmentTypes = [
  { value: 'specification', label: '需求规格说明书' },
  { value: 'dfd', label: '数据流图' },
  { value: 'datadict', label: '数据字典' },
  { value: 'er', label: 'E-R 图' }
]

const getTypeLabel = (value) => {
  return assignmentTypes.find(t => t.value === value)?.label || value || '-'
}

// 筛选
const filterType = ref('')
const filterCourseId = ref('')
const courseOptions = ref([])

// 配置列表
const configLoading = ref(false)
const configList = ref([])
const selectedConfig = ref(null)

// 评分点
const itemsLoading = ref(false)
const rubricItems = ref([])

// 权重校验
const totalWeight = computed(() => {
  return rubricItems.value.reduce((sum, item) => sum + (item.weight || 0), 0)
})
const weightValid = computed(() => totalWeight.value === 100)

// 方案弹窗
const configDialogVisible = ref(false)
const isEdit = ref(false)
const configSubmitting = ref(false)
const configFormRef = ref(null)
const configForm = reactive({
  id: null,
  name: '',
  assignmentType: '',
  courseId: null,
  totalScore: 100
})
const configRules = {
  name: [{ required: true, message: '请输入方案名称', trigger: 'blur' }],
  assignmentType: [{ required: true, message: '请选择作业类型', trigger: 'change' }],
  totalScore: [{ required: true, message: '请设置总分', trigger: 'blur' }]
}

// 评分点弹窗
const itemDialogVisible = ref(false)
const isItemEdit = ref(false)
const itemSubmitting = ref(false)
const itemFormRef = ref(null)
const itemForm = reactive({
  id: null,
  name: '',
  description: '',
  maxScore: 25,
  weight: 25,
  keywords: [],
  regexPattern: '',
  minWordCount: null,
  checkStructure: false
})
const itemRules = {
  name: [{ required: true, message: '请输入评分点名称', trigger: 'blur' }],
  maxScore: [{ required: true, message: '请设置满分值', trigger: 'blur' }],
  weight: [
    { required: true, message: '请设置权重', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value < 0 || value > 100) {
          callback(new Error('权重必须在 0-100 之间'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 关键词标签输入
const tagInputVisible = ref(false)
const tagInputValue = ref('')
const tagInputRef = ref(null)

const showTagInput = () => {
  tagInputVisible.value = true
  nextTick(() => {
    tagInputRef.value?.focus()
  })
}

const addKeyword = () => {
  const val = tagInputValue.value?.trim()
  if (val && !itemForm.keywords.includes(val)) {
    itemForm.keywords.push(val)
  }
  tagInputVisible.value = false
  tagInputValue.value = ''
}

const removeKeyword = (index) => {
  itemForm.keywords.splice(index, 1)
}

// 获取课程列表
const fetchCourses = async () => {
  try {
    const res = await getTeacherCoursesApi({ size: 100 })
    courseOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取课程列表失败:', error)
  }
}

// 获取配置列表
const fetchConfigs = async () => {
  configLoading.value = true
  try {
    const params = {}
    if (filterType.value) params.assignmentType = filterType.value
    if (filterCourseId.value) params.courseId = filterCourseId.value
    const res = await getAIReviewConfigsApi(params)
    configList.value = res.data.records || res.data || []
    // 如果当前选中配置不在列表中，清除选中
    if (selectedConfig.value && !configList.value.find(c => c.id === selectedConfig.value.id)) {
      selectedConfig.value = null
      rubricItems.value = []
    }
  } catch (error) {
    console.error('获取配置列表失败:', error)
    ElMessage.error('获取配置列表失败')
  } finally {
    configLoading.value = false
  }
}

// 选择配置
const selectConfig = async (item) => {
  selectedConfig.value = item
  await fetchRubricItems(item.id)
}

// 获取评分点列表
const fetchRubricItems = async (configId) => {
  itemsLoading.value = true
  try {
    const res = await getAIRubricItemsApi(configId)
    rubricItems.value = res.data || []
  } catch (error) {
    console.error('获取评分点失败:', error)
    ElMessage.error('获取评分点失败')
  } finally {
    itemsLoading.value = false
  }
}

// 新建方案
const openCreateDialog = () => {
  isEdit.value = false
  configForm.id = null
  configForm.name = ''
  configForm.assignmentType = filterType.value || ''
  configForm.courseId = filterCourseId.value || null
  configForm.totalScore = 100
  configDialogVisible.value = true
}

// 编辑方案
const openEditDialog = (item) => {
  isEdit.value = true
  configForm.id = item.id
  configForm.name = item.name
  configForm.assignmentType = item.assignmentType
  configForm.courseId = item.courseId || null
  configForm.totalScore = item.totalScore || 100
  configDialogVisible.value = true
}

// 保存方案
const saveConfig = async () => {
  const valid = await configFormRef.value?.validate().catch(() => false)
  if (!valid) return

  configSubmitting.value = true
  try {
    const data = { ...configForm }
    delete data.id
    if (!data.courseId) data.courseId = null

    if (isEdit.value) {
      await updateAIReviewConfigApi(configForm.id, data)
      ElMessage.success('方案更新成功')
    } else {
      await createAIReviewConfigApi(data)
      ElMessage.success('方案创建成功')
    }
    configDialogVisible.value = false
    fetchConfigs()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  } finally {
    configSubmitting.value = false
  }
}

// 删除方案
const handleDelete = (item) => {
  ElMessageBox.confirm(
    `确定要删除配置方案「${item.name}」吗？删除后评分点数据也将一并删除，此操作不可恢复。`,
    '确认删除',
    { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning' }
  ).then(async () => {
    try {
      await deleteAIReviewConfigApi(item.id)
      ElMessage.success('方案已删除')
      if (selectedConfig.value?.id === item.id) {
        selectedConfig.value = null
        rubricItems.value = []
      }
      fetchConfigs()
    } catch (error) {
      ElMessage.error(error.message || '删除失败')
    }
  }).catch(() => {})
}

// 切换启用状态
const toggleEnabled = async (item) => {
  try {
    await updateAIReviewConfigApi(item.id, { enabled: !item.enabled })
    item.enabled = !item.enabled
    ElMessage.success(item.enabled ? '方案已启用' : '方案已禁用')
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  }
}

// 添加评分点
const openAddItemDialog = () => {
  isItemEdit.value = false
  itemForm.id = null
  itemForm.name = ''
  itemForm.description = ''
  itemForm.maxScore = 25
  itemForm.weight = 25
  itemForm.keywords = []
  itemForm.regexPattern = ''
  itemForm.minWordCount = null
  itemForm.checkStructure = false
  itemDialogVisible.value = true
}

// 编辑评分点
const openEditItemDialog = (item) => {
  isItemEdit.value = true
  itemForm.id = item.id
  itemForm.name = item.name
  itemForm.description = item.description || ''
  itemForm.maxScore = item.maxScore
  itemForm.weight = item.weight
  itemForm.keywords = [...(item.keywords || [])]
  itemForm.regexPattern = item.regexPattern || ''
  itemForm.minWordCount = item.minWordCount ?? null
  itemForm.checkStructure = item.checkStructure || false
  itemDialogVisible.value = true
}

// 保存评分点
const saveItem = async () => {
  const valid = await itemFormRef.value?.validate().catch(() => false)
  if (!valid) return

  if (!selectedConfig.value) {
    ElMessage.warning('请先选择配置方案')
    return
  }

  itemSubmitting.value = true
  try {
    const data = {
      name: itemForm.name,
      description: itemForm.description,
      maxScore: itemForm.maxScore,
      weight: itemForm.weight,
      keywords: itemForm.keywords,
      regexPattern: itemForm.regexPattern || null,
      minWordCount: itemForm.minWordCount || null,
      checkStructure: itemForm.checkStructure
    }

    if (isItemEdit.value) {
      await updateAIRubricItemApi(itemForm.id, data)
      ElMessage.success('评分点更新成功')
    } else {
      await addAIRubricItemApi(selectedConfig.value.id, data)
      ElMessage.success('评分点添加成功')
    }
    itemDialogVisible.value = false
    fetchRubricItems(selectedConfig.value.id)
    // 更新列表中的评分点计数
    fetchConfigs()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  } finally {
    itemSubmitting.value = false
  }
}

// 删除评分点
const handleDeleteItem = (item) => {
  ElMessageBox.confirm(
    `确定要删除评分点「${item.name}」吗？`,
    '确认删除',
    { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
  ).then(async () => {
    try {
      await deleteAIRubricItemApi(item.id)
      ElMessage.success('评分点已删除')
      fetchRubricItems(selectedConfig.value.id)
      fetchConfigs()
    } catch (error) {
      ElMessage.error(error.message || '删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchCourses()
  fetchConfigs()
})
</script>

<style scoped>
.config-main {
  margin-top: 15px;
}

.config-list-card,
.rubric-list-card {
  height: calc(100vh - 220px);
  display: flex;
  flex-direction: column;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
  margin-bottom: 12px;
  font-weight: 600;
  font-size: 14px;
  color: #303133;
}

.card-count {
  font-size: 12px;
  color: #909399;
  font-weight: normal;
}

.config-list-wrap {
  flex: 1;
  overflow-y: auto;
}

.config-card {
  padding: 12px 15px;
  margin-bottom: 10px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.config-card:hover {
  border-color: #a29bfe;
  box-shadow: 0 2px 8px rgba(108, 92, 231, 0.1);
}

.config-card.active {
  border-color: #6c5ce7;
  background-color: #f8f7ff;
  box-shadow: 0 2px 12px rgba(108, 92, 231, 0.15);
}

.config-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.config-name {
  font-weight: 600;
  font-size: 14px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
  margin-right: 8px;
}

.config-card-body {
  margin-bottom: 8px;
}

.config-info {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.info-item {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #606266;
  background: #f5f7fa;
  padding: 2px 8px;
  border-radius: 4px;
}

.config-card-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 4px;
  padding-top: 8px;
  border-top: 1px dashed #ebeef5;
}

.rubric-table-wrap {
  flex: 1;
  overflow-y: auto;
}

.weight-error {
  color: #f56c6c;
  font-weight: bold;
}

.text-muted {
  color: #c0c4cc;
}

.tag-input-wrap {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 5px;
}

/* AI主题紫色系 */
.ai-btn {
  background-color: #6c5ce7 !important;
  border-color: #6c5ce7 !important;
}

.ai-btn:hover {
  background-color: #5a4bd1 !important;
  border-color: #5a4bd1 !important;
}

.ai-btn:active {
  background-color: #4a3db5 !important;
  border-color: #4a3db5 !important;
}

/* 覆盖 Element Plus 默认主题 */
:deep(.el-button--primary) {
  --el-button-bg-color: #6c5ce7;
  --el-button-border-color: #6c5ce7;
  --el-button-hover-bg-color: #5a4bd1;
  --el-button-hover-border-color: #5a4bd1;
  --el-button-active-bg-color: #4a3db5;
  --el-button-active-border-color: #4a3db5;
}

:deep(.el-switch.is-checked .el-switch__core) {
  background-color: #6c5ce7;
  border-color: #6c5ce7;
}

:deep(.el-tag--primary) {
  background-color: rgba(108, 92, 231, 0.1);
  border-color: rgba(108, 92, 231, 0.3);
  color: #6c5ce7;
}

.mb-15 {
  margin-bottom: 15px;
}

.mr-5 {
  margin-right: 5px;
}
</style>
