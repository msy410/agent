<template>
  <div class="page-container">
    <el-card>
      <template #header><span>🗺️ 个性化学习路径规划</span></template>

      <el-alert v-if="store.profile" type="success" :closable="false" style="margin-bottom:16px">
        已加载学习画像：{{ store.profile.major }} · {{ store.profile.grade }} ·
        {{ store.profile.level }} · 薄弱项：{{ store.profile.weakness }}
      </el-alert>
      <el-alert v-else type="warning" :closable="false" style="margin-bottom:16px">
        未检测到学习画像，将使用默认配置生成。<el-link href="/profile">去采集画像</el-link>
      </el-alert>

      <el-button type="primary" size="large" @click="generate" :loading="loading" style="margin-bottom:20px">
        生成我的学习路径
      </el-button>

      <div v-if="plan" class="plan-box">
        <div class="plan-header">
          <span>📋 个性化学习计划</span>
          <el-button size="small" @click="copy">复制</el-button>
        </div>
        <div class="plan-content" v-html="renderedPlan"></div>
      </div>
      <el-skeleton v-if="loading" :rows="15" animated />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { generatePlan } from '@/api'
import { useProfileStore } from '@/stores/profile'
import { ElMessage } from 'element-plus'
import { getUserId } from '@/utils/userId'

const store = useProfileStore()
const loading = ref(false)
const plan = ref('')

const defaultProfile = { major: '软件工程', grade: '大二', goal: '期末考试', level: '零基础', style: '动画可视化', weakness: '动态规划' }

const renderedPlan = computed(() => {
  // 简单 markdown -> html 渲染
  return plan.value
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^# (.+)$/gm, '<h1>$1</h1>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/^- (.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\/li>\n?)+/g, (m) => `<ul>${m}</ul>`)
    .replace(/\n/g, '<br>')
})

const generate = async () => {
  loading.value = true
  plan.value = ''
  try {
    const profile = store.profile || defaultProfile
    const res = await generatePlan(profile, getUserId())
    plan.value = res.data.plan
  } catch (e) {
    ElMessage.error('生成失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}

const copy = () => {
  navigator.clipboard.writeText(plan.value)
  ElMessage.success('已复制')
}
</script>

<style scoped>
.page-container { max-width: 900px; margin: 0 auto; padding: 20px; }
.plan-box { border: 1px solid #e4e7ed; border-radius: 8px; overflow: hidden; }
.plan-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 8px 16px; background: #f5f7fa; font-weight: 600;
}
.plan-content { padding: 20px; line-height: 1.8; font-size: 14px; }
.plan-content :deep(h1) { font-size: 20px; color: #303133; margin: 16px 0 8px; }
.plan-content :deep(h2) { font-size: 17px; color: #409eff; margin: 14px 0 6px; border-left: 3px solid #409eff; padding-left: 8px; }
.plan-content :deep(h3) { font-size: 15px; color: #606266; margin: 10px 0 4px; }
.plan-content :deep(ul) { padding-left: 20px; margin: 4px 0; }
.plan-content :deep(li) { margin: 3px 0; }
.plan-content :deep(strong) { color: #303133; }
</style>
