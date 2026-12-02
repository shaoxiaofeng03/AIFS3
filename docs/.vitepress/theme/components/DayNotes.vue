<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { url } from '../utils'

const props = defineProps<{ date: string }>()

type NoteType = 'knowledge' | 'question' | 'thought'
type Note = { id: string; type: NoteType; text: string; createdAt: string }

const notes = ref<Note[]>([])
const text = ref('')
const type = ref<NoteType>('knowledge')
const loading = ref(false)
const msg = ref('')

const TYPES = [
  { key: 'knowledge', label: '知识点' },
  { key: 'question', label: '疑问' },
  { key: 'thought', label: '心得' },
] as const

async function load() {
  // 优先走本地 API（dev 模式，永远返回真 JSON）
  try {
    const r = await fetch(url(`/api/notes?date=${props.date}`))
    if (r.ok) {
      const ct = r.headers.get('content-type') || ''
      if (ct.includes('json')) {
        notes.value = await r.json()
        return
      }
    }
  } catch {
    /* dev API 不可用，走静态文件回退 */
  }
  // 回退：静态构建产物（必须校验 content-type，避免 SPA 回退的 HTML 冒充成功）
  try {
    const r = await fetch(url(`/data/notes/${props.date}.json?t=${Date.now()}`))
    const ct = r.headers.get('content-type') || ''
    notes.value = r.ok && ct.includes('json') ? await r.json() : []
  } catch {
    notes.value = []
  }
}
onMounted(load)

function fmtTime(iso: string): string {
  const d = new Date(iso)
  const p = (n: number) => String(n).padStart(2, '0')
  return `${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}

function label(t: NoteType): string {
  return TYPES.find((x) => x.key === t)?.label ?? t
}

async function add() {
  if (!text.value.trim()) return
  loading.value = true
  msg.value = ''
  try {
    const r = await fetch(url(`/api/notes?date=${props.date}`), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ type: type.value, text: text.value.trim() }),
    })
    if (!r.ok) throw new Error()
    const j = await r.json()
    if (j.record) notes.value = [...notes.value, j.record] // 立即显示，不等重新拉取
    text.value = ''
    await load() // 静默刷新兜底
    window.dispatchEvent(new Event('aifs-notes'))
  } catch {
    msg.value = '保存失败：需在 npm run dev 模式下使用'
  } finally {
    loading.value = false
  }
}

async function remove(n: Note) {
  if (!confirm('删除这条笔记？')) return
  msg.value = ''
  try {
    const r = await fetch(url(`/api/notes?date=${props.date}&id=${n.id}`), { method: 'DELETE' })
    if (!r.ok) throw new Error()
    notes.value = notes.value.filter((x) => x.id !== n.id) // 立即移除
    await load()
  } catch {
    msg.value = '删除失败：需在 npm run dev 模式下使用'
  }
}

const sorted = computed(() =>
  [...notes.value].sort((a, b) => b.createdAt.localeCompare(a.createdAt)),
)
</script>

<template>
  <div class="notes-card">
    <div class="notes-input">
      <div class="notes-types">
        <button
          v-for="t in TYPES"
          :key="t.key"
          class="notes-type"
          :class="{ active: type === t.key }"
          @click="type = t.key"
        >
          {{ t.label }}
        </button>
      </div>
      <textarea
        v-model="text"
        rows="3"
        placeholder="记录一条：知识点 / 疑问 / 心得……"
        @keydown.ctrl.enter="add"
      ></textarea>
      <div class="notes-actions">
        <button class="ci-btn" :disabled="loading || !text.trim()" @click="add">添加</button>
        <span class="ci-msg">{{ msg }}</span>
      </div>
    </div>

    <div v-if="sorted.length" class="notes-list">
      <div v-for="n in sorted" :key="n.id" class="note-item" :class="`t-${n.type}`">
        <div class="note-head">
          <span class="note-type">{{ label(n.type) }}</span>
          <span class="note-time">{{ fmtTime(n.createdAt) }}</span>
          <button class="note-del" title="删除" @click="remove(n)">✕</button>
        </div>
        <div class="note-text">{{ n.text }}</div>
      </div>
    </div>
    <div v-else class="notes-empty">还没有记录。从今天的第一条知识点开始吧。</div>
  </div>
</template>