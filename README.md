# InterviewBot · 模拟面试 Agent（后端）

> 学生视角简历项目：上传简历 + 目标岗位 → 多轮流式面试 → 实时评分 → 评估报告。
> 贴合「备战实习」的真实场景，技术栈以**后端**为主。

## 功能
- 简历解析：PDF / 文本 → 结构化技能、项目、经历（`skills/resume_parser`）
- 多 Agent 编排：出题 Agent、评分 Agent、报告生成 Agent
- **Agent + 状态机混合调度**：LLM 决策出什么题 / 如何评分，状态机负责合法流转兜底
- **RAG 出题**：按岗位 + 考察方向从题库（ChromaDB，不可用时内存回退）召回上下文
- **流式输出**：SSE 逐字出题（`sse-starlette`）
- **安全护栏**：输入长度 / 提示注入防御 + 流式输出 PII 脱敏
- **可观测**：按会话记录出题 / 评分事件，可接 LangFuse

## 技术栈
FastAPI · Pydantic · sse-starlette · ChromaDB（RAG，可选）· pdfplumber（简历解析）· LangChain/OpenAI 兼容 LLM（可选）

## 快速开始（零配置，mock 模式，无需 API key）
```bash
cd interviewbot
python -m venv .venv && source .venv/bin/activate   # 可选
pip install -r requirements.txt
cp .env.example .env        # 默认 LLM_MODE=mock
uvicorn app.main:app --reload --port 8000
```
浏览器打开 http://localhost:8000/ui 即可体验面试对话。

## 接入真实大模型
编辑 `.env`：
```
LLM_MODE=api
LLM_BASE_URL=https://api.openai.com/v1   # 或 deepseek / 硅基流动 / 本地 vllm
LLM_API_KEY=sk-xxxx
LLM_MODEL=gpt-3.5-turbo
```
（真实模式下出题/评分/报告由 LLM 生成；流式改为逐 token 输出。）

## API
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/healthz` | 健康检查 |
| POST | `/api/interview/start` | 创建会话 `{role, resume_text}` → `{session_id}` |
| POST | `/api/interview/answer` | 提交本轮回答 `{session_id, answer}` |
| GET | `/api/interview/stream?session_id=` | SSE 流式：出题/评分/报告事件 |
| GET | `/api/interview/trace?session_id=` | 查询该会话的可观测追踪 |

### SSE 事件类型
- `question_delta`：`{"delta": "..."}` 逐字片段
- `question_done`：`{"content": "完整题目"}`
- `score`：`{"score": 7.0, "reason": "...", "missing": [...]}`
- `report`：`{"average_score": 7.0, "rounds": 2, "scores": [...], "report": "..."}`
- `hint`：`{"message": "..."}` 护栏拦截提示

## 目录结构
```
interviewbot/
├── app/
│   ├── main.py            # FastAPI 入口 + /ui 演示页
│   ├── config.py          # 环境变量
│   ├── api/               # health / interview 路由
│   ├── core/              # models / llm / state(状态机) / orchestrator(编排器) / store
│   ├── agents/            # questioner / scorer / summarizer
│   ├── skills/            # resume_parser（简历解析）
│   ├── rag/               # question_bank / retriever（RAG 出题）
│   ├── guardrails/        # input_guard / pii
│   ├── observability/     # tracer
│   └── static/index.html  # 演示前端
├── requirements.txt
└── .env.example
```

## 面试可讲亮点（写进简历）
1. **Agent + 状态机混合编排**：LLM 自主决策出题/评分，状态机约束合法流转，避免失控。
2. **RAG 支撑出题**：题库向量检索，题目贴合岗位与候选人简历。
3. **流式 + 实时评分**：SSE 逐字出题，逐轮打分并累积。
4. **安全护栏**：输入层提示注入防御 + 输出 PII 脱敏。
5. **可观测**：token/延迟/评分事件全链路追踪，可接 LangFuse。

## 后续可扩展
- 多模态：代码题接入 Docker MCP 沙箱执行判分
- 简历 PDF 解析接入真实文件上传
- 报告导出 Markdown / PDF
