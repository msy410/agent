<template>
  <div class="dashboard-page">
    <section class="summary-strip">
      <div class="summary-item">
        <span class="summary-num">{{ learningStore.topicSummary.mastered }}</span>
        <span class="summary-label">已掌握知识点</span>
      </div>
      <div class="summary-item">
        <span class="summary-num">{{ learningStore.topicSummary.weak }}</span>
        <span class="summary-label">薄弱知识点</span>
      </div>
      <div class="summary-item">
        <span class="summary-num">{{ learningStore.taskCompletion.rate }}%</span>
        <span class="summary-label">任务完成率</span>
      </div>
      <div class="summary-item">
        <span class="summary-num">{{ learningStore.quizSummary.accuracy }}%</span>
        <span class="summary-label">测评正确率</span>
      </div>
    </section>

    <section class="content-grid">
      <el-card>
        <template #header>
          <div class="card-header">
            <span>知识点掌握图谱</span>
            <el-segmented v-model="statusFilter" :options="statusOptions" size="small" />
          </div>
        </template>

        <div class="topic-groups">
          <div v-for="group in groupedTopics" :key="group.name" class="topic-group">
            <div class="group-title">{{ group.name }}</div>
            <div class="topic-list">
              <button
                v-for="topic in group.topics"
                :key="topic.id"
                class="topic-node"
                :class="statusOf(topic.id)"
                @click="selectedTopicId = topic.id"
              >
                <span>{{ topic.name }}</span>
                <small>{{ statusText(statusOf(topic.id)) }}</small>
              </button>
            </div>
          </div>
        </div>
      </el-card>

      <el-card>
        <template #header>
          <div class="card-header">
            <span>今日学习任务</span>
            <el-tag>{{ learningStore.taskCompletion.done }}/{{ learningStore.taskCompletion.total }}</el-tag>
          </div>
        </template>

        <div class="task-list">
          <label v-for="task in learningStore.todayTasks" :key="task.id" class="task-row">
            <el-checkbox :model-value="task.done" @change="learningStore.toggleTask(task.id)" />
            <span class="task-main">
              <strong>{{ task.title }}</strong>
              <small>{{ task.topicName }} · {{ task.minutes }} 分钟</small>
            </span>
            <el-tag size="small" :type="taskType(task.type)">{{ taskLabel(task.type) }}</el-tag>
          </label>
        </div>

        <div class="task-actions">
          <el-button type="primary" @click="goToQuiz">去做测评</el-button>
          <el-button @click="goToResources">生成资源</el-button>
        </div>
      </el-card>
    </section>

    <section class="content-grid bottom-grid">
      <el-card>
        <template #header>当前知识点行动面板</template>
        <template v-if="selectedTopic">
          <div class="topic-detail">
            <h2>{{ selectedTopic.name }}</h2>
            <p>预计学习 {{ selectedTopic.hours }} 小时，难度：{{ levelText(selectedTopic.level) }}</p>
            <p>前置知识：{{ prerequisiteNames || '无' }}</p>
            <div class="status-actions">
              <el-button @click="learningStore.setTopicStatus(selectedTopic.id, 'learning')">标记学习中</el-button>
              <el-button type="warning" @click="learningStore.setTopicStatus(selectedTopic.id, 'weak')">标记薄弱</el-button>
              <el-button type="success" @click="learningStore.setTopicStatus(selectedTopic.id, 'mastered')">标记掌握</el-button>
            </div>
            <div class="status-actions">
              <el-button type="primary" @click="goTopic('/resources')">生成该知识点资源</el-button>
              <el-button @click="goTopic('/visualize')">查看可视化</el-button>
            </div>
          </div>
        </template>
      </el-card>

      <el-card>
        <template #header>错题本预警</template>
        <el-empty v-if="learningStore.mistakeBook.length === 0" description="暂无错题记录" />
        <div v-else class="mistake-list">
          <div v-for="item in learningStore.mistakeBook.slice(0, 4)" :key="item.createdAt" class="mistake-item">
            <strong>{{ item.topicName }}</strong>
            <span>{{ item.stem }}</span>
            <small>正确答案：{{ item.answer }}</small>
          </div>
        </div>
      </el-card>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getTopicName, knowledgeTopics } from '@/data/learningContent'
