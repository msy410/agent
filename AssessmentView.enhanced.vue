<template>
  <div class="assessment-view">
    <!-- 页头 -->
    <div class="page-header">
      <h1>🎓 学习效果评估</h1>
      <p>基于你的学习行为、测评成绩和学习画像，为你生成个性化的效果评估和改进建议</p>
    </div>

    <!-- 生成报告区域 -->
    <div class="generate-section">
      <el-card class="box-card">
        <div class="generate-content">
          <div class="icon">📊</div>
          <div class="text">
            <p>尚未生成评估报告</p>
            <small>系统将分析你的学习行为、测评成绩等数据，为你生成详细的学习效果评估</small>
          </div>
          <el-button 
            type="primary" 
            size="large"
            @click="generateReport" 
            :loading="loading"
            :disabled="!hasEnoughData"
          >
            {{ loading ? '正在生成...' : '生成我的评估报告' }}
          </el-button>
          <div v-if="!hasEnoughData" class="tips">
            <el-alert title="提示" type="info" :closable="false">
              需要至少 5 项学习行为才能生成评估。当前已有 {{ currentBehaviorCount }} 项
            </el-alert>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 报告展示区域 -->
    <div v-if="report" class="report-section">
      <!-- 总体评分 -->
      <el-card class="box-card overall-score">
        <div class="score-header">
          <div class="grade-badge" :class="report.overall_grade">
            {{ report.overall_grade }}
          </div>
          <div class="score-display">
            <span class="score-value">{{ report.overall_score }}</span>
            <span class="score-unit">/100</span>
          </div>
        </div>
        <p class="summary-text">{{ report.summary }}</p>
      </el-card>

      <!-- 五维度评分 -->
      <el-card class="box-card scores-card">
        <h2>📈 五维度能力评分</h2>
        <div class="scores-grid">
          <div v-for="(score, key) in report.scores" :key="key" class="score-item">
            <div class="score-label">{{ scoreLabels[key] }}</div>
            <div class="score-progress">
              <el-progress 
                :percentage="score * 10" 
                :color="getScoreColor(score)"
              ></el-progress>
            </div>
            <div class="score-text">{{ score }}/10</div>
          </div>
        </div>
      </el-card>

      <!-- 知识掌握情况 -->
      <el-card class="box-card mastery-card">
        <h2>🎯 知识点掌握情况</h2>
        <div class="mastery-tags">
          <div v-for="(status, level) in masteryCounts" :key="level" class="mastery-group">
            <span class="status-label" :class="'status-' + level">{{ level }}</span>
            <span class="status-count">{{ status.count }}</span>
            <div class="tags">
              <el-tag 
                v-for="(item, i) in status.items" 
                :key="i"
                :type="getTagType(level)"
              >
                {{ item }}
              </el-tag>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 学习亮点 -->
      <el-card class="box-card highlights-card">
        <h2>✨ 学习亮点</h2>
        <ul class="highlights-list">
          <li v-for="(highlight, i) in report.highlights" :key="i">
            <span class="icon">⭐</span>
            <span class="text">{{ highlight }}</span>
          </li>
        </ul>
      </el-card>

      <!-- 改进建议 -->
      <el-card class="box-card suggestions-card">
        <h2>🚀 改进建议</h2>
        <div v-for="(suggestion, i) in report.suggestions" :key="i" class="suggestion-item">
          <div class="suggestion-header">
            <el-tag :type="getPriorityType(suggestion.priority)">
              {{ suggestion.priority }}
            </el-tag>
            <h3>{{ suggestion.action }}</h3>
          </div>
          <p class="reason">💡 原因：{{ suggestion.reason }}</p>
        </div>
      </el-card>

      <!-- 操作按钮 -->
      <div class="action-buttons">
        <el-button @click="downloadReport">📥 下载报告</el-button>
        <el-button @click="shareReport" type="primary">📤 分享报告</el-button>
        <el-button @click="regenerateReport">🔄 重新生成</el-button>
      </div>
    </div>

    <!-- 加载态 -->
    <div v-if="loading" class="loading-overlay">
      <el-spinner></el-spinner>
      <p>正在分析你的学习数据...</p>
    </div>

    <!-- 错误提示 -->
    <el-alert 
      v-if="error" 
      :title="`错误: ${error}`" 
      type="error"
      :closable="true"
      @close="error = null"
    ></el-alert>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useProfileStore } from '@/stores/profile'
