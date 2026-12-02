<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { fetchJSON } from '../utils'

type Item = {
  id: string
  phase?: string
  topic?: string
  kind: 'concept' | 'command' | 'code'
  front: string
  back: string
  keywords?: string[]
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

const inputs = ref<Record<string, string>>({})
const attempts = ref<Record<string, { tries: number; misses: number; done: boolean; correct: boolean }>>({})
const revealed = ref<Record<string, boolean>>({})

const mode = ref<'review' | 'browse'>('review')
const queueIds = ref<string[]>([])
const qi = ref(0)
const finished = ref(false)

const showAdd = ref(false)
const addForm = ref({ kind: 'concept', phase: '12月 · LLM基础', topic: '', front: '', back: '', keywords: '', day: '' })
const addMsg = ref('')

async function load() {
  let j = await fetchJSON<any>('/api/memory')
  if (!j) {
    const itemsData = await fetchJSON<Item[]>(`/data/memory/items.json?t=${Date.now()}`)
    const progData = await fetchJSON<Progress>(`/data/memory/progress.json?t=${Date.now()}`)
    j = { items: itemsData || [], progress: progData || {} }
  }
  items.value = j.items || []
  progress.value = j.progress || {}
  buildQueue()
}

function isDue(i: Item): boolean {
  const p = progress.value[i.id]
  if (!p || p.status !== 'known') return true
  return (Date.now() - new Date(p.lastReviewed).getTime()) / 86400000 >= 7
}

function buildQueue() {
  const due = items.value.filter(isDue)
  const order = (s?: string) => (s === 'fuzzy' ? 1 : s === 'known' ? 3 : 0)
  due.sort((a, b) => order(progress.value[a.id]?.status) - order(progress.value[b.id]?.status))
  queueIds.value = due.map((i) => i.id)
  qi.value = 0
  finished.value = false
}

onMounted(() => {
  try {
    const d = new URLSearchParams(window.location.search).get('day')
    if (d) day.value = d
  } catch {
    /* ignore */
  }
  load()
})

const current = computed<Item | null>(() => items.value.find((i) => i.id === queueIds.value[qi.value]) ?? null)

function normalize(s: string): string {
  return s.trim().toLowerCase().replace(/[\s，。,.、！？!?：:；;（）()【】\[\]"'“”‘’]/g, '')
}

function matches(item: Item, input: string): boolean {
  const n = normalize(input)
  if (!n) return false
  const kw = (item.keywords || []).map(normalize).filter(Boolean)
  if (kw.length) return kw.some((k) => n.includes(k))
  const back = normalize(item.back)
  return back.includes(n) || n.includes(back)
}

async function submitAnswer(item: Item) {
  const input = inputs.value[item.id] || ''
  if (!input.trim()) return
  const st = attempts.value[item.id] || { tries: 0, misses: 0, done: false, correct: false }
  const next = { ...st, tries: st.tries + 1 }
  next.correct = matches(item, input)
  if (!next.correct) next.misses++
  next.done = true
  attempts.value = { ...attempts.value, [item.id]: next }
  revealed.value = { ...revealed.value, [item.id]: true }
  let status: 'new' | 'fuzzy' | 'known' = 'new'
  if (next.correct) status = next.misses === 0 ? 'known' : 'fuzzy'
  try {
    const r = await fetch(import.meta.env.BASE_URL.replace(/\/$/, '') + '/api/memory', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: item.id, status }),
    })
    if (!r.ok) throw new Error()
    progress.value = {
      ...progress.value,
      [item.id]: {
        status,
        reviews: (progress.value[item.id]?.reviews || 0) + 1,
        lastReviewed: new Date().toISOString(),
      },
    }
  } catch {
    /* dev 模式下才能写文件 */
  }
}

function retryItem(item: Item) {
  attempts.value = {
    ...attempts.value,
    [item.id]: { tries: 0, misses: 0, done: false, correct: false },
  }
  inputs.value = { ...inputs.value, [item.id]: '' }
  revealed.value = { ...revealed.value, [item.id]: false }
}

