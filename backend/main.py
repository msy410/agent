from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import httpx
import uuid
import time
import traceback

from config import (
    DIFY_BASE_URL, PROFILE_AGENT_KEY, RESOURCE_AGENT_KEY, PLANNER_AGENT_KEY,
    RECOMMEND_AGENT_KEY, TUTOR_AGENT_KEY, ASSESSMENT_AGENT_KEY,
)
from logger import logger

app = FastAPI(title="算法学习多智能体系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ────────────────────────────────────────────
# 请求日志中间件：记录每个请求的方法/路径/状态码/耗时
# ────────────────────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    try:
        response = await call_next(request)
    except Exception:
        # 兜底：中间件层面捕获未处理异常，避免进程崩溃
        duration_ms = round((time.time() - start) * 1000, 1)
        logger.error(
            f"{request.method} {request.url.path} | 未捕获异常 | {duration_ms}ms\n{traceback.format_exc()}"
        )
        return JSONResponse(status_code=500, content={"detail": "服务器内部错误，请稍后重试"})

    duration_ms = round((time.time() - start) * 1000, 1)
    log_fn = logger.info if response.status_code < 400 else logger.warning
    log_fn(f"{request.method} {request.url.path} | {response.status_code} | {duration_ms}ms")
    return response


# ────────────────────────────────────────────
# 全局异常处理：HTTPException 记录日志，其余异常统一返回友好提示
# ────────────────────────────────────────────
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(f"{request.method} {request.url.path} | HTTPException {exc.status_code} | {exc.detail}")
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(f"{request.method} {request.url.path} | 未处理异常: {exc}\n{traceback.format_exc()}")
    return JSONResponse(status_code=500, content={"detail": "服务器内部错误，请稍后重试"})


# ────────────────────────────────────────────
# 通用：调用 Dify Chat API（阻塞模式）
# ────────────────────────────────────────────
async def call_dify(api_key: str, query: str, conversation_id: str = "", user: str = "student") -> dict:
    if not api_key:
        logger.error("call_dify 调用失败：API Key 为空，请检查 .env 配置")
        raise HTTPException(status_code=500, detail="Agent未正确配置（API Key缺失），请联系管理员")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "inputs": {},
        "query": query,
        "response_mode": "blocking",
        "conversation_id": conversation_id,
        "user": user,
    }
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(f"{DIFY_BASE_URL}/chat-messages", headers=headers, json=payload)
    except httpx.TimeoutException:
        logger.error(f"调用Dify超时: {DIFY_BASE_URL}")
        raise HTTPException(status_code=504, detail="AI服务响应超时，请稍后重试")
    except httpx.RequestError as e:
        logger.error(f"调用Dify网络异常: {e}")
        raise HTTPException(status_code=502, detail="无法连接AI服务，请检查网络后重试")

    if resp.status_code != 200:
        logger.error(f"Dify返回错误 {resp.status_code}: {resp.text}")
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    return resp.json()


# ────────────────────────────────────────────
# 1. 画像助手：多轮对话采集学习画像
# ────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    user_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    conversation_id: str

@app.post("/api/profile/chat", response_model=ChatResponse, summary="学习画像对话")
async def profile_chat(req: ChatRequest):
    user_id = req.user_id or str(uuid.uuid4())
    result = await call_dify(PROFILE_AGENT_KEY, req.message, req.conversation_id, user_id)
    return ChatResponse(
        answer=result["answer"],
        conversation_id=result.get("conversation_id", "")
    )


# ────────────────────────────────────────────
# 2. 资源生成助手：生成5种学习资源
# ────────────────────────────────────────────
class ResourceRequest(BaseModel):
    resource_type: str   # 讲解文档 | 思维导图 | 练习题 | 代码案例 | 可视化动画推荐
    topic: str           # 知识点，如 冒泡排序
    profile: dict        # 学习画像JSON
    user_id: Optional[str] = None

class ResourceResponse(BaseModel):
    content: str
    conversation_id: str

@app.post("/api/resource/generate", response_model=ResourceResponse, summary="生成学习资源")
async def generate_resource(req: ResourceRequest):
    import json
    query = f"资源类型：{req.resource_type}\n知识点：{req.topic}\n学习画像：{json.dumps(req.profile, ensure_ascii=False)}"
    user_id = req.user_id or str(uuid.uuid4())
    result = await call_dify(RESOURCE_AGENT_KEY, query, "", user_id)
    track_event(user_id, "resource_generate", req.topic, {"resource_type": req.resource_type})
    return ResourceResponse(
        content=result["answer"],
        conversation_id=result.get("conversation_id", "")
    )