import { useLearningStore } from '@/stores/learning'

const profileStore = useProfileStore()
const learningStore = useLearningStore()

// 响应式数据
const loading = ref(false)
const error = ref(null)
const report = ref(null)
const generatedAt = ref(null)

// 分数标签映射
const scoreLabels = {
  learning_engagement: '学习投入度',
  knowledge_coverage: '知识覆盖度',
  mastery_depth: '掌握深度',
  problem_solving: '问题解决能力',
  learning_pace: '学习节奏'
}

// 计算属性：是否有足够数据生成报告
const currentBehaviorCount = computed(() => {
  // 从 learningStore 中统计行为次数
  const stats = learningStore.stats || {}
  return Object.values(stats).reduce((a, b) => a + b, 0)
})

const hasEnoughData = computed(() => {
  return currentBehaviorCount.value >= 5
})

// 掌握度统计
const masteryCounts = computed(() => {
  if (!report.value) return {}
  const status = report.value.mastery_status || {}
  const result = {}
  for (const [level, items] of Object.entries(status)) {
    result[level] = {
      count: (items || []).length,
      items: items || []
    }
  }
  return result
})

// 工具函数
function getScoreColor(score) {
  if (score >= 8) return '#67C23A'
  if (score >= 6) return '#E6A23C'
  return '#F56C6C'
}

function getPriorityType(priority) {
  const map = {
    '立即': 'danger',
    '本周': 'warning',
    '持续': 'success'
  }
  return map[priority] || 'info'
}

function getTagType(level) {
  const map = {
    '精通': 'success',
    '掌握': 'primary',
    '学习中': 'warning',
    '需补弱': 'danger',
    '未开始': 'info'
  }
  return map[level] || 'info'
}

// 主要方法
async function generateReport() {
  if (!hasEnoughData.value) {
    ElMessage.warning('需要至少 5 项学习行为才能生成评估')
    return
  }

  loading.value = true
  error.value = null

  try {
    // 确保已加载用户画像
    profileStore.loadProfile()

    // 构建查询参数
    const userId = localStorage.getItem('userId') || 'user_' + Date.now()
    const profile = profileStore.profile || {}
    const profileJson = encodeURIComponent(JSON.stringify(profile))

    // 调用后端 API
    const response = await fetch(
      `/api/assessment/report?user_id=${userId}&profile=${profileJson}`,
      {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json'
        }
      }
    )

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }

    const data = await response.json()

    // 解析返回的报告
    if (data.summary && typeof data.summary === 'string') {
      try {
        // 尝试解析 JSON
        report.value = JSON.parse(data.summary)
      } catch {
        // 如果是纯文本（本地模式），直接显示
        report.value = {
          overall_grade: '中等',
          overall_score: 60,
          summary: data.summary,
          scores: {
            learning_engagement: 5,
            knowledge_coverage: 5,
            mastery_depth: 5,
            problem_solving: 5,
            learning_pace: 5
          },
          mastery_status: {},
          highlights: [],
          suggestions: []
        }
      }
    } else {
      report.value = data
    }

    generatedAt.value = new Date()
    ElMessage.success('评估报告生成成功！')
  } catch (err) {
    console.error('评估报告生成失败:', err)
    error.value = err.message || '生成评估报告时出错'
    ElMessage.error(`生成失败：${error.value}`)
  } finally {
    loading.value = false
  }
}

function downloadReport() {
  if (!report.value) return

  // 生成 JSON 文件
  const dataStr = JSON.stringify(report.value, null, 2)
  const dataBlob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(dataBlob)
  const link = document.createElement('a')
  link.href = url
  link.download = `assessment-report-${new Date().getTime()}.json`
  link.click()

  ElMessage.success('报告已下载')
}

function shareReport() {
  if (!report.value) return

  // 生成分享链接或复制到剪贴板
  const reportJson = JSON.stringify(report.value)
  const encoded = btoa(reportJson) // Base64 编码

  // 实现简单的分享（可根据需要扩展为分享链接、微信分享等）
  const shareText = `我的算法学习评估报告：${report.value.overall_grade}（总分 ${report.value.overall_score}/100）`

  navigator.clipboard.writeText(shareText).then(() => {
    ElMessage.success('分享内容已复制到剪贴板')
  })
}