function nextCard() {
  if (qi.value < queueIds.value.length - 1) qi.value++
  else finished.value = true
}

function restartQueue() {
  buildQueue()
}

async function createItem() {
  addMsg.value = ''
  const f = addForm.value
  if (!f.front.trim() || !f.back.trim()) {
    addMsg.value = '正面和背面都要填'
    return
  }
  try {
    const r = await fetch(import.meta.env.BASE_URL.replace(/\/$/, '') + '/api/memory', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        action: 'create',
        item: {
          kind: f.kind,
          phase: f.phase,
          topic: f.topic,
          front: f.front,
          back: f.back,
          keywords: f.keywords.split(/[,，]/).map((s) => s.trim()).filter(Boolean),
          day: f.day || undefined,
        },
      }),
    })
    if (!r.ok) throw new Error()
    addMsg.value = '✓ 已保存'
    addForm.value = { ...addForm.value, front: '', back: '', keywords: '' }
    await load()
  } catch {
    addMsg.value = '保存失败：需在 npm run dev 模式下使用'
  }
}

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
        const p = progress.value[i.id]
        if (!p || p.status !== 'known') return true
        return (Date.now() - new Date(p.lastReviewed).getTime()) / 86400000 >= 7
      }
      return s === statusFilter.value
    })
    .filter((i) => !keyword.value || (i.front + i.back).toLowerCase().includes(keyword.value.toLowerCase())),
)

const TOPIC_ORDER = ['基础概念', 'Python基础', 'Python工具', 'Vue', '代码片段', 'Prompt工程', '工程化', '错题沉淀']

