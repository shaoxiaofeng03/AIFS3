import { defineConfig } from 'vitepress'
import fs from 'node:fs'
import path from 'node:path'
import { localApi } from './plugins/local-api'

const docsRoot = path.resolve(process.cwd(), 'docs')

/** 扫描目录自动生成侧边栏（新增周/日页面后重启 dev 即可看到） */
function mdItems(dir: string, urlPrefix: string, desc = false) {
  const full = path.join(docsRoot, dir)
  if (!fs.existsSync(full)) return []
  const files = fs.readdirSync(full).filter((f) => f.endsWith('.md'))
  files.sort()
  if (desc) files.reverse()
  return files.map((f) => ({
    text: f.replace(/\.md$/, ''),
    link: `${urlPrefix}${f.replace(/\.md$/, '')}`,
  }))
}

const dayItems = mdItems('days', '/days/', true)
const weekItems = mdItems('weeks', '/weeks/')

// 生成日页面清单（供 DayNav / WeekDays 组件使用；新日卡生成后重启 dev 即刷新）
const daysDir = path.join(docsRoot, 'days')
if (fs.existsSync(daysDir)) {
  const dayFiles = fs
    .readdirSync(daysDir)
    .filter((f) => /^\d{4}-\d{2}-\d{2}\.md$/.test(f))
    .map((f) => f.replace(/\.md$/, ''))
    .sort()
  fs.writeFileSync(
    path.join(docsRoot, 'public/data/days.json'),
    JSON.stringify(dayFiles, null, 2) + '\n',
  )
}

// 生成专题索引（扫描 docs/public/data/topics/*.json）
const topicsDir = path.join(docsRoot, 'public/data/topics')
if (fs.existsSync(topicsDir)) {
  const topicIdx = fs
    .readdirSync(topicsDir)
    .filter((f) => f.endsWith('.json') && f !== 'index.json')
    .sort()
    .map((f) => {
      const slug = f.replace(/\.json$/, '')
      try {
        const j = JSON.parse(fs.readFileSync(path.join(topicsDir, f), 'utf-8'))
        return { slug, title: j.title || slug }
      } catch {
        return { slug, title: slug }
      }
    })
  fs.writeFileSync(path.join(topicsDir, 'index.json'), JSON.stringify(topicIdx, null, 2) + '\n')
}

export default defineConfig({
  base: process.env.GITHUB_ACTIONS ? '/AIFS3/' : '/',
  title: 'AIFS3 · AI 应用开发上岸之旅',
  description: 'Java 后端 → AI 应用工程师：5 个月学习系统（2026.12 – 2027.5）',
  lang: 'zh-CN',
  cleanUrls: true,
  lastUpdated: true,
  ignoreDeadLinks: true,
  vite: {
    plugins: [localApi(path.join(docsRoot, 'public/data/checkin.json'))],
  },
  themeConfig: {
    nav: [
      { text: '首页', link: '/' },
      { text: '路线图', link: '/roadmap' },
      { text: '每周计划', link: weekItems[0]?.link ?? '/weeks/week-01' },
      { text: '学习任务', link: dayItems[0]?.link ?? '/days/2026-12-01' },
      { text: '记忆', link: '/memory' },
      { text: '练习', link: '/practice' },
      { text: '速记', link: '/cheatsheet' },
      { text: '资源手册', link: '/handbook' },
    ],
    sidebar: {
      '/weeks/': [{ text: '每周计划', items: weekItems }],
      '/days/': [{ text: '每日任务', items: dayItems }],
    },
    outline: { label: '本页目录', level: [2, 3] },
    docFooter: { prev: '上一页', next: '下一页' },
    lastUpdatedText: '最后更新',
    search: {
      provider: 'local',
      options: {
        translations: {
          button: { buttonText: '搜索', buttonAriaLabel: '搜索' },
          modal: {
            noResultsText: '无结果',
            resetButtonTitle: '清除',
            footer: { selectText: '选择', navigateText: '切换', closeText: '关闭' },
          },
        },
      },
    },
  },
})