import { useLearningStore, type TopicStatus } from '@/stores/learning'

const router = useRouter()
const learningStore = useLearningStore()
const statusFilter = ref('all')
const selectedTopicId = ref(knowledgeTopics[0]?.id ?? '')

const statusOptions = [
  { label: '全部', value: 'all' },
  { label: '学习中', value: 'learning' },
  { label: '薄弱', value: 'weak' },
  { label: '已掌握', value: 'mastered' },
]

const statusOf = (topicId: string): TopicStatus => learningStore.progress[topicId] ?? 'not_started'
const statusText = (status: TopicStatus) => ({
  not_started: '未开始',
  learning: '学习中',
  weak: '薄弱',
  mastered: '已掌握',
}[status])

const groupedTopics = computed(() => {
  const visible = knowledgeTopics.filter((topic) =>
    statusFilter.value === 'all' ? true : statusOf(topic.id) === statusFilter.value,
  )
  const groups = new Map<string, typeof knowledgeTopics>()
  for (const topic of visible) groups.set(topic.group, [...(groups.get(topic.group) ?? []), topic])
  return Array.from(groups.entries()).map(([name, topics]) => ({ name, topics }))
})

const selectedTopic = computed(() => knowledgeTopics.find((topic) => topic.id === selectedTopicId.value))
const prerequisiteNames = computed(() => selectedTopic.value?.prerequisites.map(getTopicName).join('、') ?? '')

const levelText = (level: string) => ({ basic: '基础', middle: '中等', advanced: '进阶' }[level] ?? level)
const taskLabel = (type: string) => ({ resource: '资源', quiz: '测评', code: '代码', review: '复盘' }[type] ?? type)
const taskType = (type: string) => ({ resource: 'primary', quiz: 'success', code: 'warning', review: 'info' }[type] ?? 'info')

const goToQuiz = () => router.push('/quiz')
const goToResources = () => router.push('/resources')
const goTopic = (path: string) => {
  if (!selectedTopic.value) return
  router.push({ path, query: { topic: selectedTopic.value.name } })
}
</script>

<style scoped>
.dashboard-page { max-width: 1180px; margin: 0 auto; padding: 20px; }
.summary-strip { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px; }
.summary-item { background: #fff; border: 1px solid #e4e7ed; border-radius: 8px; padding: 18px; }
.summary-num { display: block; font-size: 28px; font-weight: 700; color: #2563eb; }
.summary-label { color: #606266; font-size: 13px; }
.content-grid { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(320px, .65fr); gap: 16px; }
.bottom-grid { margin-top: 16px; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
.card-header { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.topic-groups { display: grid; gap: 14px; }
.group-title { font-weight: 700; margin-bottom: 8px; color: #303133; }
.topic-list { display: flex; flex-wrap: wrap; gap: 8px; }
.topic-node { border: 1px solid #dcdfe6; background: #fff; border-radius: 8px; padding: 10px 12px; text-align: left; min-width: 138px; cursor: pointer; }
.topic-node span { display: block; font-size: 14px; color: #303133; }
.topic-node small { color: #909399; }
.topic-node.learning { border-color: #409eff; background: #ecf5ff; }
.topic-node.weak { border-color: #e6a23c; background: #fdf6ec; }
.topic-node.mastered { border-color: #67c23a; background: #f0f9eb; }
.task-list { display: grid; gap: 10px; }
.task-row { display: flex; align-items: center; gap: 10px; padding: 10px; border: 1px solid #ebeef5; border-radius: 8px; }
.task-main { flex: 1; min-width: 0; }
.task-main strong, .task-main small { display: block; }
.task-main small { color: #909399; margin-top: 3px; }
.task-actions, .status-actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; }
.topic-detail h2 { margin: 0 0 8px; font-size: 22px; }
.topic-detail p { color: #606266; margin: 6px 0; }
.mistake-list { display: grid; gap: 10px; }
.mistake-item { display: grid; gap: 4px; padding: 10px; border: 1px solid #f3d19e; background: #fdf6ec; border-radius: 8px; }
.mistake-item span, .mistake-item small { color: #606266; }
@media (max-width: 900px) {
  .summary-strip, .content-grid, .bottom-grid { grid-template-columns: 1fr; }
}
</style>
