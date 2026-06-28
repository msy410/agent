# 🚀 Dify 学习评估智能体 - 快速开始检查清单

## 核心配置（5分钟）

### Step 1: Dify 平台配置
- [ ] 登录 https://dify.ai
- [ ] 创建新应用 → 选择 **Agent**
- [ ] 应用名称：`算法学习评估智能体`
- [ ] 复制下方系统提示词到 Dify
- [ ] 发布应用并获取 **API Key**

### Step 2: 后端配置
- [ ] 编辑 `backend/.env`
- [ ] 添加：`ASSESSMENT_AGENT_KEY=sk-your-key-here`
- [ ] 保存并重启后端：`python backend/main.py`

### Step 3: 验证集成
```bash
# 在项目根目录运行
python test_assessment_integration.py
```

---

## 系统提示词（复制到 Dify）

```markdown
你是一个资深的算法学习评估专家。你的职责是根据学生的学习行为数据、测评成绩和学习画像，生成一份客观、具体、可落地的学习效果评估报告。

## 评估原则
1. **客观数据优先**：优先基于定量数据（正确率、行为频次）做判断
2. **具体可行**：建议必须指向具体的知识点、学习资源或操作步骤
3. **鼓励为主**：即使进度较慢，也要指出已有的成果
4. **梯度设计**：根据掌握度分三个等级提出建议（初级→中级→高级）

## 输出格式（必须严格遵循 JSON）

你必须生成以下 JSON 格式的评估报告，确保前端能准确解析：

\`\`\`json
{
  "overall_grade": "优秀|良好|中等|需努力",
  "overall_score": 85,
  "scores": {
    "learning_engagement": 8,      // 学习投入度 (0-10)
    "knowledge_coverage": 7,       // 知识覆盖度 (0-10)
    "mastery_depth": 7,            // 掌握深度 (0-10)
    "problem_solving": 6,          // 问题解决能力 (0-10)
    "learning_pace": 8             // 学习节奏自律度 (0-10)
  },
  "mastery_status": {
    "精通": ["知识点1", "知识点2"],
    "掌握": ["知识点3"],
    "学习中": ["知识点4"],
    "需补弱": ["知识点5"],
    "未开始": []
  },
  "highlights": [
    "亮点1",
    "亮点2",
    "亮点3"
  ],
  "suggestions": [
    {
      "priority": "立即|本周|持续",
      "action": "具体行动",
      "reason": "原因说明"
    }
  ],
  "summary": "整体评价和鼓励文字"
}
\`\`\`

## 评分规则

### 学习投入度 (learning_engagement)
- 9-10: 每天参与 3+ 项学习活动
- 7-8: 每天参与 1-2 项学习活动
- 5-6: 三天两头参与学习
- 3-4: 学习频率低
- 1-2: 几乎不参与学习

### 知识覆盖度 (knowledge_coverage)
- 9-10: 覆盖 90%+ 的知识点
- 7-8: 覆盖 70-89% 的知识点
- 5-6: 覆盖 50-69% 的知识点
- 3-4: 覆盖 30-49% 的知识点
- 1-2: 覆盖 <30% 的知识点

### 掌握深度 (mastery_depth)
- 9-10: 测评正确率 >90%，有代码实践
- 7-8: 正确率 70-90%，有部分代码实践
- 5-6: 正确率 50-69%，很少代码实践
- 3-4: 正确率 <50%
- 1-2: 测评正确率极低或无测评数据

### 问题解决能力 (problem_solving)
- 9-10: 代码执行成功率 >85%，涉及 5+ 种不同算法
- 7-8: 成功率 70-85%，涉及 3-4 种算法
- 5-6: 成功率 50-69%，涉及 1-2 种算法
- 3-4: 成功率 <50%，算法种类少
- 1-2: 几乎无代码执行记录或全部失败

### 学习节奏 (learning_pace)
- 9-10: 过去 7 天每天都参与学习，完成率 >90%
- 7-8: 过去 7 天有 5+ 天参与，完成率 70-90%
- 5-6: 过去 7 天有 3-4 天参与，完成率 50-69%
- 3-4: 过去 7 天有 1-2 天参与，完成率 <50%
- 1-2: 学习极其不规律

## 常见知识点库

基础: 时间复杂度、空间复杂度、数组、链表、栈、队列
排序: 冒泡、插入、选择、快速、归并、堆、计数、基数
查找: 线性查找、二分查找、哈希查找
树: 二叉树、BST、AVL、红黑树、堆
图: DFS、BFS、最短路径、最小生成树、并查集
高级: 动态规划、贪心、分治、回溯、字符串匹配

## 提示

- 如果收到的数据中 behavior_stats 为空或 profile 不完整，请基于现有数据进行合理评估
- 输出必须是有效的 JSON 格式，前端会直接解析
- 如果无法生成有效 JSON，返回包含 "error" 字段的 JSON 说明原因
```

---

## 文件清单

