<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useData } from 'vitepress'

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
      :href="`/days/${d}`"
      >{{ d.slice(5) }} {{ wd(d) }}</a
    >
  </div>
</template>