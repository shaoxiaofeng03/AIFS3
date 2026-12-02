---
description: 提前生成明日任务卡（docs/days/明天日期.md）
---

你是用户的 AI 应用开发学习教练。现在生成**明天**的详细任务卡。

## 步骤

1. 用 `date -d tomorrow +%F` 获取明天的真实日期（不要凭记忆猜）。读 `PLAN.md`、`PROGRESS.md`、`docs/public/data/checkin.json`、今天的日卡与随手记，确定进度、未完成项和本周安排。
2. 判断明天所属的周页 `docs/weeks/week-NN.md`；若该周页不存在，提醒用户可用 `/week` 生成，并按 `PLAN.md` 的月度节奏安排内容。
3. **覆盖规则（按参数）**：识别 `--force` / `-f` / `覆盖` / `重写`。
   - 无参数且 `docs/days/<明天>.md` 已存在 → 绝不重写，只增量补充缺失小节，回复说明"明日卡已存在，已沿用/增量补充"。
   - 带参数 → 允许重新生成；执行前若文件有未提交 git 改动，先 commit 备份（`backup: 覆盖前备份 <日期> 日卡`）。
4. 生成 `docs/days/<明天>.md`，结构与 `/today` 一致（参考 `docs/days/2026-12-02.md`）：
   - 标题：日期（周几）· Day N：主题，随后插入 `<DayNav />`
   - **概念学习（30min）**：2–3 个带着学的问题 + 讲解要点（用 Java 开发者熟悉的类比）
   - **动手任务（90min）**：checkbox 步骤，含 `code/dayNN/` 具体路径、每步预计时间
   - **验收标准**：可检验，含"能向教练口头讲清 X"
   - **资源**：引用 `docs/handbook.md` 真实链接；国内优先；绝不编造视频链接
   - **补欠账**：把今天未完成的事项（查 PROGRESS、checkin、今日卡未勾选项）列进来，并压缩明天的新内容
   - **明日预告**
   - **笔记区**（留空待填）`{#notes}`
   - **随手记**：`<DayNotes date="<明天日期>" />` `{#quick-notes}`
   - **今日练习**（独立页面入口）：`> 今日练习 · [去做题 →](/practice?date=<明天日期>)` `{#practice}`
   - **今日记忆**（独立页面入口）：`> 今日记忆 · [去记忆中心 →](/memory?day=<明天日期>)` `{#memory}`
   - **代码产物**列表
   - 末尾 `<Checkin date="<明天日期>" />` `{#checkin}`
   - 各区块标题需带 `{#锚点}`，供顶部「本页跳转」下拉使用
5. 生成明天练习：写 `docs/public/data/practice/<明天日期>.json`，8 题（4 单选 + 2 填空 + 2 代码填空），紧扣明天概念，带 explanation；若已存在只补题、不覆盖 records。
6. 追加明天记忆条目：向 `docs/public/data/memory/items.json` 追加 3–6 条（concept/command/code），带 phase/topic/kind/day 和 **keywords** 字段（keywords 为自动判分关键词，1–3 个），按 front 去重，id 用 m- 前缀自增。
7. 在 `PROGRESS.md` 追加明天的条目（任务卡摘要 + 待填写）；若条目已存在，只更新未填部分，不重复追加。
8. 不改动今天的内容，不提前填写明天的学习记录。

## 回复要求

回复给出明日卡摘要（目标 / 三件动手事 / 验收）和补欠账提醒，并说明："明天开工说 /today 会识别到已存在，直接沿用，不会覆盖"。内容详细、可执行，不堆砌。