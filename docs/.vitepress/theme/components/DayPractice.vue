<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { url, fetchJSON } from '../utils'

const props = defineProps<{ date: string }>()

type Q = {
  id: string
  type: 'choice' | 'fill' | 'code'
  question: string
  options?: string[]
  code?: string
  answer: any
  accept?: string[]
  explanation?: string
}

const questions = ref<Q[]>([])
const records = ref<Record<string, any>>({})
const answers = ref<Record<string, any>>({})
const redo = ref<Record<string, boolean>>({})
const loaded = ref(false)
const saveMsg = ref('')

const showAdd = ref(false)
const addMsg = ref('')
const memMsg = ref<Record<string, string>>({})
const addForm = ref({
  type: 'choice',
  question: '',
  options: '',
  answer: '',
  accept: '',
  code: '',
  explanation: '',
})

async function load() {
  let j: any = await fetchJSON<any>(`/api/practice?date=${props.date}`)
  if (!j) j = await fetchJSON<any>(`/data/practice/${props.date}.json?t=${Date.now()}`)
  questions.value = j?.questions || []
  records.value = j?.records || {}
  for (const q of questions.value) {
    const rec = records.value[q.id]
    if (rec) answers.value[q.id] = rec.value
  }
  loaded.value = true
}
onMounted(load)

/** 本题已提交且未进入重做状态时锁定 */
function isLocked(q: Q): boolean {
  return !!records.value[q.id] && !redo.value[q.id]
}

function normalize(s: string): string {
  return s.trim().toLowerCase().replace(/\s+/g, ' ')
}

function grade(q: Q): boolean {
  const v = answers.value[q.id]
  if (q.type === 'choice') return Number(v) === Number(q.answer)
  const accepts = [String(q.answer), ...(q.accept || [])].map(normalize)
  return accepts.includes(normalize(String(v ?? '')))
}

function submit() {
  const recs: Record<string, any> = {}
  for (const q of questions.value) {
    if (isLocked(q)) continue
    recs[q.id] = {
      value: answers.value[q.id] ?? '',
      correct: grade(q),
      submittedAt: new Date().toISOString(),
    }
  }
  if (!Object.keys(recs).length) return
  records.value = { ...records.value, ...recs }
  redo.value = {}
  saveMsg.value = '已保存到本地'
  fetch(url(`/api/practice?date=${props.date}`), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ records: recs }),
  }).catch(() => {
    saveMsg.value = '保存失败：需 npm run dev 模式'
  })
}

function redoOne(q: Q) {
  redo.value = { ...redo.value, [q.id]: true }
}

function redoAll() {
  const r: Record<string, boolean> = {}
  for (const q of questions.value) if (records.value[q.id]) r[q.id] = true
  redo.value = r
}

function extractKeywords(q: Q): string[] {
  if (q.type === 'choice') {
    const opt = String(q.options?.[Number(q.answer)] ?? '')
    return opt
      .replace(/[（）()]/g, ' ')
      .split(/[\s,，、;；:：]+/)
      .filter((s) => s.length >= 2)
      .slice(0, 3)
  }
  return [String(q.answer)]
}

async function addToMemory(q: Q) {
  memMsg.value[q.id] = ''
  const correctText =
    q.type === 'choice' ? String(q.options?.[Number(q.answer)] ?? '') : String(q.answer)
  try {
    const r = await fetch(url('/api/memory'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        action: 'create',
        item: {
          kind: 'concept',
          phase: '12月 · LLM基础',
          topic: '错题沉淀',
          front: `[${props.date.slice(5)}] ${q.question}`,
          back: `正确答案：${correctText}${q.explanation ? '\n' + q.explanation : ''}`,
          keywords: extractKeywords(q),
          day: props.date,
        },
      }),
    })
    if (!r.ok) throw new Error()
    memMsg.value[q.id] = '✓ 已加入记忆'
  } catch {
    memMsg.value[q.id] = '加入失败：需 npm run dev 模式'
  }
}

async function createQuestion() {
  addMsg.value = ''
  const f = addForm.value
  if (!f.question.trim() || !f.answer.trim()) {
    addMsg.value = '题目和答案必填'
    return
  }
  let answer: any = f.answer.trim()
  let options: string[] | undefined
  if (f.type === 'choice') {
    options = f.options
      .split('\n')
      .map((s) => s.trim())
      .filter(Boolean)
    if (options.length < 2) {
      addMsg.value = '选择题至少 2 个选项（每行一个）'
      return
    }
    const idx = Number(f.answer) - 1
    if (!(idx >= 0 && idx < options.length)) {
      addMsg.value = '选择题答案请填选项序号（从 1 开始）'
      return
    }
    answer = idx
  }
  const q: any = { type: f.type, question: f.question.trim(), answer }
  if (options) q.options = options
  if (f.type === 'code') q.code = f.code
  if (f.accept.trim()) q.accept = f.accept.split(/[,，]/).map((s) => s.trim()).filter(Boolean)
  if (f.explanation.trim()) q.explanation = f.explanation.trim()
  try {
    const r = await fetch(url(`/api/practice?date=${props.date}`), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: q }),
    })
    if (!r.ok) throw new Error()
    addMsg.value = '✓ 已添加'
    addForm.value = { type: 'choice', question: '', options: '', answer: '', accept: '', code: '', explanation: '' }
    await load()
  } catch {
    addMsg.value = '添加失败：需在 npm run dev 模式下使用'
  }
}

