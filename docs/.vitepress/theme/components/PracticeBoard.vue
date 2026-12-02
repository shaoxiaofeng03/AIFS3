<script setup lang="ts">
import { onMounted, ref } from 'vue'

const date = ref('')

function today(): string {
  const d = new Date()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}

onMounted(() => {
  try {
    const d = new URLSearchParams(window.location.search).get('date')
    date.value = d && /^\d{4}-\d{2}-\d{2}$/.test(d) ? d : today()
  } catch {
    date.value = today()
  }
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
}
</script>

<template>
  <div v-if="date" class="practice-page">
    <div class="practice-head">
      <label>日期：</label>
      <input type="date" :value="date" class="form-input small" @change="onPick" />
      <a :href="`/days/${date}`">← 返回当天日卡</a>
    </div>
    <DayPractice :date="date" :key="date" />
  </div>
</template>