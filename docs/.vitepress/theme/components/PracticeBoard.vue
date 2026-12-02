<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { url, fetchJSON } from '../utils'

type Wrong = { q: any; record: any }
type IndexRow = { date: string; total: number; answered: number; correct: number; wrong: Wrong[] }

const date = ref('')
const index = ref<IndexRow[]>([])

function today(): string {
  const d = new Date()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}
function parse(s: string): Date {
  const [y, m, d] = s.split('-').map(Number)
  return new Date(y, m - 1, d)
}
function fmt(d: Date): string {
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}

async function loadIndex() {
  const fromApi = await fetchJSON<IndexRow[]>(`/api/practice/index?t=${Date.now()}`)
  if (fromApi) {
    index.value = fromApi
    return
  }
  // 静态回退（GitHub Pages 等无 API 环境）：从 days.json + 各日练习文件推导
  const daysList = (await fetchJSON<string[]>(`/data/days.json?t=${Date.now()}`)) || []
  const rows = await Promise.all(
    daysList.map(async (d) => {
      const j = await fetchJSON<any>(`/data/practice/${d}.json?t=${Date.now()}`)
      if (!j) return null
      const qs = j.questions || []
      const recs = j.records || {}
      const wrong = qs
        .filter((q: any) => recs[q.id] && recs[q.id].correct === false)
        .map((q: any) => ({ q, record: recs[q.id] }))
      return {
        date: d,
        total: qs.length,
        answered: Object.keys(recs).length,
        correct: Object.values(recs).filter((r: any) => r && r.correct).length,
        wrong,
      } as IndexRow
    }),
  )
  index.value = rows.filter(Boolean) as IndexRow[]
}

onMounted(() => {
  try {
    const d = new URLSearchParams(window.location.search).get('date')
    date.value = d && /^\d{4}-\d{2}-\d{2}$/.test(d) ? d : today()
  } catch {
    date.value = today()
  }
  loadIndex()
})

function go(day: string) {
  date.value = day
  try {
    const u = new URL(window.location.href)
    u.searchParams.set('date', day)
    history.replaceState(null, '', u)
  } catch {
    /* ignore */
  }
}

function onPick(e: Event) {
  const v = (e.target as HTMLInputElement).value
  if (v) go(v)
}

const weeks = computed(() => {
  const map = new Map<string, IndexRow[]>()
  for (const r of index.value) {
    const d = parse(r.date)
    const monday = new Date(d)
    monday.setDate(d.getDate() - ((d.getDay() + 6) % 7))
    const key = fmt(monday)
    if (!map.has(key)) map.set(key, [])
    map.get(key)!.push(r)
  }
  return [...map.entries()]
    .sort((a, b) => b[0].localeCompare(a[0]))
    .map(([start, rows]) => ({
      start,
      end: fmt(new Date(parse(start).getTime() + 6 * 86400000)),
      rows: rows.sort((a, b) => b.date.localeCompare(a.date)),
    }))
})

const wrongList = computed(() =>
  index.value
    .flatMap((r) => r.wrong.map((w) => ({ date: r.date, ...w })))
    .slice()
    .reverse(),
)
</script>

<template>
  <div v-if="date" class="practice-page">
    <div class="practice-head">
      <label>日期：</label>
      <input type="date" :value="date" class="form-input small" @change="onPick" />
      <a :href="`/days/${date}`">← 返回当天日卡</a>
    </div>

    <DayPractice :date="date" :key="date" />

    <h2 class="pp-section">历史练习</h2>
    <div v-if="!index.length" class="notes-empty">还没有练习记录。</div>
    <details
      v-for="w in weeks"
      :key="w.start"
      class="pp-week"
      :open="w.rows.some((r) => r.date === date)"
    >
      <summary>
        周 {{ w.start.slice(5) }} ~ {{ w.end.slice(5) }}
        <span class="pp-week-count">{{ w.rows.length }} 天</span>
      </summary>
      <div
        v-for="r in w.rows"
        :key="r.date"
        class="pp-row"
        :class="{ active: r.date === date }"
        @click="go(r.date)"
      >
        <span class="pp-date">{{ r.date.slice(5) }}</span>
        <span class="pp-stat">{{ r.answered }}/{{ r.total }} 答 · 正确 {{ r.correct }}</span>
        <span class="pp-bar"><i :style="{ width: (r.total ? (r.answered / r.total) * 100 : 0) + '%' }"></i></span>
      </div>
    </details>

    <h2 class="pp-section">错题本（{{ wrongList.length }}）</h2>
    <div v-if="!wrongList.length" class="notes-empty">暂无错题。</div>
    <div v-for="(w, idx) in wrongList" :key="w.date + '-' + idx" class="pp-wrong">
      <div class="pp-wrong-head">
        <span class="pq-tag">{{ w.q.type === 'choice' ? '选择' : w.q.type === 'code' ? '代码' : '填空' }}</span>
        <span class="pp-wrong-date">{{ w.date }}</span>
        <a href="javascript:void(0)" @click="go(w.date)">去重练 →</a>
      </div>
      <div class="pp-wrong-q">{{ w.q.question }}</div>
      <div class="pp-wrong-a">
        正确答案：{{ w.q.type === 'choice' ? w.q.options?.[Number(w.q.answer)] : w.q.answer }}
      </div>
      <div v-if="w.q.explanation" class="pp-wrong-e">{{ w.q.explanation }}</div>
    </div>
  </div>
</template>