const total = computed(() => questions.value.length)
const answered = computed(
  () => questions.value.filter((q) => answers.value[q.id] !== undefined && answers.value[q.id] !== '').length,
)
const recordedCount = computed(
  () => questions.value.filter((q) => records.value[q.id] && !redo.value[q.id]).length,
)
const correctCount = computed(
  () => questions.value.filter((q) => records.value[q.id] && !redo.value[q.id] && records.value[q.id].correct).length,
)
const hasUnlocked = computed(() => questions.value.some((q) => !isLocked(q)))
</script>

<template>
  <div class="practice-wrap">
    <div v-if="loaded" class="practice-add">
      <button class="ci-btn ghost sm" @click="showAdd = !showAdd">
        {{ showAdd ? '收起' : '+ 添加练习题' }}
      </button>
      <div v-if="showAdd" class="practice-add-form">
        <div class="form-row">
          <select v-model="addForm.type" class="form-input small">
            <option value="choice">单选</option>
            <option value="fill">填空</option>
            <option value="code">代码填空</option>
          </select>
          <input v-model="addForm.question" class="form-input" placeholder="题干（必填）" />
        </div>
        <textarea
          v-if="addForm.type === 'choice'"
          v-model="addForm.options"
          class="form-input"
          rows="4"
          placeholder="选项，每行一个（至少 2 个）"
        ></textarea>
        <textarea
          v-if="addForm.type === 'code'"
          v-model="addForm.code"
          class="form-input"
          rows="4"
          placeholder="代码片段，用 ____ 表示空格"
        ></textarea>
        <div class="form-row">
          <input
            v-model="addForm.answer"
            class="form-input"
            :placeholder="addForm.type === 'choice' ? '答案：选项序号（从 1 开始）' : '答案'"
          />
          <input
            v-if="addForm.type !== 'choice'"
            v-model="addForm.accept"
            class="form-input"
            placeholder="其他可接受写法，逗号分隔（可选）"
          />
        </div>
        <input v-model="addForm.explanation" class="form-input" placeholder="解析（可选）" />
        <div class="form-row">
          <button class="ci-btn sm" @click="createQuestion">保存题目</button>
          <span class="ci-msg">{{ addMsg }}</span>
          <span class="notes-empty" style="margin: 0 0 0 auto">批量生成：在对话里说 <code>/gen 练习 主题</code></span>
        </div>
      </div>
    </div>

    <div v-if="!loaded" class="notes-empty">加载中…</div>
    <div v-else-if="!total" class="notes-empty">今天还没有练习题（用 /today 生成日卡时会一并生成）。</div>
    <template v-else>
      <div class="practice-bar">
        <span>共 {{ total }} 题 · 已填 {{ answered }}</span>
        <span v-if="recordedCount">已提交 {{ recordedCount }} 题 · 答对 <b>{{ correctCount }}</b></span>
      </div>

      <div v-for="(q, i) in questions" :key="q.id" class="practice-item">
        <div class="pq-head">
          <span class="pq-no">Q{{ i + 1 }}</span>
          <span class="pq-tag">{{ q.type === 'choice' ? '选择' : q.type === 'code' ? '代码填空' : '填空' }}</span>
          <span
            v-if="records[q.id] && !redo[q.id]"
            class="pq-result"
            :class="records[q.id].correct ? 'ok' : 'bad'"
          >
            {{ records[q.id].correct ? '✓ 正确' : '✗ 错误' }}
          </span>
          <button v-if="isLocked(q)" class="note-del" @click="redoOne(q)">重做本题</button>
        </div>
        <div class="pq-q">{{ q.question }}</div>

        <div v-if="q.type === 'choice'" class="pq-options">
          <label
            v-for="(opt, idx) in q.options"
            :key="idx"
            class="pq-opt"
            :class="{ sel: answers[q.id] === idx }"
          >
            <input
              v-model="answers[q.id]"
              type="radio"
              :name="'q-' + q.id"
              :value="idx"
              :disabled="isLocked(q)"
            />
            <span>{{ opt }}</span>
          </label>
        </div>

        <div v-else-if="q.type === 'code'" class="pq-code">
          <pre><code>{{ q.code }}</code></pre>
          <input v-model="answers[q.id]" class="pq-input" placeholder="填入空格处的内容" :disabled="isLocked(q)" />
        </div>

        <div v-else class="pq-fill">
          <input v-model="answers[q.id]" class="pq-input" placeholder="输入答案" :disabled="isLocked(q)" />
        </div>

        <div v-if="records[q.id] && !redo[q.id] && q.explanation" class="pq-exp">解析：{{ q.explanation }}</div>
        <div v-if="records[q.id] && !redo[q.id] && !records[q.id].correct" class="pq-mem">
          <button class="ci-btn ghost sm" @click="addToMemory(q)">加入记忆</button>
          <span class="ci-msg">{{ memMsg[q.id] }}</span>
        </div>
      </div>

      <div class="practice-actions">
        <button v-if="hasUnlocked" class="ci-btn" :disabled="answered === 0" @click="submit">
          {{ recordedCount ? '提交新增/修改的答案' : '提交答案' }}
        </button>
        <button v-if="recordedCount" class="ci-btn ghost" @click="redoAll">全部重做</button>
        <span class="ci-msg">{{ saveMsg }}</span>
      </div>
    </template>
  </div>
</template>