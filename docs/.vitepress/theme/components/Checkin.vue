<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { url } from '../utils'

const props = defineProps<{ date?: string }>()

function today(): string {
  const d = new Date()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}

const date = props.date || today()
const minutes = ref(120)
const done = ref(true)
const note = ref('')
const msg = ref('')
const saved = ref(false)
const busy = ref(false)

onMounted(async () => {
  try {
    const r = await fetch(url('/api/checkin'))
    if (r.ok) {
      const all = await r.json()
      const rec = all[date]
      if (rec) {
        minutes.value = rec.minutes ?? 120
        done.value = rec.done ?? true
        note.value = rec.note ?? ''
        saved.value = true
      }
    }
  } catch {
    /* 静态构建模式下无 API，忽略 */
  }
})

async function submit() {
  busy.value = true
  msg.value = ''
  try {
    const r = await fetch(url('/api/checkin'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        date,
        minutes: Number(minutes.value),
        done: done.value,
        note: note.value,
      }),
    })
    if (!r.ok) throw new Error(await r.text())
    saved.value = true
    msg.value = '✓ 已写入本地 checkin.json'
    window.dispatchEvent(new Event('aifs-checkin'))
  } catch {
    msg.value = '打卡失败：请在 npm run dev 模式下使用（静态构建为只读展示）'
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="checkin-card">
    <div class="ci-head">
      <b>{{ date }}</b>
      <span v-if="saved" class="ci-saved">已打卡 ✓</span>
    </div>
    <div class="ci-row">
      <label>学习时长（分钟）</label>
      <input v-model.number="minutes" type="number" min="0" max="1440" step="15" />
    </div>
    <div class="ci-row">
      <label class="ci-check">
        <input v-model="done" type="checkbox" />
        完成今日核心任务
      </label>
    </div>
    <div class="ci-row">
      <label>一句话笔记</label>
      <input v-model="note" type="text" placeholder="今天最大的收获 / 卡点" />
    </div>
    <div class="ci-row">
      <button class="ci-btn" :disabled="busy" @click="submit">
        {{ saved ? '更新打卡' : '打卡' }}
      </button>
      <span class="ci-msg">{{ msg }}</span>
    </div>
  </div>
</template>
