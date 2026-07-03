<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">分组信息</h2>
      <div>
        <el-select v-model="selectedCourseId" placeholder="选择课程" style="width: 240px; margin-right: 10px" @change="fetchGroupInfo">
          <el-option
            v-for="course in courseOptions"
            :key="course.id"
            :label="course.courseName"
            :value="course.id"
          />
        </el-select>
      </div>
    </div>

    <div v-if="!selectedCourseId" class="card-container flex-center" style="min-height: 300px">
      <el-empty description="请先选择课程查看分组信息" :image-size="120" />
    </div>

    <template v-else-if="groupInfo">
      <!-- 分组基本信息 -->
      <div class="card-container mb-20">
        <el-descriptions :column="2" border title="小组信息">
          <el-descriptions-item label="小组名称">{{ groupInfo.groupName }}</el-descriptions-item>
          <el-descriptions-item label="所属课程">{{ groupInfo.courseName }}</el-descriptions-item>
          <el-descriptions-item label="组长">{{ groupInfo.leaderName }}</el-descriptions-item>
          <el-descriptions-item label="组员人数">{{ groupInfo.members?.length || 0 }} 人</el-descriptions-item>
          <el-descriptions-item label="项目">{{ groupInfo.projectName }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ groupInfo.createTime }}</el-descriptions-item>
        </el-descriptions>
      </div>

      <!-- 组员列表 -->
      <div class="card-container mb-20">
        <h3 class="mb-10">组员列表</h3>
        <el-table :data="groupInfo.members || []" style="width: 100%">
          <el-table-column prop="realName" label="姓名" width="120" />
          <el-table-column prop="studentNo" label="学号" width="140" />
          <el-table-column label="角色" width="100" align="center">
            <template #default="{ row }">
              <el-tag v-if="row.isLeader" type="warning" size="small">组长</el-tag>
              <el-tag v-else type="info" size="small">组员</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="duty" label="分工" min-width="200" />
        </el-table>
      </div>

      <!-- 组内互评 -->
      <div class="card-container">
        <div class="flex-between mb-10">
          <h3>组内互评</h3>
          <el-tag v-if="groupInfo.peerReviewSubmitted" type="success">已完成互评</el-tag>
          <el-tag v-else type="warning">待完成互评</el-tag>
        </div>

        <el-alert
          v-if="!groupInfo.peerReviewSubmitted"
          title="请对组内成员进行客观公正的评价，互评结果将影响最终成绩"
          type="info"
          :closable="false"
          class="mb-20"
        />

        <el-form v-if="!groupInfo.peerReviewSubmitted" ref="peerFormRef" :model="peerForm" label-width="100px">
          <div v-for="(member, index) in otherMembers" :key="member.id" class="peer-item">
            <el-divider content-position="left">{{ member.realName }}</el-divider>
            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item :label="'贡献度'" :prop="`scores.${index}.contribution`" :rules="[{ required: true, message: '请评分' }]">
                  <el-rate
                    v-model="peerForm.scores[index].contribution"
                    :max="5"
                    show-score
                    score-template="{value}分"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item :label="'协作能力'" :prop="`scores.${index}.cooperation`" :rules="[{ required: true, message: '请评分' }]">
                  <el-rate
                    v-model="peerForm.scores[index].cooperation"
                    :max="5"
                    show-score
                    score-template="{value}分"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item :label="'完成质量'" :prop="`scores.${index}.quality`" :rules="[{ required: true, message: '请评分' }]">
                  <el-rate
                    v-model="peerForm.scores[index].quality"
                    :max="5"
                    show-score
                    score-template="{value}分"
                  />
                </el-form-item>
              </el-col>
            </el-row>
            <el-form-item :label="'评价'" :prop="`scores.${index}.comment`">
              <el-input
                v-model="peerForm.scores[index].comment"
                type="textarea"
                :rows="2"
                placeholder="可选，对组员的评价"
              />
            </el-form-item>
          </div>

          <el-form-item>
            <el-button type="primary" :loading="submitting" @click="submitPeerReview">提交互评</el-button>
          </el-form-item>
        </el-form>

        <!-- 已完成的互评结果展示 -->
        <div v-else>
          <el-table :data="groupInfo.peerReviews || []" style="width: 100%">
            <el-table-column prop="targetName" label="评价对象" width="100" />
            <el-table-column prop="contribution" label="贡献度" width="80" align="center" />
            <el-table-column prop="cooperation" label="协作能力" width="80" align="center" />
            <el-table-column prop="quality" label="完成质量" width="80" align="center" />
            <el-table-column prop="comment" label="评价" min-width="200" show-overflow-tooltip />
          </el-table>
        </div>
      </div>
    </template>

    <div v-else-if="selectedCourseId && !groupInfo" class="card-container flex-center" style="min-height: 300px">
      <el-empty description="暂无分组信息" :image-size="120" />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getGroupInfoApi, submitPeerReviewApi, getStudentCoursesApi } from '@/api'

const route = useRoute()

const selectedCourseId = ref('')
const courseOptions = ref([])
const groupInfo = ref(null)
const submitting = ref(false)
const peerFormRef = ref(null)

const peerForm = reactive({
  scores: []
})

const otherMembers = computed(() => {
  if (!groupInfo.value?.members) return []
  return groupInfo.value.members.filter(m => !m.isLeader)
})

const fetchCourses = async () => {
  try {
    const res = await getStudentCoursesApi({ size: 100 })
    courseOptions.value = res.data.records || []
  } catch (error) {
    console.error('获取课程列表失败:', error)
  }
}

const fetchGroupInfo = async () => {
  if (!selectedCourseId.value) return

  try {
    const res = await getGroupInfoApi(selectedCourseId.value)
    groupInfo.value = res.data || null

    // 初始化互评表单
    if (groupInfo.value && !groupInfo.value.peerReviewSubmitted) {
      peerForm.scores = otherMembers.value.map(member => ({
        memberId: member.id,
        contribution: 0,
        cooperation: 0,
        quality: 0,
        comment: ''
      }))
    }
  } catch (error) {
    groupInfo.value = null
    console.error('获取分组信息失败:', error)
  }
}

const submitPeerReview = async () => {
  const valid = await peerFormRef.value?.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    await submitPeerReviewApi({
      courseId: selectedCourseId.value,
      groupId: groupInfo.value.id,
      reviews: peerForm.scores
    })
    ElMessage.success('互评提交成功')
    fetchGroupInfo()
  } catch (error) {
    ElMessage.error(error.message || '提交失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchCourses()

  if (route.query.courseId) {
    selectedCourseId.value = route.query.courseId
    fetchGroupInfo()
  }
})
</script>

<style scoped>
.peer-item {
  background: #fafafa;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 15px;
}
</style>
