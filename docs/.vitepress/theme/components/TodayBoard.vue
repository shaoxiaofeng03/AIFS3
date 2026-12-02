<script setup lang="ts">
import { onMounted, ref } from 'vue'

function today(): string {
  const d = new Date()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}

const date = ref('')
const hasDay = ref(false)
const practice = ref({ total: 0, answered: 0, correct: 0 })
const mem = ref({ due: 0, today: 0 })
const checked = ref<boolean | null>(null)

onMounted(async () => {
  date.value = today()
  try {
    const days = await (await fetch(`/data/days.json?t=${Date.now()}`)).json()
    hasDay.value = Array.isArray(days) && days.includes(date.value)
  } catch {
    /* ignore */
  }
  try {
    const r = await fetch(`/api/practice?date=${date.value}`)
    const j = await r.json()
    const qs = j.questions || []
    const recs = j.records || {}
    practice.value = {
      total: qs.length,
      answered: Object.keys(recs).length,
      correct: Object.values(recs).filter((x: any) => x && x.correct).length,
    }
  } catch {
    /* ignore */
  }
  try {
    const r = await fetch('/api/memory')
    const j = await r.json()
    const items = j.items || []
    const prog = j.progress || {}
    const due = items.filter((i: any) => {
      const p = prog[i.id]
      if (!p || p.status !== 'known') return true
      return (Date.now() - new Date(p.lastReviewed).getTime()) / 86400000 >= 7
    }).length
    mem.value = { due, today: items.filter((i: any) => i.day === date.value).length }
  } catch {
    /* ignore */
  }
  try {
    const r = await fetch('/api/checkin')
    const j = await r.json()
    const rec = j[date.value]
    checked.value = rec ? !!rec.done : false
  } catch {
    checked.value = null
  }
})
</script>

<template>
  <div v-if="date" class="today-board">
    <div class="tb-head">{{ date }} · 今日学习台</div>
    <div class="tb-grid">
      <a class="tb-card" :href="`/days/${date}`">
        <div class="tb-title">📖 学习任务</div>
        <div class="tb-stat">{{ hasDay ? '今日卡已就绪' : '今日卡未生成（对教练说 /today）' }}</div>
        <div class="tb-go">去学习 →</div>
      </a>
      <a class="tb-card" :href="`/practice?date=${date}`">
        <div class="tb-title">✍️ 今日练习</div>
        <div class="tb-stat">
          {{ practice.total ? `已完成 ${practice.answered}/${practice.total} 题 · 正确 ${practice.correct}` : '暂无题目' }}
        </div>
        <div class="tb-go">去做题 →</div>
      </a>
      <a class="tb-card" :href="`/memory?day=${date}`">
        <div class="tb-title">🧠 记忆复习</div>
        <div class="tb-stat">待复习 {{ mem.due }} 条 · 今日新增 {{ mem.today }} 条</div>
        <div class="tb-go">去背诵 →</div>
      </a>
      <a class="tb-card" :href="`/days/${date}#checkin`">
        <div class="tb-title">✅ 今日打卡</div>
        <div class="tb-stat">{{ checked === null ? '—' : checked ? '已打卡' : '未打卡' }}</div>
        <div class="tb-go">{{ checked ? '查看 →' : '去打卡 →' }}</div>
      </a>
    </div>
  </div>
</template>