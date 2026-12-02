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

---

## 2026-12-02（Day 2）

**今日任务卡**
- 目标：看懂流式为什么快；亲手实现多轮对话；观察 token 随轮数增长
- 概念（30min）：流式传输与首字延迟；多轮对话=重发全部历史（无状态的推论）；成本随轮数增长
- 动手（90min）：
  1. 新建 `code/day02`（uv init + uv add openai + 独立 .vscode/settings.json）
  2. `stream_chat.py`：stream=True 逐块打印，记录首字时间，与非流式对比
  3. `chat_cli.py`：维护 messages 列表的 CLI 多轮对话，每轮打印 prompt_tokens
  4. 对照实验：流式 vs 非流式的时间数据填入笔记区
- 验收：流式逐块可见；连续聊 3 轮；能讲清为什么重发历史、assistant 消息从哪来
- 详细卡：`docs/days/2026-12-02.md`

**完成情况**：✅ 打卡 120min。stream_chat.py + chat_cli.py 均完成并提交；随手记 2 知识点 + 2 疑问（usage 解读、历史消息拼接）已解答并写入笔记区。
**卡点**：对照实验的时间数据未记录（首字/总耗时）。
**明日补**：① 补对照实验数据（5min，若未做）；② Day 3：Prompt 实验 + 错误处理。

---

## 2026-12-03（Day 3）

**今日任务卡**
- 目标：用实验验证 prompt 怎么写对；把调用包成有超时、会指数退避重试的健壮模块
- 概念（30min）：system / few-shot / temperature 三个抓手；429/400/5xx/超时的处理差异
- 动手（90min）：
  1. 新建 `code/day03`（uv init + uv add openai + settings.json）
  2. `prompt_lab.py`：同一任务三种写法（零样本/角色设定/few-shot）对比输出
  3. 温度实验：0 / 0.7 / 1.2 各跑两次（参数不支持则记录并跳过）
  4. `error_lab.py`：`safe_call()` 超时+指数退避；模拟 timeout 与错误 model 验证
- 验收：3 条 prompt 技巧有实验证据；safe_call 区分可重试/不可重试；讲清各错误处理方式
- 补欠账：Day2 对照实验时间数据；Day1 错题 q6/q7 重做（可选）
- 详细卡：`docs/days/2026-12-03.md`

**完成情况**：✅ 打卡 120min（12-02 晚提前完成 12-03 的活）。prompt_lab.py（零样本/角色/few-shot + 温度扫描）与 error_lab.py（safe_call：超时+退避+错误分类+mock 429）均完成并实测；发现错误 model 实际返回 404、SDK 依赖 httpx2 两个真实细节。
**卡点**：练习 q7（RateLimitError）空着、q8（few-shot 示例 role）答错，已列为复习点。
**明日补**：Day2 对照实验时间数据；Day1 q6/q7 重做；Day 4 代码整理日（收拢 llm_client）。

---

## 2026-12-04（Day 4，周五）代码整理日

**今日任务卡**
- 目标：把前三天的脚本收拢成 llm_client 模块（chat / stream_chat / safe_call / ChatSession），读 SDK 请求链路
- 动手：建 code/day04 → llm_client.py（四种能力）→ demo.py 验证 → 读 .venv 里 openai 源码 → 补欠账
- 验收：四种能力可用；讲清 `__init__.py` 与 `__main__`；指出 SDK 发起 HTTP 的位置

**完成情况**：（待填写）
**卡点**：（待填写）
**明日补**：（待填写）

---

## 2026-12-05（Day 5，周六）Vue 起步——聊天界面

**今日任务卡**
- 目标：Vue 3 项目跑起来，做静态聊天界面（消息列表 + 输入框 + 发送）
- 动手：`npm create vite@latest chat-ui -- --template vue` → 清空模板 → App.vue（ref/v-for/v-model/@click）→ 拆分 MessageList → 样式
- 验收：发送后消息追加；讲清 ref、v-model 本质、v-for 的 key

**完成情况**：（待填写）
**卡点**：（待填写）
**明日补**：（待填写）

---

## 2026-12-06（Day 6，周日）周复盘与调整

**今日任务卡**
- 目标：数据复盘第 1 周，找薄弱点，生成第 2 周计划
- 动手：/review 10 题周测 → 数据盘点（打卡/正确率/掌握率/错题）→ 补欠账 → /week 生成第 2 周
- 验收：周测得分记录；2–3 条具体薄弱点；第 2 周计划已生成并包含调整

**完成情况**：（待填写）
**卡点**：（待填写）
**明日补**：（待填写）
