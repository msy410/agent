<template>
  <div class="page-container">
    <el-card>
      <template #header><span>🧭 知识点推荐</span></template>

      <el-alert v-if="store.profile" type="success" :closable="false" style="margin-bottom:16px">
        已加载学习画像：{{ store.profile.major }} · {{ store.profile.grade }} ·
        {{ store.profile.level }} · 薄弱项：{{ store.profile.weakness }}
      </el-alert>
      <el-alert v-else type="warning" :closable="false" style="margin-bottom:16px">
        未检测到学习画像，将使用默认配置推荐。<el-link href="/profile">去采集画像</el-link>
      </el-alert>

      <div class="learned-row">
        <span class="learned-label">已学知识点：</span>
        <el-tag
          v-for="(item, i) in learned"
          :key="item"
          closable
          style="margin-right:8px; margin-bottom:8px"
          @close="learned.splice(i, 1)"
        >
          {{ item }}
        </el-tag>
        <el-input
          v-if="inputVisible"
          ref="learnedInputRef"
          v-model="learnedInput"
          size="small"
          style="width:140px"
          @keyup.enter="addLearned"
          @blur="addLearned"
        />
        <el-button v-else size="small" @click="showInput">+ 添加</el-button>
      </div>

      <el-button type="primary" size="large" @click="generate" :loading="loading" style="margin:16px 0">
        推荐下一个知识点
      </el-button>

      <el-card v-if="result" shadow="never" class="result-card">
        <el-descriptions title="推荐结果" :column="2" border>
          <el-descriptions-item label="推荐知识点">
            <strong style="color:#409eff; font-size:16px">{{ result.next_topic }}</strong>
          </el-descriptions-item>
          <el-descriptions-item label="难度">
            <el-tag :type="difficultyType(result.difficulty)">{{ result.difficulty }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="预计学习时长">{{ result.estimated_hours }} 小时</el-descriptions-item>
          <el-descriptions-item label="推荐理由" :span="2">{{ result.reason }}</el-descriptions-item>
        </el-descriptions>
        <div class="result-actions">
          <el-button type="success" @click="acceptAndAdd">采纳，加入已学列表</el-button>
          <el-button @click="goToResources">去生成该知识点的学习资源</el-button>
          <el-button @click="goToVisualize">去查看可视化</el-button>
        </div>
      </el-card>
      <el-skeleton v-if="loading" :rows="6" animated />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { recommendNext, trackEvent } from '@/api'
import { useProfileStore } from '@/stores/profile'
import { ElMessage } from 'element-plus'
import { getUserId } from '@/utils/userId'

const router = useRouter()
const store = useProfileStore()
const loading = ref(false)
const result = ref<any>(null)
const learned = ref<string[]>([])
const learnedInput = ref('')
const inputVisible = ref(false)
const learnedInputRef = ref<any>(null)

const defaultProfile = { major: '软件工程', grade: '大二', goal: '期末考试', level: '零基础', style: '动画可视化', weakness: '动态规划' }

const difficultyType = (d: string) => {
  if (!d) return 'info'
  if (d.includes('难') || d.toLowerCase().includes('hard')) return 'danger'
  if (d.includes('中') || d.toLowerCase().includes('medium')) return 'warning'
  return 'success'
}

const showInput = () => {
  inputVisible.value = true
  nextTick(() => learnedInputRef.value?.focus())
}

const addLearned = () => {
  const v = learnedInput.value.trim()
  if (v && !learned.value.includes(v)) learned.value.push(v)
  learnedInput.value = ''
  inputVisible.value = false
}

const generate = async () => {
  loading.value = true
  result.value = null
  try {
    const profile = store.profile || defaultProfile
    const res = await recommendNext(profile, learned.value, getUserId())
    result.value = res.data
  } catch (e) {
    ElMessage.error('推荐失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}

const acceptAndAdd = () => {
  if (result.value?.next_topic && !learned.value.includes(result.value.next_topic)) {
    learned.value.push(result.value.next_topic)
    trackEvent(getUserId(), 'topic_learned', result.value.next_topic)
    ElMessage.success('已加入已学列表')
  }
}

const goToResources = () => router.push({ path: '/resources', query: { topic: result.value?.next_topic } })
const goToVisualize = () => router.push({ path: '/visualize', query: { topic: result.value?.next_topic } })
</script>

<style scoped>
.page-container { max-width: 900px; margin: 0 auto; padding: 20px; }
.learned-row { display: flex; align-items: center; flex-wrap: wrap; gap: 4px; }
.learned-label { color: #606266; font-size: 14px; margin-right: 4px; }
.result-card { margin-top: 8px; background: #fafafa; }
.result-actions { margin-top: 16px; display: flex; gap: 12px; }
</style>
