<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { fetchJSON } from '../utils'

function today(): string {
  const d = new Date()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}

const date = ref('')
const days = ref<string[]>([])
const practice = ref({ total: 0, answered: 0, correct: 0 })
const mem = ref({ due: 0, today: 0 })
const checked = ref<boolean | null>(null)

const isToday = computed(() => date.value === today())
const hasDay = computed(() => days.value.includes(date.value))

async function loadAll() {
  const d = date.value
  if (!d) return
  days.value =
    (await fetchJSON<string[]>(`/data/days.json?t=${Date.now()}`)) || []

  let pj: any = await fetchJSON<any>(`/api/practice?date=${d}`)
  if (!pj) pj = await fetchJSON<any>(`/data/practice/${d}.json?t=${Date.now()}`)
  const recs = pj?.records || {}
  practice.value = {
    total: (pj?.questions || []).length,
    answered: Object.keys(recs).length,
    correct: Object.values(recs).filter((x: any) => x && x.correct).length,
  }

  let mj = await fetchJSON<any>('/api/memory')
  if (!mj) {
    const itemsData = await fetchJSON<any[]>(`/data/memory/items.json?t=${Date.now()}`)
    const progData = await fetchJSON<Record<string, any>>(`/data/memory/progress.json?t=${Date.now()}`)
    mj = { items: itemsData || [], progress: progData || {} }
  }
  const items = mj.items || []
  const prog = mj.progress || {}
  const due = items.filter((i: any) => {
    const p = prog[i.id]
    if (!p || p.status !== 'known') return true
    return (Date.now() - new Date(p.lastReviewed).getTime()) / 86400000 >= 7
  }).length
  mem.value = { due, today: items.filter((i: any) => i.day === d).length }

  let cj = await fetchJSON<any>('/api/checkin')
  if (!cj) cj = await fetchJSON<any>(`/data/checkin.json?t=${Date.now()}`)
  const rec = cj?.[d]
  checked.value = cj ? !!rec?.done : null
}

onMounted(() => {
  let d = today()
  try {
    const q = new URLSearchParams(window.location.search).get('date')
    if (q && /^\d{4}-\d{2}-\d{2}$/.test(q)) d = q
  } catch {
    /* ignore */
  }
  date.value = d
  loadAll()
})

function onPick(e: Event) {
  const v = (e.target as HTMLInputElement).value
  if (!v) return
  date.value = v
  try {
    const u = new URL(window.location.href)
    u.searchParams.set('date', v)
    history.replaceState(null, '', u)
  } catch {
    /* ignore */
  }
  loadAll()
}

function backToday() {
  date.value = today()
  try {
    const u = new URL(window.location.href)
    u.searchParams.delete('date')
    history.replaceState(null, '', u)
  } catch {
    /* ignore */
  }
  loadAll()
}
</script>

<template>
  <div v-if="date" class="today-board">
    <div class="tb-head">
      <span>{{ date }} · {{ isToday ? '今日学习台' : '学习台' }}</span>
      <input type="date" :value="date" class="form-input small tb-date" @change="onPick" />
      <button v-if="!isToday" class="ci-btn ghost sm" @click="backToday">回到今天</button>
    </div>
    <div class="tb-grid">
      <a class="tb-card" :href="`/days/${date}`">
        <div class="tb-title">📖 学习任务</div>
        <div class="tb-stat">{{ hasDay ? '日卡已就绪' : '该日无日卡（可让教练生成）' }}</div>
        <div class="tb-go">去学习 →</div>
      </a>
      <a class="tb-card" :href="`/practice?date=${date}`">
        <div class="tb-title">✍️ 练习</div>
        <div class="tb-stat">
          {{ practice.total ? `已答 ${practice.answered}/${practice.total} 题 · 正确 ${practice.correct}` : '该日无题目' }}
        </div>
        <div class="tb-go">去做题 →</div>
      </a>
      <a class="tb-card" :href="`/memory?day=${date}`">
        <div class="tb-title">🧠 记忆</div>
        <div class="tb-stat">待复习 {{ mem.due }} 条 · 该日新增 {{ mem.today }} 条</div>
        <div class="tb-go">去背诵 →</div>
      </a>
      <a class="tb-card" :href="`/days/${date}#checkin`">
        <div class="tb-title">✅ 打卡</div>
        <div class="tb-stat">{{ checked === null ? '—' : checked ? '已打卡' : '未打卡' }}</div>
        <div class="tb-go">{{ checked ? '查看 →' : '去打卡 →' }}</div>
      </a>
    </div>
  </div>
</template>