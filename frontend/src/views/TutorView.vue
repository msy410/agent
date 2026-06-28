<template>
  <div class="page-container">
    <el-card class="chat-card">
      <template #header>
        <span>🆘 智能辅导答疑</span>
      </template>

      <div class="topic-row">
        <span class="topic-label">当前知识点（可选，便于精准解答）：</span>
        <el-input v-model="topic" placeholder="如：动态规划" style="width:200px" size="small" />
      </div>

      <div class="chat-messages" ref="msgBox">
        <div v-for="(msg, i) in messages" :key="i" :class="['msg', msg.role]">
          <el-avatar :icon="msg.role === 'user' ? 'UserFilled' : 'Service'" :size="32" />
          <div class="bubble">
            <pre>{{ msg.content }}</pre>
            <div v-if="msg.role === 'assistant'" class="quick-links">
              <el-button size="small" text @click="goToVisualize">🎬 查看相关算法可视化</el-button>
              <el-button size="small" text @click="goToResources">📚 生成该知识点学习资源</el-button>
            </div>
          </div>
        </div>
        <div v-if="loading" class="msg assistant">
          <el-avatar icon="Service" :size="32" />
          <div class="bubble"><el-icon class="loading-icon"><Loading /></el-icon> 思考中...</div>
        </div>
      </div>

      <div class="input-row">
        <el-input
          v-model="inputText"
          placeholder="输入你的问题，例如：什么是动态规划？我没看懂这道题怎么做..."
          @keyup.enter="sendMessage"
          :disabled="loading"
        />
        <el-button type="primary" @click="sendMessage" :loading="loading">发送</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { askTutor, trackEvent } from '@/api'
import { Loading } from '@element-plus/icons-vue'
import { getUserId } from '@/utils/userId'

const router = useRouter()
const messages = ref<any[]>([])
const inputText = ref('')
const topic = ref('')
const loading = ref(false)
const conversationId = ref('')
const msgBox = ref<HTMLElement | null>(null)

onMounted(() => {
  messages.value.push({
    role: 'assistant',
    content: '你好！我是智能答疑助手，遇到看不懂的知识点或解不出的题目都可以问我，我会尽量用详细的文字和举例帮你讲清楚。'
  })
})

const scrollToBottom = () => {
  nextTick(() => {
    if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight
  })
}

const sendMessage = async () => {
  if (!inputText.value.trim() || loading.value) return
  const text = inputText.value.trim()
  inputText.value = ''
  messages.value.push({ role: 'user', content: text })
  scrollToBottom()
  loading.value = true

  try {
    const res = await askTutor(text, conversationId.value, getUserId(), topic.value)
    const data = res.data
    conversationId.value = data.conversation_id
    messages.value.push({ role: 'assistant', content: data.answer })
    trackEvent(getUserId(), 'tutor_ask', topic.value || text.slice(0, 30))
  } catch (e) {
    messages.value.push({ role: 'assistant', content: '请求失败，请检查后端服务是否运行。' })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const goToVisualize = () => router.push({ path: '/visualize', query: { topic: topic.value } })
const goToResources = () => router.push({ path: '/resources', query: { topic: topic.value } })
</script>

<style scoped>
.page-container { max-width: 800px; margin: 0 auto; padding: 20px; }
.topic-row { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; }
.topic-label { color: #606266; font-size: 13px; }
.chat-card { height: calc(100vh - 120px); display: flex; flex-direction: column; }
.chat-messages {
  flex: 1; overflow-y: auto; height: calc(100vh - 320px);
  padding: 10px; display: flex; flex-direction: column; gap: 16px;
}
.msg { display: flex; gap: 10px; align-items: flex-start; }
.msg.user { flex-direction: row-reverse; }
.bubble {
  background: #f4f4f5; border-radius: 12px; padding: 10px 14px;
  max-width: 75%; font-size: 14px; line-height: 1.6;
}
.msg.user .bubble { background: #409eff; color: white; }
.bubble pre { white-space: pre-wrap; margin: 0; font-family: inherit; }
.quick-links { margin-top: 8px; display: flex; gap: 4px; flex-wrap: wrap; }
.input-row { display: flex; gap: 10px; padding-top: 12px; }
.input-row .el-input { flex: 1; }
.loading-icon { animation: spin 1s linear infinite; }
@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
</style>
