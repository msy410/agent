<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="header-row">
          <span>学习效果评估</span>
          <el-button text @click="goToDashboard">查看学习总览</el-button>
        </div>
      </template>

      <el-alert v-if="store.profile" type="info" :closable="false" style="margin-bottom:16px">
        将结合当前学习画像（{{ store.profile.major }} · {{ store.profile.level }}）、学习行为和本地测评记录生成评估。
      </el-alert>

      <section class="insight-grid">
        <div class="stat-card">
          <div class="stat-num">{{ learningStore.topicSummary.mastered }}</div>
          <div class="stat-label">已掌握知识点</div>
        </div>
        <div class="stat-card">
          <div class="stat-num">{{ learningStore.topicSummary.weak }}</div>
          <div class="stat-label">薄弱知识点</div>
        </div>
        <div class="stat-card">
          <div class="stat-num">{{ learningStore.taskCompletion.rate }}%</div>
          <div class="stat-label">任务完成率</div>
        </div>
        <div class="stat-card">
          <div class="stat-num">{{ learningStore.quizSummary.accuracy }}%</div>
          <div class="stat-label">测评正确率</div>
        </div>
      </section>

      <section class="chart-grid">
        <div class="chart-panel">
          <h3>掌握度分布</h3>
          <div v-for="item in masteryBars" :key="item.label" class="bar-row">
            <span>{{ item.label }}</span>
            <div class="bar-track"><div class="bar-fill" :class="item.type" :style="{ width: item.width + '%' }"></div></div>
            <strong>{{ item.value }}</strong>
          </div>
        </div>

        <div class="chart-panel">
          <h3>学习闭环评分</h3>
          <div class="score-ring">
            <div class="score-value">{{ loopScore }}</div>
            <span>综合分</span>
          </div>
          <p class="score-tip">{{ loopAdvice }}</p>
        </div>
      </section>

      <el-button type="primary" size="large" @click="generate" :loading="loading">
        生成 AI 学习效果评估报告
      </el-button>

      <el-skeleton v-if="loading" :rows="8" animated style="margin-top:20px" />

      <template v-if="report && !loading">
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-num">{{ report.stats.resource_generate }}</div>
            <div class="stat-label">资源生成次数</div>
          </div>
          <div class="stat-card">
            <div class="stat-num">{{ report.stats.code_execute }}</div>
            <div class="stat-label">代码运行次数</div>
          </div>
          <div class="stat-card">
            <div class="stat-num">{{ report.stats.tutor_ask }}</div>
            <div class="stat-label">答疑提问次数</div>
          </div>
          <div class="stat-card">
            <div class="stat-num">{{ report.stats.recommend_accept }}</div>
            <div class="stat-label">知识推荐次数</div>
          </div>
          <div class="stat-card">
            <div class="stat-num">{{ report.stats.plan_generate }}</div>
            <div class="stat-label">路径规划次数</div>
          </div>
          <div class="stat-card">
            <div class="stat-num">{{ report.stats.topics_touched?.length || 0 }}</div>
            <div class="stat-label">涉及知识点数</div>
          </div>
        </div>

        <div v-if="report.stats.topics_touched?.length" class="topics-row">
          <span class="topics-label">已涉及知识点：</span>
          <el-tag v-for="t in report.stats.topics_touched" :key="t" style="margin:2px 4px">{{ t }}</el-tag>
        </div>

        <div class="summary-box">
          <div class="summary-header">AI 评估报告</div>
          <pre class="summary-content">{{ report.summary }}</pre>
        </div>
      </template>

      <div v-if="learningStore.mistakeBook.length" class="summary-box">
        <div class="summary-header">近期错题复盘建议</div>
        <div class="mistake-list">
          <div v-for="item in learningStore.mistakeBook.slice(0, 5)" :key="item.createdAt" class="mistake-item">
            <strong>{{ item.topicName }}</strong>
            <span>{{ item.stem }}</span>
            <small>{{ item.explanation }}</small>
          </div>
        </div>
      </div>

      <div class="result-actions">
        <el-button @click="goToPlan">调整学习路径</el-button>
        <el-button @click="goToRecommend">获取下一步推荐</el-button>
        <el-button @click="goToQuiz">继续能力测评</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getAssessmentReport } from '@/api'
import { useProfileStore } from '@/stores/profile'
import { useLearningStore } from '@/stores/learning'
import { ElMessage } from 'element-plus'
import { getUserId } from '@/utils/userId'

const router = useRouter()
const store = useProfileStore()
const learningStore = useLearningStore()
const loading = ref(false)
const report = ref<any>(null)

