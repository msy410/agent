import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { getTopicName, knowledgeTopics, quizQuestions, taskTemplates } from '@/data/learningContent'

export type TopicStatus = 'not_started' | 'learning' | 'weak' | 'mastered'

export interface QuizAttempt {
  questionId: string
  topicId: string
  selected: string
  correct: boolean
  createdAt: number
}

const PROGRESS_KEY = 'learningProgress'
const TASK_KEY = 'learningTasks'
const ATTEMPT_KEY = 'quizAttempts'

const readJson = <T>(key: string, fallback: T): T => {
  try {
    const raw = localStorage.getItem(key)
    return raw ? JSON.parse(raw) as T : fallback
  } catch {
    return fallback
  }
}

const todayKey = () => new Date().toISOString().slice(0, 10)

export const useLearningStore = defineStore('learning', () => {
  const progress = ref<Record<string, TopicStatus>>({})
  const tasks = ref<Record<string, boolean>>({})
  const attempts = ref<QuizAttempt[]>([])

  const load = () => {
    progress.value = readJson(PROGRESS_KEY, {})
    tasks.value = readJson(TASK_KEY, {})
    attempts.value = readJson(ATTEMPT_KEY, [])
  }

  const persist = () => {
    localStorage.setItem(PROGRESS_KEY, JSON.stringify(progress.value))
    localStorage.setItem(TASK_KEY, JSON.stringify(tasks.value))
    localStorage.setItem(ATTEMPT_KEY, JSON.stringify(attempts.value))
  }

  const setTopicStatus = (topicId: string, status: TopicStatus) => {
    progress.value = { ...progress.value, [topicId]: status }
    persist()
  }

  const toggleTask = (taskId: string) => {
    tasks.value = { ...tasks.value, [taskId]: !tasks.value[taskId] }
    persist()
  }

  const recordAttempt = (questionId: string, selected: string) => {
    const question = quizQuestions.find((item) => item.id === questionId)
    if (!question) return
    const correct = selected === question.answer
    attempts.value = [
      ...attempts.value,
      { questionId, topicId: question.topicId, selected, correct, createdAt: Date.now() },
    ]

    const topicAttempts = attempts.value.filter((item) => item.topicId === question.topicId)
    const latest = topicAttempts.slice(-3)
    const correctCount = latest.filter((item) => item.correct).length
    if (!correct) setTopicStatus(question.topicId, 'weak')
    else if (latest.length >= 2 && correctCount === latest.length) setTopicStatus(question.topicId, 'mastered')
    else if (!progress.value[question.topicId]) setTopicStatus(question.topicId, 'learning')
    persist()
  }

  const resetLearningData = () => {
    progress.value = {}
    tasks.value = {}
    attempts.value = []
    persist()
  }

  const taskCompletion = computed(() => {
    const total = taskTemplates.length
    const done = taskTemplates.filter((task) => tasks.value[task.id]).length
    return { total, done, rate: total ? Math.round((done / total) * 100) : 0 }
  })

  const topicSummary = computed(() => {
    const summary = { total: knowledgeTopics.length, mastered: 0, learning: 0, weak: 0, notStarted: 0 }
    for (const topic of knowledgeTopics) {
      const status = progress.value[topic.id] ?? 'not_started'
      if (status === 'mastered') summary.mastered += 1
      else if (status === 'learning') summary.learning += 1
      else if (status === 'weak') summary.weak += 1
      else summary.notStarted += 1
    }
    return summary
  })

  const quizSummary = computed(() => {
    const total = attempts.value.length
    const correct = attempts.value.filter((item) => item.correct).length
    return { total, correct, accuracy: total ? Math.round((correct / total) * 100) : 0 }
  })

  const mistakeBook = computed(() => {
    return attempts.value
      .filter((attempt) => !attempt.correct)
      .map((attempt) => {
        const question = quizQuestions.find((item) => item.id === attempt.questionId)
        return {
          ...attempt,
          topicName: getTopicName(attempt.topicId),
          stem: question?.stem ?? '',
          answer: question?.answer ?? '',
          explanation: question?.explanation ?? '',
          date: new Date(attempt.createdAt).toLocaleString(),
        }
      })
      .reverse()
  })

  const todayTasks = computed(() => {
    const seed = todayKey().split('-').reduce((sum, part) => sum + Number(part), 0)
    return taskTemplates.map((task, index) => ({
      ...task,
      topicName: getTopicName(task.topicId),
      priority: ((seed + index) % 3) + 1,
      done: Boolean(tasks.value[task.id]),
    }))
  })

  return {
    attempts,
    load,
    mistakeBook,
    progress,
    quizSummary,
    recordAttempt,
    resetLearningData,
    setTopicStatus,
    taskCompletion,
    tasks,
    todayTasks,
    toggleTask,
    topicSummary,
  }
})
