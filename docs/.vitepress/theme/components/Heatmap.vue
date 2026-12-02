<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { url } from '../utils'

type Rec = { minutes?: number; done?: boolean; note?: string }

const START = new Date(2026, 11, 1) // 2026-12-01
const END = new Date(2027, 4, 31) // 2027-05-31
const data = ref<Record<string, Rec>>({})

function fmt(d: Date): string {
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}
function parse(s: string): Date {
  const [y, m, d] = s.split('-').map(Number)
  return new Date(y, m - 1, d)
}

async function load() {
  try {
    const res = await fetch(url(`/data/checkin.json?t=${Date.now()}`))
    data.value = await res.json()
  } catch {
    data.value = {}
  }
}
onMounted(() => {
  load()
  window.addEventListener('aifs-checkin', load)
})
onUnmounted(() => window.removeEventListener('aifs-checkin', load))

type Cell = { date: string; inRange: boolean; future: boolean; rec?: Rec }

const weeks = computed<Cell[][]>(() => {
  const cols: Cell[][] = []
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const cur = new Date(START)
  cur.setDate(cur.getDate() - ((cur.getDay() + 6) % 7)) // 回退到周一
  while (cur <= END) {
    const col: Cell[] = []
    for (let i = 0; i < 7; i++) {
      const d = new Date(cur)
      d.setDate(cur.getDate() + i)
      const ds = fmt(d)
      col.push({
        date: ds,
        inRange: d >= START && d <= END,
        future: d > today,
        rec: data.value[ds],
      })
    }
    cols.push(col)
    cur.setDate(cur.getDate() + 7)
  }
  return cols
})

const monthLabels = computed(() =>
  weeks.value.map((col, i) => {
    const first = parse(col[0].date)
    const prev = i > 0 ? parse(weeks.value[i - 1][0].date) : null
    if (!prev || first.getMonth() !== prev.getMonth()) return `${first.getMonth() + 1}月`
    return ''
  })
)

function level(rec?: Rec): number {
  if (!rec) return 0
  const m = rec.minutes ?? 0
  if (m >= 150) return 4
  if (m >= 90) return 3
  if (m >= 45) return 2
  return 1
}

function tip(cell: Cell): string {
  if (!cell.inRange) return ''
  if (!cell.rec) return `${cell.date} · 未打卡`
  const parts = [`${cell.date} · ${cell.rec.minutes ?? 0} 分钟`]
  parts.push(cell.rec.done ? '核心任务完成' : '核心任务未完成')
  if (cell.rec.note) parts.push(cell.rec.note)
  return parts.join(' · ')
}

const stats = computed(() => {
  const recs = Object.entries(data.value)
  const days = recs.length
  const totalMin = recs.reduce((s, [, r]) => s + (r.minutes ?? 0), 0)
  // 连续打卡：从今天（或昨天）往前数
  let streak = 0
  const d = new Date()
  d.setHours(0, 0, 0, 0)
  if (!data.value[fmt(d)]) d.setDate(d.getDate() - 1)
  while (data.value[fmt(d)]) {
    streak++
    d.setDate(d.getDate() - 1)
  }
  return { days, streak, hours: (totalMin / 60).toFixed(1) }
})
</script>

<template>
  <div class="heatmap-wrap">
    <div class="hm-stats">
      <span>累计打卡 <b>{{ stats.days }}</b> 天</span>
      <span>连续 <b>{{ stats.streak }}</b> 天</span>
      <span>总时长 <b>{{ stats.hours }}</b> 小时</span>
      <span class="hm-goal">目标区间 2026.12.01 – 2027.05.31</span>
    </div>
    <div class="hm-scroll">
      <div class="hm-months">
        <span v-for="(m, i) in monthLabels" :key="i" class="hm-month">{{ m }}</span>
      </div>
      <div class="hm-grid">
        <div v-for="(col, i) in weeks" :key="i" class="hm-col">
          <div
            v-for="cell in col"
            :key="cell.date"
            class="hm-cell"
            :class="[`l${level(cell.rec)}`, { out: !cell.inRange, future: cell.future }]"
            :title="tip(cell)"
          ></div>
        </div>
      </div>
    </div>
    <div class="hm-legend">
      少
      <span class="hm-cell l0"></span>
      <span class="hm-cell l1"></span>
      <span class="hm-cell l2"></span>
      <span class="hm-cell l3"></span>
      <span class="hm-cell l4"></span>
      多（按学习时长分级）
    </div>
  </div>
</template>
