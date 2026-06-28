<template>
  <div class="quiz-page">
    <el-card>
      <template #header>
        <div class="header-row">
          <span>能力测评与错题本</span>
          <el-tag>正确率 {{ learningStore.quizSummary.accuracy }}%</el-tag>
        </div>
      </template>

      <div class="toolbar">
        <el-select v-model="topicFilter" style="width:220px">
          <el-option label="全部知识点" value="all" />
          <el-option v-for="topic in knowledgeTopics" :key="topic.id" :label="topic.name" :value="topic.id" />
        </el-select>
        <el-button @click="resetAnswers">重做本页</el-button>
      </div>

      <div class="question-list">
        <section v-for="question in filteredQuestions" :key="question.id" class="question-card">
          <div class="question-title">
            <el-tag size="small">{{ getTopicName(question.topicId) }}</el-tag>
            <strong>{{ question.stem }}</strong>
          </div>
          <el-radio-group v-model="answers[question.id]" class="options">
            <el-radio v-for="option in question.options" :key="option" :label="option">{{ option }}</el-radio>
          </el-radio-group>
          <div class="question-actions">
            <el-button type="primary" size="small" @click="submit(question.id)" :disabled="!answers[question.id]">
              提交答案
            </el-button>
            <span v-if="latestResult(question.id)" :class="['result-text', latestResult(question.id)?.correct ? 'ok' : 'bad']">
              {{ latestResult(question.id)?.correct ? '回答正确' : '需要复盘' }}
            </span>
          </div>
          <p v-if="latestResult(question.id)" class="explanation">{{ question.explanation }}</p>
        </section>
      </div>
    </el-card>

    <el-card class="mistake-card">
      <template #header>
        <div class="header-row">
          <span>错题本</span>
          <el-button text @click="goDashboard">回到总览</el-button>
        </div>
      </template>
      <el-empty v-if="learningStore.mistakeBook.length === 0" description="还没有错题，状态不错" />
      <div v-else class="mistake-list">
        <div v-for="item in learningStore.mistakeBook" :key="item.createdAt" class="mistake-item">
          <strong>{{ item.topicName }}</strong>
          <span>{{ item.stem }}</span>
          <small>你的答案：{{ item.selected }} · 正确答案：{{ item.answer }}</small>
          <p>{{ item.explanation }}</p>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getTopicName, knowledgeTopics, quizQuestions } from '@/data/learningContent'
import { useLearningStore } from '@/stores/learning'

const router = useRouter()
const learningStore = useLearningStore()
const topicFilter = ref('all')
const answers = ref<Record<string, string>>({})

const filteredQuestions = computed(() =>
  topicFilter.value === 'all'
    ? quizQuestions
    : quizQuestions.filter((question) => question.topicId === topicFilter.value),
)

const latestResult = (questionId: string) => {
  const items = learningStore.attempts.filter((attempt) => attempt.questionId === questionId)
  return items[items.length - 1]
}

const submit = (questionId: string) => {
  const selected = answers.value[questionId]
  if (!selected) return
  learningStore.recordAttempt(questionId, selected)
  const result = latestResult(questionId)
  ElMessage[result?.correct ? 'success' : 'warning'](result?.correct ? '答对了' : '已加入错题本')
}

const resetAnswers = () => {
  answers.value = {}
}

const goDashboard = () => router.push('/dashboard')
</script>

<style scoped>
.quiz-page { max-width: 980px; margin: 0 auto; padding: 20px; }
.header-row, .toolbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.toolbar { margin-bottom: 16px; }
.question-list { display: grid; gap: 12px; }
.question-card { border: 1px solid #e4e7ed; border-radius: 8px; padding: 14px; }
.question-title { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.options { display: grid; gap: 8px; align-items: flex-start; }
.question-actions { display: flex; align-items: center; gap: 10px; margin-top: 12px; }
.result-text { font-size: 13px; }
.result-text.ok { color: #67c23a; }
.result-text.bad { color: #e6a23c; }
.explanation { margin: 10px 0 0; color: #606266; line-height: 1.7; }
.mistake-card { margin-top: 16px; }
.mistake-list { display: grid; gap: 10px; }
.mistake-item { display: grid; gap: 5px; padding: 12px; border: 1px solid #f3d19e; border-radius: 8px; background: #fdf6ec; }
.mistake-item span, .mistake-item small, .mistake-item p { color: #606266; margin: 0; }
</style>
