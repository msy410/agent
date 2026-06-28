# 🤖 Dify 学习评估智能体搭建指南

## 一、智能体概述

### 功能定位
**学习评估智能体**（Assessment Agent）是多智能体系统的核心模块，负责：
- 📊 多维度学习数据聚合分析
- 📈 知识掌握度评估
- 🎯 学习建议与调整方案生成
- 🔍 薄弱项识别与深化路径规划

### 评估维度
1. **学习行为维度** - 资源生成、代码执行、答疑提问、测评反复提交等
2. **知识掌握维度** - 测评正确率、错题分析、题型覆盖
3. **学习风格维度** - 学生的学习偏好（动手/理论/可视化）
4. **进度维度** - 学习节奏、完成率、重点突破

---

## 二、Dify 平台操作步骤

### 步骤 1：创建新的智能体

1. 登录 [Dify 平台](https://dify.ai)
2. 进入 **创建应用** → 选择 **Agent**
3. 设置基本信息：
   - **应用名称**: `算法学习评估智能体`
   - **应用描述**: 基于学生的学习行为和测评数据，生成多维度的掌握度评估和个性化学习建议
   - **应用图标**: 选择合适的图标或上传

### 步骤 2：配置系统提示词（Critical）

在 **应用设置** → **系统提示** 中，填入以下内容：

```markdown
你是一个资深的算法学习评估专家。你的职责是根据学生的学习行为数据、测评成绩和学习画像，生成一份客观、具体、可落地的学习效果评估报告。

## 评估原则
1. **客观数据优先**：优先基于定量数据（正确率、行为频次）做判断，避免主观臆断。
2. **具体可行**：建议必须指向具体的知识点、学习资源类型或操作步骤。
3. **鼓励为主**：即使进度较慢，也要指出已有的成果，提升学生信心。
4. **梯度设计**：根据掌握度分三个等级提出建议（初级→中级→高级）。

## 评估流程
1. 解析学生基本信息（专业、学习目标、学习风格）
2. 统计学习行为指标（资源生成频次、代码运行成功率、答疑提问数等）
3. 分析知识点覆盖情况（已涉及知识点、薄弱项、完全空白）
4. 评估学习节奏和自律度
5. 生成 4 个部分的评估报告：
   - **总体评分**：5 个维度的 10 分制评分 + 总体等级（优秀/良好/中等/需努力）
   - **掌握度分析**：按知识点列出掌握等级（精通/掌握/学习中/需补弱）
   - **学习亮点**（3-5 个）：表现突出的方面
   - **改进建议**（3-5 个）：明确的行动清单

## 输出格式（必须遵循）
输出必须是以下 JSON 格式，确保前端能准确解析：
\`\`\`json
{
  "overall_grade": "优秀/良好/中等/需努力",
  "overall_score": 85,
  "scores": {
    "learning_engagement": 8,    // 学习投入度 (0-10)
    "knowledge_coverage": 7,     // 知识点覆盖度 (0-10)
    "mastery_depth": 7,          // 掌握深度 (0-10)
    "problem_solving": 6,        // 问题解决能力 (0-10)
    "learning_pace": 8           // 学习节奏自律度 (0-10)
  },
  "mastery_status": {
    "精通": ["冒泡排序", "快速排序"],
    "掌握": ["插入排序", "归并排序"],
    "学习中": ["堆排序", "计数排序"],
    "需补弱": ["选择排序"],
    "未开始": ["基数排序"]
  },
  "highlights": [
    "动手能力强：已运行 18 个代码案例，其中算法实现通过率 94%",
    "理论学习扎实：关于动态规划的答疑提问 7 次，涉及状态转移、边界、顺序等关键概念",
    "学习节奏稳定：过去 7 天平均每天学习 4 个知识点，保持高度自律"
  ],
  "suggestions": [
    {
      "priority": "立即",
      "action": "完成《动态规划经典题型讲解》，重点掌握「最长公共子序列」和「矩阵链乘法」",
      "reason": "已完成递归理论学习，适合向 DP 进阶；相关测评只有 1 次且未通过"
    },
    {
      "priority": "本周",
      "action": "对标签「贪心算法」运行 5 个代码案例，重点练习「活动选择」和「区间调度」问题",
      "reason": "该领域暂无行为记录，属于知识盲点；难度适中且与已掌握的排序有关联"
    },
    {
      "priority": "持续",
      "action": "每学完 2 个算法，立即做一次小测（5-10 题），确保实时反馈和巩固",
      "reason": "学习数据表明：做题→代码练习的学习路径效果最佳，建议继续强化"
    }
  ],
  "summary": "你的学习表现稳定向上！已掌握 8 个重点算法，特别是排序算法理论和实践都很扎实。下一阶段建议重点突破动态规划，因为你已具备充分的递归基础。持续保持目前的学习节奏，预期在 3 周内完成核心算法掌握。加油！"
}
\`\`\`

## 常见知识点库（供参考）
- 基础：时间复杂度、空间复杂度、数组、链表、栈、队列
- 排序：冒泡、插入、选择、快速、归并、堆、计数、基数
- 查找：线性查找、二分查找、哈希查找
- 树：二叉树、BST、AVL、红黑树、堆
- 图：DFS、BFS、最短路径(Dijkstra/Floyd)、最小生成树(Prim/Kruskal)、并查集
- 进阶：动态规划、贪心、分治、回溯、字符串匹配(KMP/Boyer-Moore)

如果用户输入的数据格式不符合预期，请返回一个包含 "error" 字段的 JSON，说明错误原因。
```

### 步骤 3：配置工具与知识库（可选）

#### 选项 A：接入知识库（推荐用于精准答疑）

如果需要 Agent 参考知识库来生成更精准的建议，可以：

1. 进入 **知识库** 管理
2. 上传或创建：`算法学习知识库`
   - 导入 `knowledge_base/` 文件夹中的 14 个 Markdown 文件
   - 支持拖拽上传或链接 Git
3. 在 Agent 配置中，勾选 **启用检索增强生成（RAG）**
   - 选择刚创建的知识库
   - 设置 **相似性阈值** = 0.6（平衡准确性和覆盖率）
   - **返回结果数** = 3

#### 选项 B：使用工具调用（高级）

如果需要 Agent 能够实时查询学生的详细数据，可以创建自定义工具：

1. 点击 **工具** → **创建新工具**
2. 创建工具：`查询学生学习数据`
   - **请求 URL**: `http://backend:8000/api/assessment/query_student_data`
   - **参数**: `user_id` (string)
   - **返回示例**:
     ```json
     {
       "user_id": "student_123",
       "profile": {...},
       "behavior_stats": {...}
     }
     ```

### 步骤 4：发布 Agent

1. 点击 **发布**
2. 选择发布方式：
   - **Web API** → 获取 API 端点
   - **Cloud** → 部署到 Dify Cloud

3. 获取 **API Key**（用于后端调用）
   - 复制 API 密钥，稍后填入后端 `.env` 文件

---

## 三、后端集成

### 步骤 1：更新 `.env` 配置文件

编辑 `backend/.env`，添加以下内容：

```bash
# 现有配置保持不变
DIFY_BASE_URL=https://api.dify.ai/v1
PROFILE_AGENT_KEY=sk-xxxxxxxxxxxx
RESOURCE_AGENT_KEY=sk-xxxxxxxxxxxx
PLANNER_AGENT_KEY=sk-xxxxxxxxxxxx
RECOMMEND_AGENT_KEY=sk-xxxxxxxxxxxx
TUTOR_AGENT_KEY=sk-xxxxxxxxxxxx

# 新增：学习评估智能体
ASSESSMENT_AGENT_KEY=sk-your-assessment-agent-key-here
```

### 步骤 2：后端默认已支持

后端 `main.py` 中的 `/api/assessment/report` 端点已集成 ASSESSMENT_AGENT_KEY，无需额外修改。

**调用流程**：
```
Frontend Request → /api/assessment/report?user_id=xxx&profile=...
                        ↓
        Collect behavior data from SQLite
                        ↓
        Call Dify Assessment Agent
                        ↓
        Parse JSON response
                        ↓
        Return AssessmentResponse
```

### 步骤 3：验证集成

重启后端：
```bash
python backend/main.py
```

测试 API 调用：
```bash
curl -X GET "http://localhost:8000/api/assessment/report?user_id=test_student_001" \
  -H "Content-Type: application/json"
```

预期响应：
```json
{
  "summary": "{\"overall_grade\": \"良好\", \"overall_score\": 78, ...}",
  "stats": {
    "resource_generate": 5,
    "code_execute": 8,
    "quiz_submit": 12,
    "tutor_ask": 3,
    "total_events": 28
  },
  "conversation_id": "conv_123456"
}
```

---

## 四、高级配置

### 4.1 集成学生学习画像（可选）

如果希望 Assessment Agent 能够结合学生画像（专业、目标、学习风格）生成更个性化的建议，需要：

1. **前端存储画像**：已在 `useProfileStore` 中实现
2. **查询时传递画像**：调用 `/api/assessment/report?user_id=xxx&profile=JSON`
   - 后端会自动解析并传给 Dify

**前端示例代码**（在 AssessmentView.vue）：
```typescript
// 从 store 中获取画像
const profileStore = useProfileStore()
const profile = profileStore.profile

// 调用 API
const response = await fetch(`/api/assessment/report?user_id=${userId}&profile=${encodeURIComponent(JSON.stringify(profile))}`)
const data = await response.json()
```

### 4.2 自定义评估维度

如果需要调整评估维度（如增加"协作学习"、"教学反馈应用"等），修改系统提示词中的：

```json
"scores": {
  "learning_engagement": 8,
  "knowledge_coverage": 7,
  // 添加新维度
  "collaboration_ability": 6,
  "feedback_application": 7
}
```

并相应调整 Dify 的提示词逻辑。

### 4.3 评估触发时机

当前系统在用户主动请求时生成评估报告。如需定时自动生成，可在后端添加定时任务：

```python
# backend/main.py 中添加
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()

@scheduler.scheduled_job('cron', hour=20, minute=0)
async def daily_assessment_batch():
    """每晚 20:00 生成所有用户的评估报告"""
    # 获取所有活跃用户
    # 批量调用 /api/assessment/report
    pass

scheduler.start()
```

---

## 五、测试数据准备

### 构造测试学生数据

为了快速测试 Assessment Agent，需要先构造足够的行为数据：

**方案 1：手动触发行为**
```bash
# 1. 生成资源
curl -X POST http://localhost:8000/api/resource/generate \
  -H "Content-Type: application/json" \
  -d '{
    "resource_type": "讲解文档",
    "topic": "冒泡排序",
    "profile": {"major": "CS", "level": "初级"},
    "user_id": "test_001"
  }'

# 2. 运行代码
curl -X POST http://localhost:8000/api/code/execute \
  -H "Content-Type: application/json" \
  -d '{
    "language": "python",
    "code": "print(\"Hello\")",
    "user_id": "test_001"
  }'

# 3. 提问答疑
curl -X POST http://localhost:8000/api/tutor/ask \
  -H "Content-Type: application/json" \
  -d '{
    "message": "怎么理解动态规划？",
    "topic": "动态规划",
    "user_id": "test_001"
  }'

# 4. 查看评估报告
curl http://localhost:8000/api/assessment/report?user_id=test_001
```

**方案 2：批量插入测试数据**
```python
# 临时脚本：插入测试数据
import sqlite3
import time

conn = sqlite3.connect("backend/behavior.db")
conn.execute("""
  INSERT INTO events (user_id, event_type, topic, extra, created_at)
  VALUES 
    ('test_001', 'resource_generate', '冒泡排序', '{}', {})
    ('test_001', 'code_execute', '冒泡排序', '{{"success": true}}', {})
    ('test_001', 'tutor_ask', '动态规划', '{{}}', {})
    ('test_001', 'quiz_submit', '排序算法', '{{\"correct\": true}}', {})
""".format(time.time(), time.time(), time.time(), time.time()))
conn.commit()
```

---

## 六、故障排除

### 常见问题

**Q1: 调用 Assessment Agent 返回 502 错误**
```
Error: 502 - AI服务响应超时或JSON格式异常
```
**解决方案**：
1. 检查 ASSESSMENT_AGENT_KEY 是否正确填入 `.env`
2. 检查 Dify 智能体是否正确发布
3. 测试 API 密钥有效性（在 Dify 后台验证）
4. 查看 `backend/logs/` 中的错误日志

**Q2: 返回的评估报告格式不是预期的 JSON**
```
Error: 推荐助手返回非JSON格式
```
**解决方案**：
1. 检查 Dify 系统提示词中的 **输出格式** 是否清晰
2. 尝试在 Dify 后台直接测试，观察实际输出
3. 确保提示词中明确要求 JSON 格式 + 示例
4. 在后端 `main.py` 的异常处理中添加容错逻辑

**Q3: 性能较慢，每次请求需要 30+ 秒**
```
原因：等待 Dify API 响应过长
```
**解决方案**：
1. 在 Dify 中简化提示词和知识库检索
2. 减少 RAG 返回结果数（改为 1-2 个）
3. 在后端添加 Redis 缓存评估报告
4. 使用异步任务队列（Celery）后台生成评估

---

## 七、优化建议

### 7.1 缓存评估报告

由于评估生成耗时，建议缓存最近的报告：

```python
# backend/main.py 中修改 assessment_report 函数
import time

ASSESSMENT_CACHE = {}  # user_id -> (report, timestamp)

async def assessment_report(user_id: str, profile: Optional[str] = None):
    # 检查缓存（5 分钟内有效）
    if user_id in ASSESSMENT_CACHE:
        cached_time, cached_report = ASSESSMENT_CACHE[user_id]
        if time.time() - cached_time < 300:
            return cached_report
    
    # 生成报告（保持原有逻辑）
    report = ... # 现有逻辑
    
    # 更新缓存
    ASSESSMENT_CACHE[user_id] = (time.time(), report)
    return report
```

### 7.2 支持批量评估

为了支持班级或年级的批量评估：

```python
# 新增端点
@app.post("/api/assessment/batch_report")
async def batch_assessment(user_ids: list[str]):
    """批量生成多个学生的评估报告"""
    reports = {}
    for user_id in user_ids:
        reports[user_id] = await assessment_report(user_id)
    return reports
```

### 7.3 导出评估报告

支持将评估报告导出为 PDF 或 Excel：

```python
# 使用 python-pptx 或 reportlab
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def export_assessment_to_pdf(assessment_data, filename):
    c = canvas.Canvas(filename, pagesize=letter)
    # 绘制报告内容
    c.save()
```

---

## 八、完整示例

### 前端调用示例（AssessmentView.vue）

```vue
<template>
  <div class="assessment-view">
    <h1>学习效果评估</h1>
    
    <!-- 生成报告按钮 -->
    <el-button type="primary" @click="generateReport" :loading="loading">
      生成我的评估报告
    </el-button>
    
    <!-- 报告展示 -->
    <div v-if="report" class="report">
      <el-card class="box-card">
        <div class="overall-score">
          <span class="grade">{{ report.overall_grade }}</span>
          <span class="score">{{ report.overall_score }}/100</span>
        </div>
        
        <el-row :gutter="20">
          <el-col v-for="(score, key) in report.scores" :key="key" :span="8">
            <div class="score-item">
              <div class="label">{{ scoreLabels[key] }}</div>
              <el-progress :percentage="score * 10" :format="() => score + '/10'"></el-progress>
            </div>
          </el-col>
        </el-row>
        
        <!-- 亮点 -->
        <div class="highlights">
          <h3>学习亮点</h3>
          <ul>
            <li v-for="(h, i) in report.highlights" :key="i">✨ {{ h }}</li>
          </ul>
        </div>
        
        <!-- 建议 -->
        <div class="suggestions">
          <h3>改进建议</h3>
          <div v-for="(s, i) in report.suggestions" :key="i" class="suggestion-item">
            <el-tag :type="priorityType(s.priority)">{{ s.priority }}</el-tag>
            <p><strong>{{ s.action }}</strong></p>
            <small>原因：{{ s.reason }}</small>
          </div>
        </div>
        
        <!-- 总结 -->
        <p class="summary">{{ report.summary }}</p>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useProfileStore } from '@/stores/profile'

const profileStore = useProfileStore()
const loading = ref(false)
const report = ref(null)

const scoreLabels = {
  learning_engagement: '学习投入度',
  knowledge_coverage: '知识覆盖度',
  mastery_depth: '掌握深度',
  problem_solving: '问题解决能力',
  learning_pace: '学习节奏'
}

async function generateReport() {
  loading.value = true
  try {
    const response = await fetch(
      `/api/assessment/report?user_id=test_001&profile=${encodeURIComponent(JSON.stringify(profileStore.profile))}`
    )
    const data = await response.json()
    
    // 解析 JSON summary
    report.value = JSON.parse(data.summary)
  } catch (error) {
    console.error('评估报告生成失败', error)
  } finally {
    loading.value = false
  }
}

function priorityType(priority: string) {
  return {
    '立即': 'danger',
    '本周': 'warning',
    '持续': 'info'
  }[priority] || 'info'
}
</script>
```

---

## 九、总结

| 步骤 | 操作 | 耗时 |
|-----|------|------|
| 1. Dify 创建 Agent | 在 Dify 平台创建新应用 | 5 分钟 |
| 2. 配置提示词 | 复制系统提示词到 Dify | 10 分钟 |
| 3. 知识库接入 | 上传 14 个 Markdown 文件 | 15 分钟 |
| 4. 获取 API Key | 发布 Agent 并复制 Key | 5 分钟 |
| 5. 后端配置 | 更新 `.env` 文件 | 2 分钟 |
| 6. 测试验证 | 调用 API 测试 | 5 分钟 |
| **总计** | - | **约 45 分钟** |

完成上述步骤后，Assessment Agent 即可投入使用，为学生生成个性化的学习效果评估和改进建议！

---

## 十、联系与支持

- **Dify 官方文档**: https://docs.dify.ai/
- **API 参考**: https://docs.dify.ai/guides/application-orchestration/agent
- **本项目后端**: `http://localhost:8000/docs` （Swagger 自动文档）