const masteryBars = computed(() => {
  const summary = learningStore.topicSummary
  const total = summary.total || 1
  return [
    { label: '已掌握', value: summary.mastered, width: Math.round((summary.mastered / total) * 100), type: 'mastered' },
    { label: '学习中', value: summary.learning, width: Math.round((summary.learning / total) * 100), type: 'learning' },
    { label: '薄弱', value: summary.weak, width: Math.round((summary.weak / total) * 100), type: 'weak' },
    { label: '未开始', value: summary.notStarted, width: Math.round((summary.notStarted / total) * 100), type: 'idle' },
  ]
})

const loopScore = computed(() => {
  const mastery = learningStore.topicSummary.mastered / learningStore.topicSummary.total
  const task = learningStore.taskCompletion.rate / 100
  const quiz = learningStore.quizSummary.accuracy / 100
  const activity = Math.min(1, learningStore.quizSummary.total / 8)
  return Math.round((mastery * 35 + task * 25 + quiz * 25 + activity * 15) || 0)
})

const loopAdvice = computed(() => {
  if (loopScore.value >= 80) return '学习闭环较完整，可以挑战图算法和动态规划等进阶主题。'
  if (loopScore.value >= 50) return '已经有稳定学习记录，建议补齐错题复盘和代码练习。'
  return '建议先完成今日任务和基础测评，尽快形成可追踪的学习记录。'
})

const generate = async () => {
  loading.value = true
  report.value = null
  try {
    const localProfile = {
      ...(store.profile || {}),
      local_learning_stats: {
        topic_summary: learningStore.topicSummary,
        task_completion: learningStore.taskCompletion,
        quiz_summary: learningStore.quizSummary,
        mistakes: learningStore.mistakeBook.slice(0, 5),
      },
    }
    const res = await getAssessmentReport(getUserId(), localProfile)
    report.value = res.data
  } catch {
    ElMessage.error('生成失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}

const goToDashboard = () => router.push('/dashboard')
const goToPlan = () => router.push('/plan')
const goToRecommend = () => router.push('/recommend')
const goToQuiz = () => router.push('/quiz')
</script>

<style scoped>
.page-container { max-width: 980px; margin: 0 auto; padding: 20px; }
.header-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.insight-grid, .stats-grid {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px;
  margin: 16px 0;
}
.stats-grid { grid-template-columns: repeat(3, 1fr); margin-top: 20px; }
.stat-card {
  background: #f5f7fa; border-radius: 8px; padding: 16px; text-align: center;
}
.stat-num { font-size: 26px; font-weight: 700; color: #409eff; }
.stat-label { font-size: 13px; color: #606266; margin-top: 4px; }
.chart-grid { display: grid; grid-template-columns: 1fr 280px; gap: 14px; margin-bottom: 18px; }
.chart-panel { border: 1px solid #e4e7ed; border-radius: 8px; padding: 16px; }
.chart-panel h3 { margin: 0 0 12px; font-size: 15px; }
.bar-row { display: grid; grid-template-columns: 64px 1fr 34px; align-items: center; gap: 10px; margin: 10px 0; font-size: 13px; }
.bar-track { height: 10px; background: #f0f2f5; border-radius: 99px; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 99px; }
.bar-fill.mastered { background: #67c23a; }
.bar-fill.learning { background: #409eff; }
.bar-fill.weak { background: #e6a23c; }
.bar-fill.idle { background: #c0c4cc; }
.score-ring {
  width: 140px; height: 140px; border-radius: 50%; margin: 4px auto 12px;
  display: grid; place-items: center; align-content: center;
  border: 12px solid #409eff; background: #ecf5ff;
}
.score-value { font-size: 34px; font-weight: 800; color: #2563eb; line-height: 1; }
.score-ring span, .score-tip { color: #606266; font-size: 13px; }
.score-tip { line-height: 1.7; margin: 0; }
.topics-row { margin-top: 16px; font-size: 13px; }
.topics-label { color: #606266; }
.summary-box { margin-top: 20px; border: 1px solid #e4e7ed; border-radius: 8px; overflow: hidden; }
.summary-header { padding: 8px 16px; background: #f5f7fa; font-weight: 600; font-size: 14px; }
.summary-content {
  padding: 16px; margin: 0; white-space: pre-wrap;
  font-family: inherit; font-size: 14px; line-height: 1.7;
}
.mistake-list { display: grid; gap: 10px; padding: 12px; }
.mistake-item { display: grid; gap: 4px; padding: 10px; border-radius: 8px; background: #fdf6ec; border: 1px solid #f3d19e; }
.mistake-item span, .mistake-item small { color: #606266; }
.result-actions { margin-top: 16px; display: flex; gap: 12px; flex-wrap: wrap; }
@media (max-width: 860px) {
  .insight-grid, .stats-grid, .chart-grid { grid-template-columns: 1fr; }
}
</style>
