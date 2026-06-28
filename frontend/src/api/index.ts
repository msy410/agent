import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 60000,
})

// 学习画像对话
export const profileChat = (message: string, conversationId: string = '', userId: string = '') =>
  api.post('/api/profile/chat', { message, conversation_id: conversationId, user_id: userId })

// 生成学习资源
export const generateResource = (resourceType: string, topic: string, profile: object, userId: string = '') =>
  api.post('/api/resource/generate', { resource_type: resourceType, topic, profile, user_id: userId })

// 生成学习路径
export const generatePlan = (profile: object, userId: string = '') =>
  api.post('/api/plan/generate', { profile, user_id: userId })

// 推荐下一个知识点
export const recommendNext = (profile: object, learned: string[] = [], userId: string = '') =>
  api.post('/api/recommend/next', { profile, learned, user_id: userId })

// 在线运行代码
export const executeCode = (language: string, code: string, stdin: string = '', userId: string = '') =>
  api.post('/api/code/execute', { language, code, stdin, user_id: userId })

// 获取知识点对应的算法可视化链接
export const getVisualizeUrl = (topic: string) =>
  api.get('/api/visualize/url', { params: { topic } })

// 智能辅导答疑
export const askTutor = (message: string, conversationId: string = '', userId: string = '', topic: string = '') =>
  api.post('/api/tutor/ask', { message, conversation_id: conversationId, user_id: userId, topic })

// 记录学习行为事件（用于学习效果评估）
export const trackEvent = (userId: string, eventType: string, topic: string = '', extra: object = {}) =>
  api.post('/api/track/event', { user_id: userId, event_type: eventType, topic, extra })

// 生成学习效果评估报告
export const getAssessmentReport = (userId: string, profile?: object) =>
  api.get('/api/assessment/report', { params: { user_id: userId, profile: profile ? JSON.stringify(profile) : undefined } })
