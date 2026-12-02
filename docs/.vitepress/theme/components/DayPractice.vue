<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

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
const results = ref<Record<string, { correct: boolean } | null>>({})
const submitted = ref(false)
const loaded = ref(false)

async function load() {
  try {
    const r = await fetch(`/api/practice?date=${props.date}`)
    const j = await r.json()
    questions.value = j.questions || []
    records.value = j.records || {}
    for (const q of questions.value) {
      const rec = records.value[q.id]
      if (rec) {
        answers.value[q.id] = rec.value
        results.value[q.id] = { correct: !!rec.correct }
      }
    }
    submitted.value = Object.keys(records.value).length > 0
  } catch {
    questions.value = []
  }
  loaded.value = true
}
onMounted(load)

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
    const correct = grade(q)
    results.value[q.id] = { correct }
    recs[q.id] = {
      value: answers.value[q.id] ?? '',
      correct,
      submittedAt: new Date().toISOString(),
    }
  }
  submitted.value = true
  fetch(`/api/practice?date=${props.date}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ records: recs }),
  }).catch(() => {})
}

function retry() {
  submitted.value = false
  results.value = {}
}

const total = computed(() => questions.value.length)
const answered = computed(
  () => questions.value.filter((q) => answers.value[q.id] !== undefined && answers.value[q.id] !== '').length,
)
const correctCount = computed(
  () => questions.value.filter((q) => results.value[q.id]?.correct).length,
)
</script>

<template>
  <div class="practice-wrap">
    <div v-if="!loaded" class="notes-empty">加载中…</div>
    <div v-else-if="!total" class="notes-empty">今天还没有练习题（用 /today 生成日卡时会一并生成）。</div>
    <template v-else>
      <div class="practice-bar">
        <span>共 {{ total }} 题 · 已填 {{ answered }}</span>
        <span v-if="submitted">得分 <b>{{ correctCount }}/{{ total }}</b></span>
      </div>

      <div v-for="(q, i) in questions" :key="q.id" class="practice-item">
        <div class="pq-head">
          <span class="pq-no">Q{{ i + 1 }}</span>
          <span class="pq-tag">{{ q.type === 'choice' ? '选择' : q.type === 'code' ? '代码填空' : '填空' }}</span>
          <span v-if="submitted && results[q.id]" class="pq-result" :class="results[q.id]?.correct ? 'ok' : 'bad'">
            {{ results[q.id]?.correct ? '✓ 正确' : '✗ 错误' }}
          </span>
        </div>
        <div class="pq-q">{{ q.question }}</div>

        <div v-if="q.type === 'choice'" class="pq-options">
          <label v-for="(opt, idx) in q.options" :key="idx" class="pq-opt" :class="{ sel: answers[q.id] === idx }">
            <input v-model="answers[q.id]" type="radio" :value="idx" :disabled="submitted" />
            <span>{{ opt }}</span>
          </label>
        </div>

        <div v-else-if="q.type === 'code'" class="pq-code">
          <pre><code>{{ q.code }}</code></pre>
          <input v-model="answers[q.id]" class="pq-input" placeholder="填入空格处的内容" :disabled="submitted" />
        </div>

        <div v-else class="pq-fill">
          <input v-model="answers[q.id]" class="pq-input" placeholder="输入答案" :disabled="submitted" />
        </div>

        <div v-if="submitted && q.explanation" class="pq-exp">解析：{{ q.explanation }}</div>
      </div>

      <div class="practice-actions">
        <button v-if="!submitted" class="ci-btn" :disabled="answered === 0" @click="submit">提交答案</button>
        <button v-else class="ci-btn ghost" @click="retry">重新作答</button>
        <span class="ci-msg" v-if="submitted">已保存到本地 practice 文件</span>
      </div>
    </template>
  </div>
</template>