# 资源手册（导航汇总）

> 原则：**国内可稳定访问优先**；官方文档 > 体系化开源教程 > 视频。
> 视频以 B 站搜索入口为主（避免编造/失效的具体链接），教练在 `/week` 生成周计划时补充当周验证过的具体视频。
> 本手册是稳定导航，每周计划只引用这里的条目；发现好资源随时让教练补录。

## 1. LLM 基础与 API

| 资源 | 类型 | 说明 |
|---|---|---|
| [DeepSeek API 文档](https://api-docs.deepseek.com/zh-cn/) | 文字·中文 | 国内可直连，OpenAI 兼容接口，适合入门首选之一 |
| [阿里云百炼（通义）文档](https://help.aliyun.com/zh/model-studio/) | 文字·中文 | 国内稳定，模型全，有免费额度 |
| [Anthropic Claude 文档](https://platform.claude.com/docs) | 文字·英文 | Claude API 官方，Agent/tool use 讲解质量高 |
| [Datawhale self-llm](https://github.com/datawhalechina/self-llm) | 开源教程·中文 | 开源大模型食用指南，国内环境友好 |
| [Datawhale llm-cookbook](https://github.com/datawhalechina/llm-cookbook) | 开源教程·中文 | 吴恩达系列课程中文版，Prompt/应用开发入门 |
| [Datawhale tiny-universe](https://github.com/datawhalechina/tiny-universe) | 开源教程·中文 | 含 TinyRAG / TinyAgent 手写实现，与本计划"先手写后框架"完全对口 |

## 2. Prompt 工程

| 资源 | 类型 | 说明 |
|---|---|---|
| [Prompt Engineering Guide 中文版](https://www.promptingguide.ai/zh) | 文字·中文 | 体系化，few-shot / CoT / ReAct 都有 |
| [Anthropic Prompt 工程文档](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview) | 文字·英文 | 官方最佳实践 |
| [B站搜索：Prompt 工程 实战](https://search.bilibili.com/all?keyword=Prompt%E5%B7%A5%E7%A8%8B%20%E5%AE%9E%E6%88%98) | 视频入口 | 按需挑选播放量高、近一年的 |

## 3. Python 与后端工程

| 资源 | 类型 | 说明 |
|---|---|---|
| [廖雪峰 Python 教程](https://liaoxuefeng.com/books/python/introduction/index.html) | 文字·中文 | 有 Java 基础者快速过语法即可 |
| [Python 官方中文文档](https://docs.python.org/zh-cn/3/) | 文字·中文 | 权威参考 |
| [FastAPI 官方中文文档](https://fastapi.tiangolo.com/zh/) | 文字·中文 | 主线 Web 框架，教程质量极高 |
| [uv（Python 包管理）](https://docs.astral.sh/uv/) | 文字·英文 | 替代 pip/venv 的现代工具，快 |
| [B站搜索：FastAPI 入门](https://search.bilibili.com/all?keyword=FastAPI%20%E5%85%A5%E9%97%A8) | 视频入口 | 配合官方文档看 |

## 4. Vue 前端

| 资源 | 类型 | 说明 |
|---|---|---|
| [Vue 3 官方中文文档](https://cn.vuejs.org/guide/introduction.html) | 文字·中文 | 主线教材，互动教程 quality 高 |
| [Vite 中文文档](https://cn.vite.dev/) | 文字·中文 | 构建工具 |
| [Element Plus 中文文档](https://element-plus.org/zh-CN/) | 文字·中文 | 组件库，管理界面用 |
| [B站搜索：Vue3 入门 2024](https://search.bilibili.com/all?keyword=Vue3%20%E5%85%A5%E9%97%A8) | 视频入口 | 选近一年、完整项目向的 |

## 5. RAG（1 月主战场）

| 资源 | 类型 | 说明 |
|---|---|---|
| [pgvector](https://github.com/pgvector/pgvector) | 文字·英文 | 向量库首选，README 即教程 |
| [LangChain Python 文档](https://python.langchain.com/) | 文字·英文 | 生态最全，对照手写实现用 |
| [LlamaIndex 文档](https://docs.llamaindex.ai/) | 文字·英文 | RAG 专项框架 |
| [Milvus 中文文档](https://milvus.io/docs/zh) | 文字·中文 | 了解生产级向量库 |
| [Datawhale TinyRAG](https://github.com/datawhalechina/tiny-universe/tree/main/content/TinyRAG) | 开源教程·中文 | 手写 RAG 全流程，强烈对口 |
| [B站搜索：RAG 实战 检索增强](https://search.bilibili.com/all?keyword=RAG%20%E5%AE%9E%E6%88%98) | 视频入口 | |

## 6. Agent（2 月主战场）

| 资源 | 类型 | 说明 |
|---|---|---|
| [Anthropic：Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) | 文字·英文 | Agent 设计模式必读经典 |
| [MCP 官方文档](https://modelcontextprotocol.io/) | 文字·英文 | 工具接入协议 |
| [LangGraph 文档](https://langchain-ai.github.io/langgraph/) | 文字·英文 | 状态机式 Agent 编排 |
| [Datawhale handy-multi-agent](https://github.com/datawhalechina/handy-multi-agent) | 开源教程·中文 | 多 Agent 实战 |
| [B站搜索：李宏毅 生成式AI](https://search.bilibili.com/all?keyword=%E6%9D%8E%E5%AE%8F%E6%AF%85%20%E7%94%9F%E6%88%90%E5%BC%8FAI) | 视频入口 | 原理课首选，台大公开课中文 |
| [B站搜索：AI Agent 开发 实战](https://search.bilibili.com/all?keyword=AI%20Agent%20%E5%BC%80%E5%8F%91%20%E5%AE%9E%E6%88%98) | 视频入口 | |

## 7. 面试（4–5 月）

| 资源 | 类型 | 说明 |
|---|---|---|
| [JavaGuide](https://javaguide.cn/) | 文字·中文 | Java 基础复盘主线 |
| [小林 coding](https://xiaolincoding.com/) | 文字·中文 | 图解 MySQL / Redis / 网络 |
| [B站搜索：AI 应用 面试题 RAG](https://search.bilibili.com/all?keyword=AI%20%E5%BA%94%E7%94%A8%20%E9%9D%A2%E8%AF%95%20RAG) | 视频入口 | |

## 使用建议

- **每个阶段只精读 1–2 个主线资源**，其余当字典查，不囤积
- 视频用于建立直觉（原理课、项目串讲），动手细节以官方文档为准
- 让教练把当周用到的具体章节/视频链接写进周页「资源包」，手册保持干净
