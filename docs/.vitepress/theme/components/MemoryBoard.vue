<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

type Item = {
  id: string
  phase?: string
  topic?: string
  kind: 'concept' | 'command' | 'code'
  front: string
  back: string
  day?: string
}
type Progress = Record<string, { status: 'new' | 'fuzzy' | 'known'; reviews: number; lastReviewed: string }>

const items = ref<Item[]>([])
const progress = ref<Progress>({})
const phase = ref('')
const topic = ref('')
const statusFilter = ref('')
const keyword = ref('')
const day = ref<string>('')
const opened = ref<Record<string, boolean>>({})

async function load() {
  try {
    const r = await fetch('/api/memory')
    const j = await r.json()
    items.value = j.items || []
    progress.value = j.progress || {}
  } catch {
    items.value = []
  }
}
onMounted(() => {
  // 仅在客户端读取 URL 参数（SSR 安全）
  try {
    const d = new URLSearchParams(window.location.search).get('day')
    if (d) day.value = d
  } catch {
    /* ignore */
  }
  load()
})

const phases = computed(() => [...new Set(items.value.map((i) => i.phase).filter(Boolean))].sort())
const topics = computed(() => [...new Set(items.value.map((i) => i.topic).filter(Boolean))].sort())

const filtered = computed(() =>
  items.value
    .filter((i) => !day.value || i.day === day.value)
    .filter((i) => !phase.value || i.phase === phase.value)
    .filter((i) => !topic.value || i.topic === topic.value)
    .filter((i) => {
      if (!statusFilter.value) return true
      const s = progress.value[i.id]?.status || 'new'
      if (statusFilter.value === 'due') {
        const s2 = progress.value[i.id]
        if (!s2 || s2.status !== 'known') return true
        const days = (Date.now() - new Date(s2.lastReviewed).getTime()) / 86400000
        return days >= 7
      }
      return s === statusFilter.value
    })
    .filter((i) => !keyword.value || (i.front + i.back).toLowerCase().includes(keyword.value.toLowerCase())),
)

const stats = computed(() => {
  let known = 0
  let fuzzy = 0
  const total = items.value.length
  for (const i of items.value) {
    const s = progress.value[i.id]?.status
    if (s === 'known') known++
    if (s === 'fuzzy') fuzzy++
  }
  return { total, known, fuzzy, rate: total ? Math.round((known / total) * 100) : 0 }
})

function statusOf(i: Item): string {
  return progress.value[i.id]?.status || 'new'
}

function label(s: string): string {
  return s === 'known' ? '掌握' : s === 'fuzzy' ? '模糊' : '陌生'
}

function toggle(i: Item) {
  opened.value[i.id] = !opened.value[i.id]
}

async function mark(i: Item, s: 'new' | 'fuzzy' | 'known') {
  try {
    const r = await fetch('/api/memory', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: i.id, status: s }),
    })
    if (!r.ok) throw new Error()
    progress.value = { ...progress.value, [i.id]: { status: s, reviews: (progress.value[i.id]?.reviews || 0) + 1, lastReviewed: new Date().toISOString() } }
  } catch {
    /* dev 模式下才能写入 */
  }
}

function resetDay() {
  day.value = ''
}
</script>

<template>
  <div class="memory-wrap">
    <div class="mem-stats">
      <span>共 <b>{{ stats.total }}</b> 条</span>
      <span>掌握 <b>{{ stats.known }}</b></span>
      <span>模糊 <b>{{ stats.fuzzy }}</b></span>
      <div class="mem-progress"><div class="mem-progress-in" :style="{ width: stats.rate + '%' }"></div></div>
      <span>{{ stats.rate }}%</span>
    </div>

    <div class="mem-filters">
      <input v-model="keyword" class="pq-input mem-search" placeholder="搜索…" />
      <select v-model="phase"><option value="">全部阶段</option><option v-for="p in phases" :key="p" :value="p">{{ p }}</option></select>
      <select v-model="topic"><option value="">全部主题</option><option v-for="t in topics" :key="t" :value="t">{{ t }}</option></select>
      <select v-model="statusFilter">
        <option value="">全部状态</option>
        <option value="due">待复习（陌生/模糊/掌握满7天）</option>
        <option value="new">陌生</option>
        <option value="fuzzy">模糊</option>
        <option value="known">掌握</option>
      </select>
      <span v-if="day" class="mem-day">筛选：{{ day }} <button class="note-del" @click="resetDay">✕</button></span>
    </div>

    <div v-if="!filtered.length" class="notes-empty">没有符合条件的记忆条目。</div>
    <div class="mem-grid">
      <div v-for="i in filtered" :key="i.id" class="mem-card" :class="`st-${statusOf(i)}`">
        <div class="mem-card-head">
          <span class="mem-kind">{{ i.kind === 'concept' ? '概念' : i.kind === 'command' ? '命令' : '代码' }}</span>
          <span class="mem-topic">{{ i.topic }}<template v-if="i.day"> · {{ i.day.slice(5) }}</template></span>
          <span class="mem-st">{{ label(statusOf(i)) }}</span>
        </div>
        <div class="mem-front">{{ i.front }}</div>
        <div v-if="opened[i.id]" class="mem-back">{{ i.back }}</div>
        <div class="mem-actions">
          <button v-if="!opened[i.id]" class="ci-btn ghost sm" @click="toggle(i)">看答案</button>
          <button v-else class="ci-btn ghost sm" @click="toggle(i)">收起</button>
          <button class="mem-mark" :class="{ on: statusOf(i) === 'new' }" @click="mark(i, 'new')">陌生</button>
          <button class="mem-mark" :class="{ on: statusOf(i) === 'fuzzy' }" @click="mark(i, 'fuzzy')">模糊</button>
          <button class="mem-mark" :class="{ on: statusOf(i) === 'known' }" @click="mark(i, 'known')">掌握</button>
        </div>
      </div>
    </div>
  </div>
</template>