# ────────────────────────────────────────────
# 3. 学习路径规划：根据画像生成学习计划
# ────────────────────────────────────────────
class PlanRequest(BaseModel):
    profile: dict        # 学习画像JSON
    user_id: Optional[str] = None

class PlanResponse(BaseModel):
    plan: str
    conversation_id: str

@app.post("/api/plan/generate", response_model=PlanResponse, summary="生成学习路径")
async def generate_plan(req: PlanRequest):
    import json
    query = json.dumps(req.profile, ensure_ascii=False)
    user_id = req.user_id or str(uuid.uuid4())
    result = await call_dify(PLANNER_AGENT_KEY, query, "", user_id)
    track_event(user_id, "plan_generate", "", {})
    return PlanResponse(
        plan=result["answer"],
        conversation_id=result.get("conversation_id", "")
    )


# ────────────────────────────────────────────
# 4. 推荐助手：根据画像推荐下一个知识点
# ────────────────────────────────────────────
class RecommendRequest(BaseModel):
    profile: dict                  # 学习画像JSON
    learned: Optional[list] = None # 已学知识点列表
    user_id: Optional[str] = None

class RecommendResponse(BaseModel):
    next_topic: str
    reason: str
    estimated_hours: float
    difficulty: str
    conversation_id: str

@app.post("/api/recommend/next", response_model=RecommendResponse, summary="推荐下一个知识点")
async def recommend_next(req: RecommendRequest):
    import json
    payload_profile = dict(req.profile)
    if req.learned is not None:
        payload_profile["learned"] = req.learned
    query = json.dumps(payload_profile, ensure_ascii=False)
    user_id = req.user_id or str(uuid.uuid4())
    result = await call_dify(RECOMMEND_AGENT_KEY, query, "", user_id)

    raw = result["answer"].strip()
    # 容错：去掉可能的 ```json 包裹
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        logger.error(f"推荐助手返回非JSON格式: {raw}")
        raise HTTPException(status_code=502, detail=f"推荐助手返回格式异常: {raw}")

    track_event(user_id, "recommend_accept", data.get("next_topic", ""), {})
    return RecommendResponse(
        next_topic=data.get("next_topic", ""),
        reason=data.get("reason", ""),
        estimated_hours=float(data.get("estimated_hours", 0)),
        difficulty=data.get("difficulty", ""),
        conversation_id=result.get("conversation_id", "")
    )


# ────────────────────────────────────────────
# 5. 答疑智能体：实时多轮问答（加分项·智能辅导答疑）
#    基于Dify知识库RAG回答，并附带可能相关的知识点关键词，
#    前端据此给出"查看可视化/生成讲解资源"等多模态快捷入口
# ────────────────────────────────────────────
class TutorRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    user_id: Optional[str] = None
    topic: Optional[str] = None  # 可选：当前关联知识点，帮助Agent聚焦回答

class TutorResponse(BaseModel):
    answer: str
    conversation_id: str

def local_tutor_answer(message: str, topic: Optional[str] = None) -> str:
    focus = (topic or "").strip() or "当前问题"
    text = f"{topic or ''} {message}".lower()
    if any(word in text for word in ["dp", "动态规划", "状态转移"]):
        return (
            f"当前聚焦：{focus}\n\n"
            "可以把动态规划理解成“把大问题拆成会重复出现的小问题，并把小问题答案存下来”。\n\n"
            "建议按 4 步分析：\n"
            "1. 定义状态：dp[i] 或 dp[i][j] 表示什么。\n"
            "2. 找转移：当前状态可以由哪些更小状态推出。\n"
            "3. 定边界：最小规模时答案是什么。\n"
            "4. 定顺序：保证计算当前状态前，依赖的状态已经算过。\n\n"
            "如果你把具体题目贴出来，我可以按这个框架帮你拆状态和转移。"
        )
    if any(word in text for word in ["栈", "stack", "队列", "queue"]):
        return (
            f"当前聚焦：{focus}\n\n"
            "栈和队列的区别主要看出入顺序：\n"
            "- 栈：后进先出，适合括号匹配、递归模拟、单调栈。\n"
            "- 队列：先进先出，适合 BFS、任务调度、滑动窗口。\n\n"
            "判断题目用哪个结构，可以问自己：新来的元素是不是要优先处理？如果是，常偏向栈；"
            "是不是按到达顺序一层层处理？如果是，常偏向队列。"
        )
    if any(word in text for word in ["排序", "sort", "快排", "归并"]):
        return (
            f"当前聚焦：{focus}\n\n"
            "排序算法建议重点比较 3 个维度：时间复杂度、空间复杂度、稳定性。\n"
            "- 快速排序：平均 O(n log n)，原地，通常不稳定。\n"
            "- 归并排序：稳定，O(n log n)，需要额外空间。\n"
            "- 堆排序：O(n log n)，原地，不稳定。\n\n"
            "学习时可以先掌握冒泡/选择/插入，再过渡到快排、归并和堆排序。"
        )
    return (
        f"当前聚焦：{focus}\n\n"
        "我现在处于本地答疑模式，因为后端没有配置 TUTOR_AGENT_KEY，暂时没有连接 Dify 答疑智能体。\n\n"
        "你可以继续提问，我会先用内置规则给出基础解释。若要启用完整 AI 答疑，请在 backend/.env 中填写 "
        "TUTOR_AGENT_KEY 后重启后端服务。"
    )

