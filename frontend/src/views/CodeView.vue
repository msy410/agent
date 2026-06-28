<template>
  <div class="page-container">
    <el-card>
      <template #header><span>💻 在线代码执行</span></template>

      <div class="toolbar">
        <el-select v-model="language" style="width:160px" @change="onLanguageChange">
          <el-option v-for="l in languages" :key="l.value" :label="l.label" :value="l.value" />
        </el-select>
        <el-button type="primary" @click="run" :loading="loading">▶ 运行</el-button>
        <el-button @click="resetCode">重置示例</el-button>
      </div>

      <el-input
        v-model="code"
        type="textarea"
        :rows="14"
        class="code-input"
        placeholder="在此输入代码..."
      />

      <el-collapse style="margin-top:12px">
        <el-collapse-item title="标准输入 (stdin，可选)" name="stdin">
          <el-input v-model="stdin" type="textarea" :rows="3" placeholder="如果程序需要从标准输入读取数据，在此填写" />
        </el-collapse-item>
      </el-collapse>

      <div v-if="result" class="result-box">
        <div class="result-header">
          <el-tag :type="result.success ? 'success' : 'danger'">
            {{ result.success ? '运行成功' : '运行失败' }}
          </el-tag>
          <span class="exit-code">退出码：{{ result.exit_code }}</span>
        </div>
        <div class="output-section">
          <div class="output-label">stdout</div>
          <pre class="output-pre stdout">{{ result.stdout || '(无输出)' }}</pre>
        </div>
        <div class="output-section" v-if="result.stderr">
          <div class="output-label">stderr</div>
          <pre class="output-pre stderr">{{ result.stderr }}</pre>
        </div>
      </div>
      <el-skeleton v-if="loading" :rows="4" animated style="margin-top:16px" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { executeCode } from '@/api'
import { ElMessage } from 'element-plus'
import { getUserId } from '@/utils/userId'

const languages = [
  { value: 'python', label: 'Python 3' },
  { value: 'cpp', label: 'C++' },
  { value: 'c', label: 'C' },
  { value: 'java', label: 'Java' },
  { value: 'javascript', label: 'JavaScript' },
]

const samples: Record<string, string> = {
  python: `def bubble_sort(arr):\n    n = len(arr)\n    for i in range(n):\n        for j in range(n - i - 1):\n            if arr[j] > arr[j + 1]:\n                arr[j], arr[j + 1] = arr[j + 1], arr[j]\n    return arr\n\nprint(bubble_sort([5, 2, 9, 1, 5, 6]))\n`,
  cpp: `#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    vector<int> arr = {5, 2, 9, 1, 5, 6};\n    sort(arr.begin(), arr.end());\n    for (int x : arr) cout << x << " ";\n    cout << endl;\n    return 0;\n}\n`,
  c: `#include <stdio.h>\n\nint main() {\n    int arr[] = {5, 2, 9, 1, 5, 6};\n    int n = sizeof(arr) / sizeof(arr[0]);\n    for (int i = 0; i < n; i++)\n        for (int j = 0; j < n - i - 1; j++)\n            if (arr[j] > arr[j + 1]) {\n                int t = arr[j]; arr[j] = arr[j + 1]; arr[j + 1] = t;\n            }\n    for (int i = 0; i < n; i++) printf("%d ", arr[i]);\n    printf("\\n");\n    return 0;\n}\n`,
  java: `import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        int[] arr = {5, 2, 9, 1, 5, 6};\n        Arrays.sort(arr);\n        System.out.println(Arrays.toString(arr));\n    }\n}\n`,
  javascript: `function bubbleSort(arr) {\n  for (let i = 0; i < arr.length; i++) {\n    for (let j = 0; j < arr.length - i - 1; j++) {\n      if (arr[j] > arr[j + 1]) [arr[j], arr[j + 1]] = [arr[j + 1], arr[j]];\n    }\n  }\n  return arr;\n}\nconsole.log(bubbleSort([5, 2, 9, 1, 5, 6]));\n`,
}

const language = ref('python')
const code = ref(samples.python || '')
const stdin = ref('')
const loading = ref(false)
const result = ref<any>(null)

onMounted(() => resetCode())

const onLanguageChange = () => resetCode()
const resetCode = () => { code.value = samples[language.value] || '' }

const run = async () => {
  if (!code.value.trim()) { ElMessage.warning('请输入代码'); return }
  loading.value = true
  result.value = null
  try {
    const res = await executeCode(language.value, code.value, stdin.value, getUserId())
    result.value = res.data
  } catch (e) {
    ElMessage.error('执行失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.page-container { max-width: 900px; margin: 0 auto; padding: 20px; }
.toolbar { display: flex; gap: 12px; margin-bottom: 12px; }
.code-input :deep(textarea) { font-family: 'Consolas', monospace; font-size: 13px; }
.result-box { margin-top: 16px; border: 1px solid #e4e7ed; border-radius: 8px; overflow: hidden; }
.result-header { display: flex; align-items: center; gap: 12px; padding: 10px 16px; background: #f5f7fa; }
.exit-code { color: #909399; font-size: 13px; }
.output-section { padding: 0 16px 12px; }
.output-label { font-size: 12px; color: #909399; margin: 8px 0 4px; }
.output-pre { margin: 0; padding: 12px; border-radius: 6px; white-space: pre-wrap; font-family: 'Consolas', monospace; font-size: 13px; max-height: 300px; overflow-y: auto; }
.output-pre.stdout { background: #f0f9eb; color: #303133; }
.output-pre.stderr { background: #fef0f0; color: #f56c6c; }
</style>
