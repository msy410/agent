<template>
  <div class="page-container">
    <el-card class="chat-card">
      <template #header>
        <span>🎯 学习画像采集</span>
      </template>

      <div class="chat-messages" ref="msgBox">
        <div v-for="(msg, i) in messages" :key="i" :class="['msg', msg.role]">
          <el-avatar :icon="msg.role === 'user' ? 'UserFilled' : 'Service'" :size="32" />
          <div class="bubble">
            <pre>{{ msg.content }}</pre>
            <!-- 显示最终JSON画像 -->
            <div v-if="msg.role === 'assistant' && msg.profile" class="profile-card">
              <el-descriptions title="你的学习画像" :column="2" border size="small">
                <el-descriptions-item label="专业">{{ msg.profile.major }}</el-descriptions-item>
                <el-descriptions-item label="年级">{{ msg.profile.grade }}</el-descriptions-item>
                <el-descriptions-item label="目标">{{ msg.profile.goal }}</el-descriptions-item>
                <el-descriptions-item label="水平">{{ msg.profile.level }}</el-descriptions-item>
                <el-descriptions-item label="风格">{{ msg.profile.style }}</el-descriptions-item>
                <el-descriptions-item label="薄弱项">{{ msg.profile.weakness }}</el-descriptions-item>
              </el-descriptions>
              <el-button type="primary" style="margin-top:12px" @click="goToResources">
                去生成学习资源 →
              </el-button>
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
          placeholder="输入你的回答..."
          @keyup.enter="sendMessage"
          :disabled="loading || finished"
        />
        <el-button type="primary" @click="sendMessage" :loading="loading" :disabled="finished">
          发送
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { profileChat } from '@/api'
import { Loading } from '@element-plus/icons-vue'
import { useProfileStore } from '@/stores/profile'

const router = useRouter()
const store = useProfileStore()
const messages = ref<any[]>([])
const inputText = ref('')
const loading = ref(false)
const finished = ref(false)
const conversationId = ref('')
const userId = ref('user_' + Date.now())
const msgBox = ref<HTMLElement | null>(null)

onMounted(() => {
  messages.value.push({
    role: 'assistant',
    content: '你好！我是你的算法课学习助手，我会通过几个问题了解你的情况，为你生成个性化学习方案。\n\n你目前学习的专业是什么？'
  })
})

const scrollToBottom = () => {
  nextTick(() => {
    if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight
  })
}

const extractProfile = (text: string) => {
  const match = text.match(/\{[^{}]*"major"[^{}]*\}/)
  if (match) {
    try { return JSON.parse(match[0]) } catch { return null }
  }
  return null
}

const sendMessage = async () => {
  if (!inputText.value.trim() || loading.value) return
  const text = inputText.value.trim()
  inputText.value = ''
  messages.value.push({ role: 'user', content: text })
  scrollToBottom()
  loading.value = true

  try {
    const res = await profileChat(text, conversationId.value, userId.value)
    const data = res.data
    conversationId.value = data.conversation_id
    const profile = extractProfile(data.answer)
    messages.value.push({
      role: 'assistant',
      content: data.answer,
      profile
    })
    if (profile) {
      store.setProfile(profile)
      finished.value = true
    }
  } catch (e) {
    messages.value.push({ role: 'assistant', content: '请求失败，请检查后端服务是否运行。' })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const goToResources = () => router.push('/resources')
</script>

<style scoped>
.page-container { max-width: 800px; margin: 0 auto; padding: 20px; }
.chat-card { height: calc(100vh - 120px); display: flex; flex-direction: column; }
.chat-messages {
  flex: 1; overflow-y: auto; height: calc(100vh - 260px);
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
.input-row { display: flex; gap: 10px; padding-top: 12px; }
.input-row .el-input { flex: 1; }
.profile-card { margin-top: 12px; }
.loading-icon { animation: spin 1s linear infinite; }
@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
</style>