@app.post("/api/tutor/ask", response_model=TutorResponse, summary="智能辅导答疑")
async def tutor_ask(req: TutorRequest):
    user_id = req.user_id or str(uuid.uuid4())
    query = req.message
    if req.topic:
        query = f"[当前知识点：{req.topic}]\n{req.message}"
    if not TUTOR_AGENT_KEY:
        track_event(user_id, "tutor_ask", req.topic or "", {"question": req.message[:200], "mode": "local"})
        return TutorResponse(
            answer=local_tutor_answer(req.message, req.topic),
            conversation_id=req.conversation_id or "",
        )
    result = await call_dify(TUTOR_AGENT_KEY, query, req.conversation_id or "", user_id)
    answer = result["answer"]
    track_event(user_id, "tutor_ask", req.topic or "", {"question": req.message[:200]})
    return TutorResponse(
        answer=answer,
        conversation_id=result.get("conversation_id", "")
    )


# ────────────────────────────────────────────
# 6. 学习效果评估：行为埋点 + 多维度评估报告（加分项·学习效果评估）
#    用sqlite轻量记录学生行为（资源生成/做题/代码执行/采纳推荐/答疑提问），
#    聚合统计后调用评估智能体，结合学习画像生成掌握度评估与调整建议
# ────────────────────────────────────────────
import sqlite3
import json as _json
from pathlib import Path

