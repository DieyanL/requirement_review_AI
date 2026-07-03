<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">分组评分</h2>
    </div>

    <!-- 课程选择 -->
    <div class="search-bar">
      <el-select v-model="searchForm.courseId" placeholder="选择课程" style="width: 240px" @change="fetchGroups">
        <el-option
          v-for="course in courseOptions"
          :key="course.id"
          :label="course.courseName"
          :value="course.id"
        />
      </el-select>
      <el-button type="primary" @click="fetchGroups">查询</el-button>
    </div>

    <div v-if="!searchForm.courseId" class="card-container flex-center" style="min-height: 300px">
      <el-empty description="请选择课程查看分组列表" :image-size="120" />
    </div>

    <template v-else>
      <!-- 分组列表 -->
      <div class="card-container mb-20">
        <h3 class="mb-10">分组列表</h3>
        <el-table :data="groupList" v-loading="loading" style="width: 100%">
          <el-table-column prop="groupName" label="小组名称" width="140" />
          <el-table-column prop="projectName" label="项目名称" min-width="160" />
          <el-table-column prop="leaderName" label="组长" width="100" />
          <el-table-column prop="memberCount" label="组员人数" width="90" align="center" />
          <el-table-column label="评分状态" width="100" align="center">
            <template #default="{ row }">
              <el-tag v-if="row.scored" type="success" size="small">已评分</el-tag>
              <el-tag v-else type="warning" size="small">待评分</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120" align="center" fixed="right">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click="openGroupScore(row)">
                {{ row.scored ? '修改评分' : '评分' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 评分弹窗 - 三级评分界面 -->
      <el-dialog
        v-model="scoreVisible"
        :title="'小组评分 - ' + currentGroup?.groupName"
        width="800px"
        :close-on-click-modal="false"
      >
        <div v-if="currentGroup">
          <!-- 一级：小组项目评分 -->
          <el-divider content-position="left">
            <el-tag type="primary">一级评分：项目整体评分 (满分100)</el-tag>
          </el-divider>
          <el-form ref="level1FormRef" :model="level1Form" label-width="120px">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="项目完成度" prop="completeness" :rules="[{ required: true, message: '请评分' }]">
                  <el-input-number v-model="level1Form.completeness" :min="0" :max="40" :step="1" controls-position="right" />
                  <span class="score-hint">/ 40</span>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="需求覆盖度" prop="coverage" :rules="[{ required: true, message: '请评分' }]">
                  <el-input-number v-model="level1Form.coverage" :min="0" :max="30" :step="1" controls-position="right" />
                  <span class="score-hint">/ 30</span>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="文档规范性" prop="standardization" :rules="[{ required: true, message: '请评分' }]">
                  <el-input-number v-model="level1Form.standardization" :min="0" :max="30" :step="1" controls-position="right" />
                  <span class="score-hint">/ 30</span>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="项目总分">
                  <span class="total-score">{{ level1Total }}</span>
                </el-form-item>
              </el-col>
            </el-row>
          </el-form>

          <!-- 二级：组员个人评分 -->
          <el-divider content-position="left">
            <el-tag type="success">二级评分：组员个人评分 (满分100)</el-tag>
          </el-divider>
          <div v-for="(member, index) in currentGroup.members" :key="member.id" class="member-score-item">
            <div class="member-header">
              <span>{{ member.realName }}</span>
              <el-tag v-if="member.isLeader" type="warning" size="small">组长</el-tag>
            </div>
            <el-row :gutter="15">
              <el-col :span="8">
                <el-form-item label="贡献度">
                  <el-input-number
                    v-model="level2Scores[index].contribution"
                    :min="0"
                    :max="40"
                    :step="1"
                    size="small"
                    controls-position="right"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="文档质量">
                  <el-input-number
                    v-model="level2Scores[index].docQuality"
                    :min="0"
                    :max="30"
                    :step="1"
                    size="small"
                    controls-position="right"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="规范性">
                  <el-input-number
                    v-model="level2Scores[index].standardization"
                    :min="0"
                    :max="30"
                    :step="1"
                    size="small"
                    controls-position="right"
                  />
                </el-form-item>
              </el-col>
            </el-row>
            <div class="member-total">
              个人总分：{{ memberTotals[index] }}
            </div>
          </div>

          <!-- 三级：组内互评系数 -->
          <el-divider content-position="left">
            <el-tag type="warning">三级评分：组内互评系数</el-tag>
          </el-divider>
          <el-table :data="currentGroup.peerReviews || []" style="width: 100%">
            <el-table-column prop="reviewerName" label="评价人" width="100" />
            <el-table-column prop="targetName" label="被评价人" width="100" />
            <el-table-column prop="contribution" label="贡献度" width="80" align="center" />
            <el-table-column prop="cooperation" label="协作能力" width="80" align="center" />
            <el-table-column prop="quality" label="完成质量" width="80" align="center" />
            <el-table-column prop="comment" label="评语" min-width="150" show-overflow-tooltip />
          </el-table>

          <el-form-item label="互评系数" class="mt-10">
            <el-input-number
              v-model="level3Form.peerCoefficient"
              :min="0"
              :max="1"
              :step="0.1"
              :precision="1"
              controls-position="right"
            />
            <span class="score-hint">（0-1之间，影响个人最终成绩）</span>
          </el-form-item>
        </div>

        <template #footer>
          <el-button @click="scoreVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitting" @click="submitGroupScore">提交评分</el-button>
        </template>
      </el-dialog>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getGroupListApi, submitGroupScoreApi, updateGroupScoreApi, getTeacherCoursesApi } from '@/api'

const route = useRoute()

const loading = ref(false)
const courseOptions = ref([])
const groupList = ref([])
const scoreVisible = ref(false)
const currentGroup = ref(null)
const submitting = ref(false)
const level1FormRef = ref(null)

const searchForm = reactive({
  courseId: ''
})

const level1Form = reactive({
  completeness: 0,
  coverage: 0,
  standardization: 0
})

const level2Scores = ref([])
const level3Form = reactive({
  peerCoefficient: 0.8
})

const level1Total = computed(() => {
  return level1Form.completeness + level1Form.coverage + level1Form.standardization
})

const memberTotals = computed(() => {
  return level2Scores.value.map(s => s.contribution + s.docQuality + s.standardization)
})

const fetchCourses = async () => {
  try {
    const res = await getTeacherCoursesApi({ size: 100 })
    courseOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取课程列表失败:', error)
  }
}

const fetchGroups = async () => {
  if (!searchForm.courseId) return

  loading.value = true
  try {
    const res = await getGroupListApi(searchForm.courseId)
    groupList.value = res.data || []
  } catch (error) {
    console.error('获取分组列表失败:', error)
  } finally {
    loading.value = false
  }
}

const openGroupScore = (row) => {
  currentGroup.value = row

  // 初始化评分数据
  level1Form.completeness = row.level1Score?.completeness || 0
  level1Form.coverage = row.level1Score?.coverage || 0
  level1Form.standardization = row.level1Score?.standardization || 0

  level2Scores.value = (row.members || []).map(m => ({
    memberId: m.id,
    contribution: m.level2Score?.contribution || 0,
    docQuality: m.level2Score?.docQuality || 0,
    standardization: m.level2Score?.standardization || 0
  }))

  level3Form.peerCoefficient = row.peerCoefficient || 0.8

  scoreVisible.value = true
}

const submitGroupScore = async () => {
  submitting.value = true
  try {
    const data = {
      courseId: searchForm.courseId,
      groupId: currentGroup.value.id,
      level1: {
        completeness: level1Form.completeness,
        coverage: level1Form.coverage,
        standardization: level1Form.standardization,
        total: level1Total.value
      },
      level2: level2Scores.value.map((s, i) => ({
        ...s,
        total: memberTotals.value[i]
      })),
      level3: {
        peerCoefficient: level3Form.peerCoefficient
      }
    }

    if (currentGroup.value.scored) {
      await updateGroupScoreApi(currentGroup.value.scoreId, data)
    } else {
      await submitGroupScoreApi(data)
    }

    ElMessage.success('评分提交成功')
    scoreVisible.value = false
    fetchGroups()
  } catch (error) {
    ElMessage.error(error.message || '评分失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchCourses()

  if (route.query.courseId) {
    searchForm.courseId = route.query.courseId
    fetchGroups()
  }
})
</script>

<style scoped>
.score-hint {
  margin-left: 8px;
  color: #909399;
  font-size: 13px;
}

.total-score {
  font-size: 24px;
  font-weight: 700;
  color: #409eff;
}

.member-score-item {
  background: #fafafa;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 15px;
}

.member-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
  font-weight: 500;
}

.member-total {
  text-align: right;
  font-size: 14px;
  color: #67c23a;
  font-weight: 600;
}
</style>
