# 学习进度日志

> 每天学完花 10 分钟记录：学了什么 / 卡在哪 / 明天补什么。
> 教练每周日基于此日志做周复盘与计划调整。

**学习系统**：`npm run dev` 打开 VitePress 站点（首页打卡 + 热力图 / 路线图 / 周计划 / 每日卡 / 资源手册）。
命令：`/today` 领今日卡 · `/week` 生成周包 · `/done` 每日收尾+提交 · `/review` 周日复盘。
打卡数据：`docs/public/data/checkin.json`（本地文件）；代码产物：`code/dayNN/`。

## 里程碑追踪

- [ ] M1（12月底）：流式聊天应用 v1（Python FastAPI + Vue）
- [ ] M2（1月底）：知识库问答系统（RAG）
- [ ] M3（2月底）：任务执行 Agent
- [ ] M4（3月中）：整合产品部署上线 + 简历初稿
- [ ] M5（4–5月）：面试冲刺 → 上岸

---

## 2026-12-01（Day 1）

**今日任务卡**
- 目标：确定模型 API 供应商；搭好双栈环境；Python 完成首次 LLM API 调用
- 概念（30min）：Messages API 请求结构（model / messages / system / max_tokens）、token 与 usage、为什么需要流式
- 动手（90min）：
  1. 选一家能稳定访问的模型 API 并拿到 key（Anthropic / DeepSeek / 通义等）
  2. Python 3.11+ 环境（venv 或 uv），安装对应 SDK
  3. 写 `day01/hello_llm.py`：发一条消息，打印回答 + usage（输入/输出 token 数）
  4. 改造：加 system prompt，观察行为变化；把同一问题问两遍，对比 usage
- 验收：能跑通调用；能口头解释 messages 数组各 role 的作用、usage 里每个字段含义
- 明日预告（Day 2）：Python 流式输出（stream）逐块打印 + 多轮对话 messages 管理（修订：Java 暂不接触，全程 Python 主线）

**进展记录**：
- 供应商确定：通义 MaaS token-plan，OpenAI 兼容端点（/compatible-mode/v1），SDK=openai，实验模型 qwen3.8-flash
- uv 项目已建于 code/day01/（包结构，实验脚本放根目录用 uv run 跑）；openai+anthropic SDK 已装
- 教练已用 curl 验证端点连通、key 有效、模型列表与最小调用成功

**完成情况**：✅ 打卡 120min。hello.py 跑通（qwen3.8-flash + system prompt），key 走环境变量；观察到"无状态，输入影响输出"。
**卡点**：无明显卡点；system message 位置需调整到 messages 数组首位。
**明日补**：① 同一问题问两遍对比 usage（2min）；② Day 2 流式输出 + 多轮对话管理。
