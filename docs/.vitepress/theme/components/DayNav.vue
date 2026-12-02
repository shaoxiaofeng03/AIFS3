<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useData } from 'vitepress'
import { url } from '../utils'

const days = ref<string[]>([])
const { page } = useData()

const current = computed(() =>
  (page.value.relativePath || '').replace(/^days\//, '').replace(/\.md$/, ''),
)

onMounted(async () => {
  try {
    days.value = await (await fetch(`/data/days.json?t=${Date.now()}`)).json()
  } catch {
    days.value = []
  }
})

const WD = '日一二三四五六'
function wd(s: string): string {
  const [y, m, d] = s.split('-').map(Number)
  return '周' + WD[new Date(y, m - 1, d).getDay()]
}

const recent = computed(() => [...days.value].sort().slice(-7))
</script>

<template>
  <div v-if="recent.length" class="day-nav">
    <span class="day-nav-label">最近任务：</span>
    <a
      v-for="d in recent"
      :key="d"
      class="day-chip"
      :class="{ active: d === current }"
      :href="url(`/days/${d}`)"
      >{{ d.slice(5) }} {{ wd(d) }}</a
    >
    <details class="day-jump">
      <summary class="day-chip">本页跳转 ▾</summary>
      <div class="day-jump-menu">
        <a href="#notes">笔记区</a>
        <a href="#quick-notes">随手记</a>
        <a :href="url(`/practice?date=${current}`)">今日练习 →</a>
        <a :href="url(`/memory?day=${current}`)">今日记忆 →</a>
        <a href="#checkin">今日打卡</a>
      </div>
    </details>
  </div>
</template>