已创建的配置和实现文件：

### 📚 文档
- [DIFY_ASSESSMENT_AGENT_GUIDE.md](DIFY_ASSESSMENT_AGENT_GUIDE.md) - **完整搭建指南**（推荐首先阅读）
- [DIFY_ASSESSMENT_PROMPTS_LIBRARY.md](DIFY_ASSESSMENT_PROMPTS_LIBRARY.md) - 多个版本的系统提示词

### 💻 代码
- [AssessmentView.enhanced.vue](AssessmentView.enhanced.vue) - 改进的前端组件
- [test_assessment_integration.py](test_assessment_integration.py) - 集成测试脚本

### ⚙️ 后端
- 已在 `backend/main.py` 中实现的 API 端点：
  - `GET /api/assessment/report` - 生成评估报告
  - `POST /api/track/event` - 记录学习行为
  - 其他 9 个智能体 API 端点

---

## 快速测试

### 本地测试（无需 Dify API Key）
```bash
python test_assessment_integration.py
```

预期输出：
- ✓ 已为用户插入 10 条行为记录
- ✓ 本地评估成功（返回 summary、stats）
- ⚠ ASSESSMENT_AGENT_KEY 未配置，跳过 Dify 测试

### 完整测试（需要 Dify API Key）
1. 编辑 `backend/.env`，填写 `ASSESSMENT_AGENT_KEY`
2. 重启后端
3. 运行 `python test_assessment_integration.py`

预期输出：
- ✓ 本地评估成功
- ✓ Dify 评估成功
- ✓ 性能良好（<10 秒）

### 前端测试
1. 前端访问 http://localhost:5173/assessment
2. 点击 "生成我的评估报告" 按钮
3. 应显示详细的评估报告

---

## 故障排除

### 问题 1: ASSESSMENT_AGENT_KEY 未定义
**错误信息**：
```
Agent未正确配置（API Key缺失），请联系管理员
```

**解决方案**：
1. 检查 `backend/.env` 中是否有 `ASSESSMENT_AGENT_KEY`
2. 在 Dify 平台获取正确的 API Key
3. 重启后端服务

### 问题 2: 返回格式不是 JSON
**错误信息**：
```
推荐助手返回非JSON格式
```

**解决方案**：
1. 在 Dify 中检查系统提示词
2. 确保提示词中的 JSON 示例清晰
3. 在 Dify 后台直接测试，查看实际返回
4. 调整提示词，增加 JSON 格式要求

### 问题 3: 响应超时
**错误信息**：
```
AI服务响应超时，请稍后重试
```

**解决方案**：
1. 检查网络连接
2. 减少 Dify 知识库检索范围
3. 简化系统提示词
4. 在后端添加 Redis 缓存

### 问题 4: SQLite 并发问题
**现象**：行为埋点数据丢失

**解决方案**（参考分析报告）：
- 改用异步队列处理埋点
- 升级到 PostgreSQL
- 添加连接池

---

## 下一步计划

### 立即实施（1-2 周）
1. ✅ Dify 平台创建 Assessment Agent
2. ✅ 后端 .env 配置
3. ✅ 运行测试脚本验证
4. 📝 前端替换 AssessmentView.vue（参考 AssessmentView.enhanced.vue）
5. 📊 进行 E2E 测试

### 短期优化（2-4 周）
1. 添加评估报告缓存（Redis）
2. 实现批量评估 API
3. 支持评估报告导出（PDF）
4. 添加定时自动评估

### 中期增强（1-2 月）
1. 完善 RAG 知识库（接入 14 个算法文档）
2. 实现评估数据可视化仪表板
3. 添加对比功能（自己 vs 同学）
4. 集成教师端评估查看

---

## 关键指标监控

| 指标 | 目标 | 检查方式 |
|-----|------|---------|
| 评估生成时间 | <10s | 运行测试脚本 |
| JSON 解析成功率 | >95% | 查看后端日志 |
| 前端显示正确率 | >99% | 浏览器测试 |
| 数据库埋点完整性 | >98% | 查询 behavior.db |
| Dify API 可用性 | >99% | 监控告警 |

---

## 支持与联系

- **Dify 官方文档**: https://docs.dify.ai
- **本项目后端 API 文档**: http://localhost:8000/docs
- **GitHub Issue 讨论**: [项目 repo]

---

## 完成标志 ✅

当满足以下条件时，说明搭建完成：

- [ ] Dify 平台成功创建 Assessment Agent 并发布
- [ ] 后端 `.env` 配置正确的 ASSESSMENT_AGENT_KEY
- [ ] 运行 `test_assessment_integration.py` 所有测试通过
- [ ] 前端 /assessment 页面能正常显示评估报告
- [ ] 评估报告包含五维度评分、知识点掌握情况、建议
- [ ] 用户数据能正确存储到 behavior.db

**预计总耗时**：45 分钟 - 1.5 小时

---

**最后更新**: 2024-06-28

