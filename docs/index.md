---
layout: home

hero:
  name: AIFS3
  text: AI 应用开发上岸之旅
  tagline: Java 后端 → AI 应用工程师 · 2026.12 – 2027.5 · 每天 2–3 小时
  actions:
    - theme: brand
      text: 今日任务
      link: /days/2026-12-01
    - theme: alt
      text: 路线图
      link: /roadmap
    - theme: alt
      text: 资源手册
      link: /handbook

features:
  - icon: 🗺️
    title: 五个月路线
    details: 12月 LLM 基础 → 1月 RAG → 2月 Agent → 3月工程化+简历 → 4-5月面试冲刺，每月一个能跑的交付物。
    link: /roadmap
    linkText: 查看路线图
  - icon: 🔥
    title: 打卡热力图
    details: 打卡直接写本地文件（checkin.json），不用浏览器存储。颜色深浅代表学习时长，连续天数一目了然。
  - icon: 📚
    title: 资源手册
    details: 文字 + 视频资料导航，国内资源优先（官方中文文档、Datawhale、B站），按主题分类，周计划直接引用。
    link: /handbook
    linkText: 打开手册
---

## 今日学习台

<TodayBoard />

## 今日打卡

<Checkin />

## 学习热力图

<Heatmap />

## 这个系统怎么用

| 时机 | 动作 |
|---|---|
| 每天早上 | 对教练说 `/today` → 生成当日详细任务卡 |
| 前一天晚上（可选） | `/tomorrow` → 提前生成明日任务卡 |
| 每周开始 | `/week` → 生成一周详细包（7天拆解 + 资源包 + 周测范围） |
| 每天学完 | 日卡「今日练习」入口 → 独立练习页答题；「记忆」页翻牌背诵 |
| 随时 | `/drill 主题` → 临时加练一套题（默认 10 题） |
| 每天结束 | `/done` → 更新日志 + 写打卡 + git 提交笔记和代码 |
| 每周日 | `/review` → 周复盘 + 10 题周测 + 调整下周计划 |
| 随时 | `npm run dev` 打开本站，打卡、看热力图、查手册 |

> 打卡按钮需要在 `npm run dev` 模式下使用（本地 API 写文件）；`npm run build` 的静态产物为只读展示。
> 笔记写在每日页面的「笔记区」，代码放 `code/dayNN/`，每天 `/done` 一并提交——**5 个月的 commit 历史就是你的学习证明**。