const grouped = computed(() => {
  const map = new Map<string, Item[]>()
  for (const i of filtered.value) {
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
      <div class="mem-mode">
        <button :class="{ on: mode === 'review' }" @click="mode = 'review'">复习队列</button>
        <button :class="{ on: mode === 'browse' }" @click="mode = 'browse'">浏览</button>
      </div>
    </div>

    <!-- 复习队列模式 -->
    <div v-if="mode === 'review'" class="review-wrap">
      <div v-if="finished" class="review-done">
        <div class="review-done-title">本轮复习完成 🎉</div>
        <div class="notes-empty">共复习 {{ queueIds.length }} 张。想再来一轮可以点下面的按钮（已掌握的不会重复出现，除非满 7 天）。</div>
        <button class="ci-btn sm" @click="restartQueue">开始新一轮</button>
      </div>
      <template v-else-if="current">
        <div class="review-top">
          <span>第 {{ qi + 1 }} / {{ queueIds.length }} 张</span>
          <span class="mem-kind">{{ current.kind === 'concept' ? '概念' : current.kind === 'command' ? '命令' : '代码' }}</span>
          <span class="mem-st">{{ label(statusOf(current)) }}</span>
        </div>
        <div class="mem-card review-card" :class="`st-${statusOf(current)}`">
          <div class="mem-front">{{ current.front }}</div>

          <div class="mem-answer">
            <input
              v-model="inputs[current.id]"
              class="pq-input"
              placeholder="写出你的答案，答对自动判定"
              :disabled="attempts[current.id]?.done"
              @keydown.enter="submitAnswer(current)"
            />
            <button
              v-if="!attempts[current.id]?.done"
              class="ci-btn sm"
              :disabled="!inputs[current.id]?.trim()"
              @click="submitAnswer(current)"
            >
              提交答案
            </button>
            <button v-else class="ci-btn ghost sm" @click="retryItem(current)">再试一次</button>
            <button class="ci-btn ghost sm" @click="revealed[current.id] = !revealed[current.id]">
              {{ revealed[current.id] ? '收起答案' : '看答案' }}
            </button>
          </div>

          <div v-if="attempts[current.id]?.done" class="mem-result" :class="attempts[current.id]?.correct ? 'ok' : 'bad'">
            {{ attempts[current.id]?.correct ? (attempts[current.id]?.misses ? '✓ 对了（试错后答对 → 模糊）' : '✓ 一次答对 → 掌握') : '✗ 再想想，答案如下' }}
          </div>

          <div v-if="revealed[current.id]" class="mem-back">{{ current.back }}</div>
        </div>
        <div class="review-actions">
          <button class="ci-btn sm" @click="nextCard">下一张 →</button>
        </div>
      </template>
      <div v-else class="notes-empty">没有待复习条目 🎉</div>
    </div>

    <!-- 浏览模式 -->
    <template v-else>
      <div class="mem-add-row" style="margin-bottom: 10px">
        <button class="ci-btn ghost sm" @click="showAdd = !showAdd">
          {{ showAdd ? '收起' : '+ 添加记忆条目' }}
        </button>
      </div>

      <div v-if="showAdd" class="mem-add">
        <div class="mem-add-row">
          <select v-model="addForm.kind">
            <option value="concept">概念</option>
            <option value="command">命令</option>
            <option value="code">代码</option>
          </select>
          <input v-model="addForm.phase" placeholder="阶段（如 12月 · LLM基础）" />
          <input v-model="addForm.topic" placeholder="主题（如 Python工具）" />
          <input v-model="addForm.day" placeholder="关联日期（可选，YYYY-MM-DD）" />
        </div>
        <input v-model="addForm.front" class="mem-add-full" placeholder="正面：问题 / 命令描述（必填）" />
        <textarea v-model="addForm.back" class="mem-add-full" rows="2" placeholder="背面：答案 / 解释（必填）"></textarea>
        <input v-model="addForm.keywords" class="mem-add-full" placeholder="判分关键词，逗号分隔（如：首字延迟,time to first token）" />
        <div class="mem-add-row">
          <button class="ci-btn sm" @click="createItem">保存条目</button>
          <span class="ci-msg">{{ addMsg }}</span>
          <span class="notes-empty" style="margin: 0 0 0 auto">批量生成：在对话里说 <code>/gen 记忆 主题</code></span>
        </div>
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
      <template v-for="g in grouped" :key="g.topic">
        <h3 class="mem-section">
          {{ g.topic }}
          <span class="mem-section-count">{{ g.list.length }}</span>
        </h3>
        <div class="mem-grid">
          <div v-for="i in g.list" :key="i.id" class="mem-card" :class="`st-${statusOf(i)}`">
            <div class="mem-card-head">
              <span class="mem-kind">{{ i.kind === 'concept' ? '概念' : i.kind === 'command' ? '命令' : '代码' }}</span>
              <span class="mem-topic"><template v-if="i.day">{{ i.day.slice(5) }}</template></span>
              <span class="mem-st">{{ label(statusOf(i)) }}</span>
            </div>
            <div class="mem-front">{{ i.front }}</div>

            <div class="mem-answer">
              <input
                v-model="inputs[i.id]"
                class="pq-input"
                placeholder="写出你的答案，答对自动判定"
                :disabled="attempts[i.id]?.done"
                @keydown.enter="submitAnswer(i)"
              />
              <button v-if="!attempts[i.id]?.done" class="ci-btn sm" :disabled="!inputs[i.id]?.trim()" @click="submitAnswer(i)">
                提交答案
              </button>
              <button v-else class="ci-btn ghost sm" @click="retryItem(i)">再试一次</button>
              <button class="ci-btn ghost sm" @click="revealed[i.id] = !revealed[i.id]">
                {{ revealed[i.id] ? '收起答案' : '看答案' }}
              </button>
            </div>

            <div v-if="attempts[i.id]?.done" class="mem-result" :class="attempts[i.id]?.correct ? 'ok' : 'bad'">
              {{ attempts[i.id]?.correct ? (attempts[i.id]?.misses ? '✓ 对了（试错后答对 → 模糊）' : '✓ 一次答对 → 掌握') : '✗ 再想想，答案如下' }}
            </div>

            <div v-if="revealed[i.id]" class="mem-back">{{ i.back }}</div>
          </div>
        </div>
      </template>
    </template>
  </div>
</template>