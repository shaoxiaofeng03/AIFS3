<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { fetchJSON } from '../utils'

type MemItem = { id: string; topic?: string; kind: string; front: string; back: string; day?: string }
type IndexRow = { date: string; total: number; answered: number; correct: number; wrong: { q: any }[] }

const days = ref<string[]>([])
const items = ref<MemItem[]>([])
const index = ref<IndexRow[]>([])
const weekKey = ref('')

function fmt(d: Date): string {
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}
function parse(s: string): Date {
  const [y, m, d] = s.split('-').map(Number)
  return new Date(y, m - 1, d)
}
function mondayOf(s: string): string {
  const d = parse(s)
  d.setDate(d.getDate() - ((d.getDay() + 6) % 7))
  return fmt(d)
}
function endOf(k: string): string {
  return fmt(new Date(parse(k).getTime() + 6 * 86400000))
}

async function load() {
  days.value = (await fetchJSON<string[]>(`/data/days.json?t=${Date.now()}`)) || []

  let mj = await fetchJSON<any>('/api/memory')
  if (!mj) {
    const itemsData = await fetchJSON<MemItem[]>(`/data/memory/items.json?t=${Date.now()}`)
    mj = { items: itemsData || [] }
  }
  items.value = mj.items || []

  let pi = await fetchJSON<IndexRow[]>(`/api/practice/index?t=${Date.now()}`)
  if (!pi) {
    const rows = await Promise.all(
      days.value.map(async (d) => {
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
    pi = rows.filter(Boolean) as IndexRow[]
  }
  index.value = pi

  const keys = weekKeys.value
  const todayMon = mondayOf(fmt(new Date()))
  if (!weekKey.value) {
    weekKey.value = keys.includes(todayMon)
      ? todayMon
      : (keys.filter((k) => k <= todayMon).pop() ?? keys[0] ?? '')
  }
}
onMounted(load)

const weekKeys = computed(() => {
  const set = new Set<string>()
  for (const d of days.value) set.add(mondayOf(d))
  for (const i of items.value) if (i.day) set.add(mondayOf(i.day))
  return [...set].sort()
})

const range = computed(() => ({ start: weekKey.value, end: weekKey.value ? endOf(weekKey.value) : '' }))

function inWeek(d?: string): boolean {
  return !!d && !!range.value.start && d >= range.value.start && d <= range.value.end
}

const weekDays = computed(() => days.value.filter((d) => inWeek(d)))
const weekItems = computed(() => items.value.filter((i) => inWeek(i.day)))
const weekIndex = computed(() => index.value.filter((r) => inWeek(r.date)))

const points = computed(() => weekItems.value.filter((i) => i.kind !== 'code'))
const codes = computed(() => weekItems.value.filter((i) => i.kind === 'code'))
const wrong = computed(() =>
  weekIndex.value.flatMap((r) => r.wrong.map((w) => ({ date: r.date, q: w.q }))),
)

const TOPIC_ORDER = ['基础概念', 'Python基础', 'Python工具', 'Vue', '代码片段', 'Prompt工程', '工程化', '错题沉淀']

const pointGroups = computed(() => {
  const map = new Map<string, MemItem[]>()
  for (const i of points.value) {
    const t = i.topic || '未分类'
    if (!map.has(t)) map.set(t, [])
    map.get(t)!.push(i)
  }
  const keys = [...map.keys()].sort((a, b) => {
    const ia = TOPIC_ORDER.indexOf(a)
    const ib = TOPIC_ORDER.indexOf(b)
    if (ia !== -1 && ib !== -1) return ia - ib
    if (ia !== -1) return -1
    if (ib !== -1) return 1
    return a.localeCompare(b)
  })
  return keys.map((topic) => ({ topic, list: map.get(topic)! }))
})

const stats = computed(() => {
  const totalQ = weekIndex.value.reduce((s, r) => s + r.total, 0)
  const ansQ = weekIndex.value.reduce((s, r) => s + r.answered, 0)
  const okQ = weekIndex.value.reduce((s, r) => s + r.correct, 0)
  return { days: weekDays.value.length, cards: weekItems.value.length, totalQ, ansQ, okQ }
})

function kindLabel(k: string): string {
  return k === 'concept' ? '概念' : k === 'command' ? '命令' : '代码'
}
function answerOf(q: any): string {
  return q.type === 'choice' ? String(q.options?.[Number(q.answer)] ?? '') : String(q.answer)
}
</script>

<template>
  <div class="cs-wrap">
    <div class="cs-head">
      <label>周：</label>
      <select v-model="weekKey" class="form-input small">
        <option v-for="k in weekKeys" :key="k" :value="k">{{ k.slice(5) }} ~ {{ endOf(k).slice(5) }}</option>
      </select>
      <span class="cs-stats">
        {{ stats.days }} 个日卡 · {{ stats.cards }} 条记忆 · 练习 {{ stats.ansQ }}/{{ stats.totalQ }}（正确 {{ stats.okQ }}）
      </span>
    </div>

    <div v-if="!weekKey" class="notes-empty">还没有内容。先去 /today 领一张日卡。</div>

    <template v-else>
      <h2 class="cs-section">知识点速记</h2>
      <div v-if="!points.length" class="notes-empty">本周还没有记忆条目（用 /gen 记忆 主题 生成）。</div>
      <div v-for="g in pointGroups" :key="g.topic">
        <h3 class="cs-topic">{{ g.topic }} <span class="mem-section-count">{{ g.list.length }}</span></h3>
        <div class="cs-list">
          <div v-for="i in g.list" :key="i.id" class="cs-row">
            <span class="cs-kind">{{ kindLabel(i.kind) }}</span>
            <div class="cs-body">
              <div class="cs-front">{{ i.front }}</div>
              <div class="cs-back">{{ i.back }}</div>
            </div>
          </div>
        </div>
      </div>

      <h2 class="cs-section">代码速查</h2>
      <div v-if="!codes.length" class="notes-empty">本周还没有代码条目。</div>
      <div v-for="i in codes" :key="i.id" class="cs-code">
        <div class="cs-code-title">{{ i.front }}</div>
        <pre><code>{{ i.back }}</code></pre>
      </div>

      <h2 class="cs-section">易错点（本周练习错题）</h2>
      <div v-if="!wrong.length" class="notes-empty">本周没有错题 🎉</div>
      <div v-for="(w, idx) in wrong" :key="idx" class="cs-wrong">
        <div class="cs-wrong-head">
          <span class="pp-wrong-date">{{ w.date }}</span>
          <a :href="`/practice?date=${w.date}`">去重练 →</a>
        </div>
        <div class="cs-wrong-q">{{ w.q.question }}</div>
        <div class="cs-wrong-a">答案：{{ answerOf(w.q) }}</div>
      </div>

      <h2 class="cs-section">本周日卡</h2>
      <div class="cs-days">
        <a v-for="d in weekDays" :key="d" :href="`/days/${d}`" class="day-chip">{{ d.slice(5) }}</a>
      </div>
    </template>
  </div>
</template>