DB_PATH = Path(__file__).parent / "behavior.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            topic TEXT,
            extra TEXT,
            created_at REAL NOT NULL
        )
    """)
    return conn

def track_event(user_id: str, event_type: str, topic: str = "", extra: Optional[dict] = None):
    try:
        conn = get_db()
        conn.execute(
            "INSERT INTO events (user_id, event_type, topic, extra, created_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, event_type, topic, _json.dumps(extra or {}, ensure_ascii=False), time.time())
        )
        conn.commit()
        conn.close()
    except Exception:
        logger.error(f"行为埋点写入失败: {traceback.format_exc()}")

class TrackEventRequest(BaseModel):
    user_id: str
    event_type: str   # resource_generate | quiz_submit | code_execute | recommend_accept | tutor_ask | plan_generate
    topic: Optional[str] = ""
    extra: Optional[dict] = None

@app.post("/api/track/event", summary="记录学习行为事件")
async def track_event_api(req: TrackEventRequest):
    track_event(req.user_id, req.event_type, req.topic or "", req.extra)
    return {"ok": True}

class AssessmentResponse(BaseModel):
    summary: str
    stats: dict
    conversation_id: str

def local_assessment_summary(stats: dict, profile: dict) -> str:
    total = stats.get("total_events", 0)
    topics = stats.get("topics_touched", [])
    local_stats = profile.get("local_learning_stats", {}) if isinstance(profile, dict) else {}
    quiz_summary = local_stats.get("quiz_summary", {}) if isinstance(local_stats, dict) else {}
    task_completion = local_stats.get("task_completion", {}) if isinstance(local_stats, dict) else {}

    lines = [
        "当前为本地评估模式：后端未配置 ASSESSMENT_AGENT_KEY，因此先基于行为数据生成简要报告。",
        "",
        f"累计学习行为：{total} 次。",
        f"资源生成：{stats.get('resource_generate', 0)} 次；代码运行：{stats.get('code_execute', 0)} 次；答疑提问：{stats.get('tutor_ask', 0)} 次。",
        f"已涉及知识点：{('、'.join(topics) if topics else '暂无明确知识点记录')}。",
    ]
    if quiz_summary:
        lines.append(f"本地测评：共提交 {quiz_summary.get('total', 0)} 题，正确率 {quiz_summary.get('accuracy', 0)}%。")
    if task_completion:
        lines.append(f"今日任务：完成 {task_completion.get('done', 0)}/{task_completion.get('total', 0)}，完成率 {task_completion.get('rate', 0)}%。")

    lines.extend([
        "",
        "建议：",
        "1. 先在“学习总览”里把薄弱知识点标出来。",
        "2. 到“能力测评”完成一轮小测，形成错题记录。",
        "3. 对错题对应知识点生成讲解资源，再运行一个代码案例。",
        "4. 如果需要 AI 风格的完整报告，请填写 ASSESSMENT_AGENT_KEY 后重启后端。",
    ])
    return "\n".join(lines)

@app.get("/api/assessment/report", response_model=AssessmentResponse, summary="生成学习效果评估报告")
async def assessment_report(user_id: str, profile: Optional[str] = None):
    conn = get_db()
    cur = conn.execute(
        "SELECT event_type, topic, extra, created_at FROM events WHERE user_id = ? ORDER BY created_at",
        (user_id,)
    )
    rows = cur.fetchall()
    conn.close()

    stats = {
        "resource_generate": 0, "quiz_submit": 0, "code_execute": 0,
        "recommend_accept": 0, "tutor_ask": 0, "plan_generate": 0,
        "topics_touched": [], "total_events": len(rows),
    }
    topics_seen = set()
    for event_type, topic, extra, _ in rows:
        if event_type in stats:
            stats[event_type] += 1
        if topic:
            topics_seen.add(topic)
    stats["topics_touched"] = sorted(topics_seen)

    if stats["total_events"] == 0:
        return AssessmentResponse(
            summary="暂无学习行为记录，请先去生成资源、做题或执行代码，积累数据后再生成评估报告。",
            stats=stats,
            conversation_id="",
        )

    profile_dict = {}
    if profile:
        try:
            profile_dict = _json.loads(profile)
        except _json.JSONDecodeError:
            profile_dict = {}

    query = _json.dumps({"profile": profile_dict, "behavior_stats": stats}, ensure_ascii=False)
    if not ASSESSMENT_AGENT_KEY:
        return AssessmentResponse(
            summary=local_assessment_summary(stats, profile_dict),
            stats=stats,
            conversation_id="",
        )
    result = await call_dify(ASSESSMENT_AGENT_KEY, query, "", user_id)
    return AssessmentResponse(
        summary=result["answer"],
        stats=stats,
        conversation_id=result.get("conversation_id", "")
    )


# ────────────────────────────────────────────
# 7. 在线代码执行：调用 Paiza.io 公共API运行代码
#    （Piston/Glot.io公共接口均已改为需授权token，改用免授权的Paiza.io，api_key=guest）
# ────────────────────────────────────────────
import asyncio

PAIZA_CREATE_URL = "https://api.paiza.io/runners/create"
PAIZA_DETAILS_URL = "https://api.paiza.io/runners/get_details"

# 支持的语言 -> Paiza.io语言名
LANGUAGE_MAP = {
    "python": "python3",
    "c": "c",
    "cpp": "cpp",
    "c++": "cpp",
    "java": "java",
    "javascript": "javascript",
    "js": "javascript",
}

class CodeExecuteRequest(BaseModel):
    language: str          # python | c | cpp | java | javascript
    code: str
    stdin: Optional[str] = ""
    user_id: Optional[str] = None

class CodeExecuteResponse(BaseModel):
    stdout: str
    stderr: str
    exit_code: int
    success: bool

@app.post("/api/code/execute", response_model=CodeExecuteResponse, summary="在线运行代码")
async def execute_code(req: CodeExecuteRequest):
    lang_key = req.language.strip().lower()
    paiza_lang = LANGUAGE_MAP.get(lang_key)
    if paiza_lang is None:
        raise HTTPException(status_code=400, detail=f"不支持的语言：{req.language}，目前支持：{list(LANGUAGE_MAP.keys())}")

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # 1. 提交代码，创建运行任务
            create_resp = await client.post(PAIZA_CREATE_URL, params={
                "source_code": req.code,
                "language": paiza_lang,
                "api_key": "guest",
                "input": req.stdin or "",
            })
            if create_resp.status_code != 200:
                logger.error(f"Paiza创建任务失败 {create_resp.status_code}: {create_resp.text}")
                raise HTTPException(status_code=create_resp.status_code, detail=create_resp.text)
            create_data = create_resp.json()
            run_id = create_data.get("id")
            if not run_id:
                logger.error(f"Paiza返回异常（无run_id）: {create_data}")
                raise HTTPException(status_code=502, detail=f"代码执行服务返回异常: {create_data}")

            # 2. 轮询运行状态，最多等待约15秒
            details = {}
            for _ in range(15):
                await asyncio.sleep(1)
                detail_resp = await client.get(PAIZA_DETAILS_URL, params={"id": run_id, "api_key": "guest"})
                details = detail_resp.json()
                if details.get("status") == "completed":
                    break
            else:
                logger.warning(f"Paiza代码执行超时 run_id={run_id}")
                raise HTTPException(status_code=504, detail="代码执行超时，请简化代码后重试")
    except httpx.TimeoutException:
        logger.error("调用Paiza.io超时")
        raise HTTPException(status_code=504, detail="代码执行服务响应超时，请稍后重试")
    except httpx.RequestError as e:
        logger.error(f"调用Paiza.io网络异常: {e}")
        raise HTTPException(status_code=502, detail="无法连接代码执行服务，请检查网络后重试")

    # 编译错误优先返回
    if details.get("build_result") == "failure":
        return CodeExecuteResponse(
            stdout="",
            stderr=details.get("build_stderr", "") or "编译失败",
            exit_code=-1,
            success=False,
        )

    exit_code = int(details.get("exit_code") or 0)
    if req.user_id:
        track_event(req.user_id, "code_execute", req.language, {"success": exit_code == 0})
    return CodeExecuteResponse(
        stdout=details.get("stdout", "") or "",
        stderr=details.get("stderr", "") or "",
        exit_code=exit_code,
        success=(exit_code == 0),
    )


# ────────────────────────────────────────────
# 8. 算法可视化：根据知识点匹配 VisuAlgo 可视化链接
#    前端只需拿到url，用iframe嵌入即可，不需要自己维护映射表
# ────────────────────────────────────────────
# (关键词列表, VisuAlgo链接, 中文名称) —— 越靠前越优先匹配
VISUALGO_MAP = [
    (["dfs", "bfs", "图遍历", "图的遍历"], "https://visualgo.net/en/dfsbfs", "图遍历(DFS/BFS)可视化"),
    (["最短路径", "dijkstra", "floyd", "sssp", "bellman"], "https://visualgo.net/en/sssp", "最短路径算法可视化"),
    (["最小生成树", "生成树", "prim", "kruskal", "mst"], "https://visualgo.net/en/mst", "最小生成树可视化"),
    (["并查集", "union", "unionfind"], "https://visualgo.net/en/ufds", "并查集可视化"),
    (["图", "graph"], "https://visualgo.net/en/graphds", "图结构可视化"),
    (["排序", "冒泡", "插入排序", "选择排序", "快速排序", "归并", "堆排序", "sort"], "https://visualgo.net/en/sorting", "排序算法可视化"),
    (["avl", "红黑树", "二叉搜索树", "二叉树", "bst", "树"], "https://visualgo.net/en/bst", "二叉树/BST/AVL树可视化"),
    (["堆", "优先队列", "heap"], "https://visualgo.net/en/heap", "堆/优先队列可视化"),
    (["哈希", "hash"], "https://visualgo.net/en/hashtable", "哈希表可视化"),
    (["链表", "栈", "队列", "stack", "queue"], "https://visualgo.net/en/list", "链表/栈/队列可视化"),
    (["数组", "array"], "https://visualgo.net/en/array", "数组可视化"),
    (["字符串匹配", "kmp", "字符串"], "https://visualgo.net/en/suffixtree", "字符串匹配可视化"),
    (["动态规划", "dp", "回溯", "递归"], "https://visualgo.net/en/recursion", "递归/动态规划/回溯树可视化"),
]

class VisualizeResponse(BaseModel):
    topic: str
    available: bool
    url: Optional[str] = None
    name: Optional[str] = None

@app.get("/api/visualize/url", response_model=VisualizeResponse, summary="获取知识点对应的VisuAlgo可视化链接")
async def visualize_url(topic: str):
    topic_lower = topic.lower()
    for keywords, url, name in VISUALGO_MAP:
        if any(kw in topic_lower for kw in keywords):
            return VisualizeResponse(topic=topic, available=True, url=url, name=name)
    return VisualizeResponse(topic=topic, available=False)


# ────────────────────────────────────────────
# 健康检查
# ────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
