<template>
  <div class="page-container">
    <el-card>
      <template #header><span>📚 个性化学习资源生成</span></template>

      <el-form :inline="true" style="margin-bottom:20px">
        <el-form-item label="知识点">
          <el-input v-model="topic" placeholder="如：冒泡排序" style="width:180px" />
        </el-form-item>
        <el-form-item label="资源类型">
          <el-select v-model="resourceType" style="width:160px">
            <el-option v-for="t in resourceTypes" :key="t" :label="t" :value="t" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="generate" :loading="loading">生成资源</el-button>
        </el-form-item>
      </el-form>

      <!-- 学习画像展示 -->
      <el-alert v-if="store.profile" type="info" :closable="false" style="margin-bottom:16px">
        当前画像：{{ store.profile.major }} · {{ store.profile.grade }} ·
        目标{{ store.profile.goal }} · {{ store.profile.level }}
      </el-alert>
      <el-alert v-else type="warning" :closable="false" style="margin-bottom:16px">
        未检测到学习画像，<el-link href="/profile">去采集画像</el-link> 可获得更精准的资源
      </el-alert>

      <!-- 输出内容 -->
      <div v-if="content" class="result-box">
        <div class="result-header">
          <span>{{ resourceType }} - {{ topic }}</span>
          <el-button size="small" @click="copy">复制</el-button>
        </div>
        <!-- 思维导图：解析成功则渲染树形图，否则回退显示原始文本 -->
        <template v-if="resourceType === '思维导图'">
          <div class="mindmap-tip">
            <el-icon><InfoFilled /></el-icon>
            <span>{{ mindmapData ? '思维导图（可展开/收起节点）' : '思维导图数据解析失败，显示原始内容' }}</span>
            <el-button v-if="mindmapData" text size="small" @click="showRaw = !showRaw" style="margin-left:auto">
              {{ showRaw ? '查看图形' : '查看JSON源码' }}
            </el-button>
          </div>
          <div v-if="mindmapData && !showRaw" class="mindmap-svg-wrap">
            <svg ref="markmapSvg" class="mindmap-svg"></svg>
          </div>
          <pre v-else class="content-pre">{{ content }}</pre>
        </template>
        <pre v-else class="content-pre">{{ content }}</pre>
      </div>

      <el-empty v-else-if="!loading" description="选择知识点和资源类型，点击生成" />
      <el-skeleton v-if="loading" :rows="10" animated />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { generateResource, trackEvent } from '@/api'
import { useProfileStore } from '@/stores/profile'
import { ElMessage } from 'element-plus'
import { InfoFilled } from '@element-plus/icons-vue'
import { Transformer } from 'markmap-lib'
import { Markmap } from 'markmap-view'
import { getUserId } from '@/utils/userId'

const transformer = new Transformer()
const markmapSvg = ref<SVGElement | null>(null)
let markmapInstance: Markmap | null = null

// 将 {name, children} 树结构转换为 Markdown 嵌套列表字符串，供 markmap-lib 解析
const treeToMarkdown = (node: any, depth = 0): string => {
  if (!node || typeof node !== 'object') return ''
  const indent = '  '.repeat(depth)
  const name = String(node.name ?? node.label ?? node.title ?? '').trim() || '(未命名)'
  let md = `${indent}- ${name}\n`
  const children = node.children
  if (Array.isArray(children)) {
    for (const child of children) {
      md += treeToMarkdown(child, depth + 1)
    }
  }
  return md
}

const renderMindmap = async () => {
  if (!mindmapData.value) return
  await nextTick()
  if (!markmapSvg.value) return
  const markdown = treeToMarkdown(mindmapData.value)
  const { root } = transformer.transform(markdown)
  if (!markmapInstance) {
    markmapInstance = Markmap.create(markmapSvg.value, {
      autoFit: true,
      duration: 300,
    }, root)
  } else {
    markmapInstance.setData(root)
    await markmapInstance.fit()
  }
}

const route = useRoute()
const store = useProfileStore()
const topic = ref('冒泡排序')
const resourceType = ref('讲解文档')
const loading = ref(false)
const content = ref('')
const showRaw = ref(false)
const resourceTypes = ['讲解文档', '思维导图', '练习题', '代码案例', '可视化动画推荐']

// 思维导图：容错解析。模型返回可能带说明文字、```json 代码块（不一定在开头），
// 这里依次尝试：原始整体解析 -> 提取代码块 -> 截取首个 { 到最后一个 } 的子串
const mindmapData = computed(() => {
  if (resourceType.value !== '思维导图' || !content.value) return null
  const raw = content.value.trim()

  const tryParse = (s: string) => {
    try {
      const data = JSON.parse(s.trim())
      return data && typeof data === 'object' ? data : null
    } catch {
      return null
    }
  }

  let result = tryParse(raw)
  if (result) return result

  const fenceMatch = raw.match(/```[a-zA-Z]*\n?([\s\S]*?)```/)
  if (fenceMatch?.[1]) {
    result = tryParse(fenceMatch[1])
    if (result) return result
  }

  const first = raw.indexOf('{')
  const last = raw.lastIndexOf('}')
  if (first !== -1 && last !== -1 && last > first) {
    result = tryParse(raw.slice(first, last + 1))
    if (result) return result
  }

  return null
})

watch(content, () => { showRaw.value = false })
watch([mindmapData, showRaw], () => {
  if (mindmapData.value && !showRaw.value) renderMindmap()
})

const defaultProfile = { major: '软件工程', grade: '大二', goal: '期末考试', level: '零基础', style: '动画可视化', weakness: '动态规划' }

const generate = async () => {
  if (!topic.value.trim()) { ElMessage.warning('请输入知识点'); return }
  loading.value = true
  content.value = ''
  try {
    const profile = store.profile || defaultProfile
    const res = await generateResource(resourceType.value, topic.value, profile, getUserId())
    content.value = res.data.content
  } catch (e) {
    ElMessage.error('生成失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}

const copy = () => {
  navigator.clipboard.writeText(content.value)
  trackEvent(getUserId(), 'resource_copy', topic.value, { resource_type: resourceType.value })
  ElMessage.success('已复制')
}

onMounted(() => {
  const t = route.query.topic as string
  if (t) topic.value = t
})
</script>

<style scoped>
.page-container { max-width: 1100px; margin: 0 auto; padding: 20px; }
.result-box { border: 1px solid #e4e7ed; border-radius: 8px; overflow: hidden; }
.result-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 8px 16px; background: #f5f7fa; font-weight: 600; font-size: 14px;
}
.mindmap-tip {
  padding: 6px 16px; background: #ecf5ff; font-size: 13px; color: #409eff;
  display: flex; align-items: center; gap: 6px;
}
.mindmap-svg-wrap {
  padding: 8px; height: 600px;
}
.mindmap-svg {
  width: 100%; height: 100%;
}
.content-pre {
  padding: 16px; margin: 0; white-space: pre-wrap;
  font-family: 'Consolas', monospace; font-size: 13px; line-height: 1.7;
  max-height: 600px; overflow-y: auto;
}
</style>
