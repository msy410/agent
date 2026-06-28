// 全局稳定用户标识：用于行为埋点聚合、学习效果评估统计
// 持久化到 localStorage，保证同一浏览器内各页面/各次访问使用同一个 ID
const KEY = 'studentUserId'

export const getUserId = (): string => {
  let id = localStorage.getItem(KEY)
  if (!id) {
    id = 'user_' + Date.now() + '_' + Math.random().toString(36).slice(2, 8)
    localStorage.setItem(KEY, id)
  }
  return id
}
