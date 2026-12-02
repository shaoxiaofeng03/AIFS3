# 第 1 周（2026.12.01 – 12.07）：首次调用 → 流式输出

> 12 月目标：LLM 应用基础，月底交付「流式聊天应用 v1」（FastAPI + Vue）。
> 本周是起步周（12/1 为周二），目标：**双环境跑通、首次调用、流式输出、Vue 起步**。

<WeekDays start="2026-12-01" />

> 本周速记（知识点 + 代码 demo + 易错点自动汇总）：[打开速记 →](/cheatsheet)

## 本周目标与验收

- [ ] 确定模型 API 供应商，拿到 key，Python 环境就绪
- [ ] 能跑通普通调用 + 流式调用，能讲清 Messages 结构 / token / usage
- [ ] 完成 system prompt 对比实验，理解多轮对话的 messages 管理
- [ ] Vue 3 项目创建，做出静态聊天界面（假数据）
- [ ] 每天打卡 + `/done` 提交，周日 `/review`

## 每日拆解

### 12/01 周二 · Day 1：首次 API 调用
- **概念（30min）**：Messages 请求结构（model / messages / system / max_tokens）、token 与 usage、为什么需要流式
- **动手（90min）**：选供应商拿 key → Python 环境（uv/venv）→ `code/day01/hello_llm.py` 发一条消息打印回答 + usage → 加 system prompt 观察变化 → 同一问题问两遍对比 usage
- **验收**：代码能跑；能讲清 messages 各 role 作用、usage 各字段含义
- 详细卡：[2026-12-01](/days/2026-12-01)

### 12/02 周三 · Day 2：流式输出 + 多轮对话
- **概念（30min）**：流式传输原理（SSE / chunk）、为什么流式能降低首字延迟；多轮对话 = 把历史 messages 全部重发
- **动手（90min）**：`code/day02/stream_chat.py` 流式逐块打印；实现命令行多轮对话（维护 messages 列表，观察 token 随轮数增长）
- **验收**：流式输出可见逐字效果；能解释"为什么每轮都要重发历史"

### 12/03 周四 · Day 3：Prompt 实验 + 错误处理
- **概念（30min）**：system prompt 设计、few-shot、温度参数的作用；API 错误类型（限流 / 超时 / 无效请求）
- **动手（90min）**：`code/day03/prompt_lab.py` 同一任务对比 3 种 prompt 写法；给调用加超时与重试（指数退避）
- **验收**：能说出 3 条 prompt 改进技巧；重试逻辑能模拟限流场景

### 12/04 周五 · 代码整理日
- **动手（120min）**：把前三天代码重构为 `code/llm_client.py` 统一封装（普通 / 流式 / 重试）；读所用 SDK 的源码片段，看它如何发 HTTP 请求；补 PROGRESS 欠账
- **验收**：一个模块三种调用方式，后续项目直接复用

### 12/05 周六 · Vue 起步日
- **概念（45min）**：Vue 3 组合式 API 心智模型（ref / 模板 / 组件），对照你熟悉的后端 MVC 理解
- **动手（120min）**：`npm create vite@latest` 建 Vue 项目（放 `code/chat-ui/`）；跟官方中文教程做互动练习；写静态聊天界面（消息列表 + 输入框，假数据）
- **验收**：页面能跑，消息列表用 v-for 渲染，输入框用 v-model 绑定
- 资源：[Vue 官方中文教程](https://cn.vuejs.org/tutorial/)

### 12/06 周日 · 周复盘日
- `/review`：向教练复述本周概念 → 10 题周测 → 盲区分析 → 调整下周计划
- 整理笔记，确认本周 commit 完整

### 12/07 周一 · 缓冲 + FastAPI 初体验
- **动手（120min）**：补本周欠账；FastAPI 官方教程前几节，写一个 `/hello` 接口跑起来（为 W2 服务化铺垫）
- 资源：[FastAPI 中文教程](https://fastapi.tiangolo.com/zh/tutorial/)

## 本周资源包

**文字（精读）**
- 所选供应商 API 文档的「快速开始 / 流式输出」章节（Day 1 确定后由教练补具体链接）
- [Vue 3 官方中文教程](https://cn.vuejs.org/tutorial/)（周六）
- [FastAPI 中文教程](https://fastapi.tiangolo.com/zh/tutorial/)（周一）

**文字（查阅）**
- [Prompt Engineering Guide 中文版](https://www.promptingguide.ai/zh)
- [廖雪峰 Python](https://liaoxuefeng.com/books/python/introduction/index.html)（语法卡壳时查）

**视频（建立直觉，选看）**
- [B站：李宏毅 生成式AI 课程](https://search.bilibili.com/all?keyword=%E6%9D%8E%E5%AE%8F%E6%AF%85%20%E7%94%9F%E6%88%90%E5%BC%8FAI)（挑「大模型原理」相关 1–2 集）
- [B站：Vue3 入门](https://search.bilibili.com/all?keyword=Vue3%20%E5%85%A5%E9%97%A8)（周六前挑一个近一年的系列，只看前几集）

## 本周交付物

1. `code/day01–day03/` 实验脚本 + `code/llm_client.py` 封装
2. `code/chat-ui/` Vue 静态聊天界面
3. 每日笔记（各日页笔记区）+ 完整打卡记录 + git 提交历史

## 周测范围（周日 /review 用）

Messages 结构与各 role / token 与 usage 计费 / 流式原理与 SSE / 多轮对话历史管理 / system prompt 技巧 / 超时重试策略 / Vue ref 与 v-model / FastAPI 基本路由
