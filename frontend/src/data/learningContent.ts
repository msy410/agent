export type TopicLevel = 'basic' | 'middle' | 'advanced'

export interface KnowledgeTopic {
  id: string
  name: string
  group: string
  level: TopicLevel
  prerequisites: string[]
  hours: number
}

export interface LearningTaskTemplate {
  id: string
  title: string
  topicId: string
  type: 'resource' | 'quiz' | 'code' | 'review'
  minutes: number
}

export interface QuizQuestion {
  id: string
  topicId: string
  type: 'single' | 'judge'
  stem: string
  options: string[]
  answer: string
  explanation: string
}

export const knowledgeTopics: KnowledgeTopic[] = [
  { id: 'complexity', name: '时间空间复杂度', group: '基础', level: 'basic', prerequisites: [], hours: 2 },
  { id: 'array-list', name: '数组与链表', group: '线性结构', level: 'basic', prerequisites: ['complexity'], hours: 3 },
  { id: 'stack-queue', name: '栈与队列', group: '线性结构', level: 'basic', prerequisites: ['array-list'], hours: 3 },
  { id: 'string-match', name: '字符串匹配', group: '字符串', level: 'middle', prerequisites: ['array-list'], hours: 4 },
  { id: 'tree', name: '二叉树与搜索树', group: '树结构', level: 'middle', prerequisites: ['stack-queue'], hours: 5 },
  { id: 'heap', name: '堆与优先队列', group: '树结构', level: 'middle', prerequisites: ['tree'], hours: 3 },
  { id: 'sort', name: '排序算法', group: '算法思想', level: 'basic', prerequisites: ['array-list'], hours: 4 },
  { id: 'search', name: '查找算法', group: '算法思想', level: 'basic', prerequisites: ['array-list'], hours: 3 },
  { id: 'graph-basic', name: '图与 DFS/BFS', group: '图算法', level: 'middle', prerequisites: ['stack-queue'], hours: 5 },
  { id: 'greedy', name: '贪心算法', group: '算法思想', level: 'middle', prerequisites: ['sort'], hours: 4 },
  { id: 'divide', name: '分治算法', group: '算法思想', level: 'middle', prerequisites: ['sort'], hours: 4 },
  { id: 'dp', name: '动态规划', group: '算法思想', level: 'advanced', prerequisites: ['greedy', 'divide'], hours: 6 },
  { id: 'backtracking', name: '回溯算法', group: '算法思想', level: 'advanced', prerequisites: ['tree'], hours: 5 },
  { id: 'graph-advanced', name: '最短路径与最小生成树', group: '图算法', level: 'advanced', prerequisites: ['graph-basic', 'greedy'], hours: 6 },
]

export const taskTemplates: LearningTaskTemplate[] = [
  { id: 'read-complexity', title: '阅读复杂度讲解并写出 3 个例子', topicId: 'complexity', type: 'resource', minutes: 20 },
  { id: 'quiz-array-list', title: '完成数组与链表小测', topicId: 'array-list', type: 'quiz', minutes: 15 },
  { id: 'code-stack-queue', title: '运行一个栈或队列代码案例', topicId: 'stack-queue', type: 'code', minutes: 20 },
  { id: 'read-sort', title: '生成排序算法讲解资源', topicId: 'sort', type: 'resource', minutes: 20 },
  { id: 'quiz-tree', title: '完成二叉树基础小测', topicId: 'tree', type: 'quiz', minutes: 20 },
  { id: 'review-dp', title: '复盘一个动态规划错题', topicId: 'dp', type: 'review', minutes: 25 },
]

export const quizQuestions: QuizQuestion[] = [
  {
    id: 'q-complexity-1',
    topicId: 'complexity',
    type: 'single',
    stem: '二分查找在有序数组上的时间复杂度通常是？',
    options: ['O(1)', 'O(log n)', 'O(n)', 'O(n log n)'],
    answer: 'O(log n)',
    explanation: '二分查找每次把候选区间缩小一半，因此时间复杂度是 O(log n)。',
  },
  {
    id: 'q-array-1',
    topicId: 'array-list',
    type: 'single',
    stem: '数组相比链表最典型的优势是？',
    options: ['随机访问快', '插入永远更快', '不需要连续内存', '天然支持递归'],
    answer: '随机访问快',
    explanation: '数组支持按下标 O(1) 随机访问，链表通常需要从头遍历。',
  },
  {
    id: 'q-stack-1',
    topicId: 'stack-queue',
    type: 'single',
    stem: '栈的核心访问规则是？',
    options: ['先进先出', '后进先出', '随机访问', '按优先级出队'],
    answer: '后进先出',
    explanation: '栈遵循 LIFO，最后入栈的元素最先出栈。',
  },
  {
    id: 'q-sort-1',
    topicId: 'sort',
    type: 'single',
    stem: '归并排序的典型时间复杂度是？',
    options: ['O(n)', 'O(n log n)', 'O(n^2)', 'O(log n)'],
    answer: 'O(n log n)',
    explanation: '归并排序将数组不断二分并在线性时间合并，总复杂度为 O(n log n)。',
  },
  {
    id: 'q-tree-1',
    topicId: 'tree',
    type: 'judge',
    stem: '二叉搜索树的中序遍历结果一定是有序序列。',
    options: ['正确', '错误'],
    answer: '正确',
    explanation: '二叉搜索树满足左子树小、右子树大，中序遍历会按升序访问节点。',
  },
  {
    id: 'q-graph-1',
    topicId: 'graph-basic',
    type: 'single',
    stem: '在无权图中求最短路径，最常用的基础算法是？',
    options: ['DFS', 'BFS', '堆排序', 'KMP'],
    answer: 'BFS',
    explanation: 'BFS 按层扩展，第一次到达某个节点时路径边数最少。',
  },
  {
    id: 'q-dp-1',
    topicId: 'dp',
    type: 'single',
    stem: '动态规划最关键的两个特征通常是？',
    options: ['递归和排序', '最优子结构和重叠子问题', '哈希和队列', '分治和随机化'],
    answer: '最优子结构和重叠子问题',
    explanation: '能用动态规划的问题通常可以复用子问题结果，并从子问题最优解构造整体最优解。',
  },
]

export const getTopicName = (topicId: string) =>
  knowledgeTopics.find((topic) => topic.id === topicId)?.name ?? topicId