function regenerateReport() {
  ElMessageBox.confirm(
    '重新生成报告将使用最新的学习数据，是否继续？',
    '提示',
    { confirmButtonText: '是', cancelButtonText: '否', type: 'warning' }
  ).then(() => {
    report.value = null
    generateReport()
  })
}

onMounted(() => {
  // 页面加载时检查是否需要显示提示
  if (!hasEnoughData.value) {
    console.log(`当前学习行为数：${currentBehaviorCount.value}，需要 5 项才能生成评估`)
  }
})
</script>

<style scoped lang="css">
.assessment-view {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-header h1 {
  font-size: 32px;
  font-weight: bold;
  margin-bottom: 10px;
}

.page-header p {
  color: #666;
  font-size: 14px;
}

.box-card {
  margin-bottom: 20px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

/* 生成报告区域 */
.generate-section .box-card {
  text-align: center;
}

.generate-content {
  padding: 40px 20px;
}

.generate-content .icon {
  font-size: 48px;
  margin-bottom: 20px;
}

.generate-content p {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 5px;
}

.generate-content small {
  color: #999;
  display: block;
  margin-bottom: 20px;
}

.generate-content .tips {
  margin-top: 20px;
}

/* 总体评分 */
.overall-score {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.overall-score :deep(.el-card__body) {
  background: transparent;
}

.score-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 40px;
  margin-bottom: 20px;
}

.grade-badge {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: bold;
  background: rgba(255, 255, 255, 0.2);
}

.grade-badge.优秀 { background: #67C23A; }
.grade-badge.良好 { background: #409EFF; }
.grade-badge.中等 { background: #E6A23C; }
.grade-badge.需努力 { background: #F56C6C; }

.score-display {
  text-align: center;
}

.score-value {
  font-size: 48px;
  font-weight: bold;
}

.score-unit {
  font-size: 14px;
  margin-left: 5px;
}

.summary-text {
  text-align: center;
  font-size: 14px;
  margin: 20px 0 0 0;
  opacity: 0.9;
}

/* 五维度评分 */
.scores-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.score-item {
  padding: 15px;
  border: 1px solid #f0f0f0;
  border-radius: 8px;
}

.score-label {
  font-weight: bold;
  font-size: 14px;
  margin-bottom: 10px;
  color: #333;
}

.score-progress {
  margin-bottom: 10px;
}

.score-text {
  text-align: center;
  color: #666;
  font-size: 12px;
}

/* 掌握情况 */
.mastery-group {
  margin-bottom: 20px;
}

.status-label {
  display: inline-block;
  padding: 5px 10px;
  border-radius: 4px;
  font-weight: bold;
  font-size: 12px;
  color: white;
  margin-right: 10px;
  min-width: 60px;
  text-align: center;
}

.status-精通 { background: #67C23A; }
.status-掌握 { background: #409EFF; }
.status-学习中 { background: #E6A23C; }
.status-需补弱 { background: #F56C6C; }
.status-未开始 { background: #999; }

.status-count {
  background: #f5f5f5;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  margin-right: 10px;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
}

/* 亮点列表 */
.highlights-list {
  list-style: none;
  padding: 0;
}

.highlights-list li {
  padding: 12px;
  margin-bottom: 10px;
  background: #f9f9f9;
  border-left: 4px solid #67C23A;
  border-radius: 4px;
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.highlights-list .icon {
  font-size: 16px;
  flex-shrink: 0;
}

.highlights-list .text {
  color: #333;
  line-height: 1.5;
}

/* 建议项 */
.suggestion-item {
  padding: 15px;
  margin-bottom: 15px;
  border: 1px solid #f0f0f0;
  border-radius: 8px;
}

.suggestion-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.suggestion-header h3 {
  margin: 0;
  font-size: 16px;
  color: #333;
  flex: 1;
}

.reason {
  margin: 10px 0 0 0;
  color: #666;
  font-size: 14px;
  background: #f9f9f9;
  padding: 10px;
  border-radius: 4px;
}

/* 操作按钮 */
.action-buttons {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-top: 30px;
}

/* 加载态 */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.5);
  z-index: 1000;
}

.loading-overlay p {
  margin-top: 20px;
  color: white;
  font-size: 16px;
}

/* 响应式 */
@media (max-width: 768px) {
  .score-header {
    flex-direction: column;
    gap: 20px;
  }

  .scores-grid {
    grid-template-columns: 1fr;
  }

  .action-buttons {
    flex-direction: column;
  }

  .action-buttons button {
    width: 100%;
  }
}
</style>
