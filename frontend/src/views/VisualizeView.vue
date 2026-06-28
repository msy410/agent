<template>
  <div class="page-container">
    <el-card>
      <template #header><span>🎬 算法可视化</span></template>

      <el-form :inline="true" style="margin-bottom:16px">
        <el-form-item label="知识点">
          <el-input v-model="topic" placeholder="如：冒泡排序、DFS、二叉树..." style="width:220px" @keyup.enter="query" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="query" :loading="loading">查找可视化</el-button>
        </el-form-item>
      </el-form>

      <div class="quick-tags">
        <span class="quick-label">快速选择：</span>
        <el-tag
          v-for="t in quickTopics"
          :key="t"
          style="margin:0 8px 8px 0; cursor:pointer"
          @click="topic = t; query()"
        >
          {{ t }}
        </el-tag>
      </div>

      <el-skeleton v-if="loading" :rows="6" animated />

      <template v-else-if="result">
        <el-alert v-if="result.available" type="success" :closable="false" style="margin-bottom:12px">
          已找到「{{ result.name }}」，来源：VisuAlgo
        </el-alert>
        <div v-if="result.available" class="iframe-wrap">
          <iframe :src="result.url" frameborder="0" class="visualize-frame"></iframe>
        </div>
        <el-empty v-else description="暂无该知识点对应的可视化资源，换一个关键词试试">
          <el-link :href="'https://visualgo.net'" target="_blank">前往 VisuAlgo 浏览全部可视化 →</el-link>
        </el-empty>
      </template>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getVisualizeUrl } from '@/api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const topic = ref('')
const loading = ref(false)
const result = ref<any>(null)
const quickTopics = ['冒泡排序', 'DFS/BFS', '二叉树', '最短路径', '哈希表', '动态规划', '链表/栈/队列', '并查集']

const query = async () => {
  if (!topic.value.trim()) { ElMessage.warning('请输入知识点'); return }
  loading.value = true
  result.value = null
  try {
    const res = await getVisualizeUrl(topic.value)
    result.value = res.data
  } catch (e) {
    ElMessage.error('查询失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  const t = route.query.topic as string
  if (t) {
    topic.value = t
    query()
  }
})
</script>

<style scoped>
.page-container { width: 100%; margin: 0; padding: 0; }
.quick-tags { margin-bottom: 16px; }
.quick-label { color: #606266; font-size: 14px; margin-right: 4px; }
.iframe-wrap { border: 1px solid #e4e7ed; border-radius: 8px; overflow-x: auto; overflow-y: hidden; width: 100%; }
.visualize-frame { display: block; width: 100%; min-width: 1100px; height: calc(100vh - 260px); min-height: 600px; border: none; }
</style>
