<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { url } from '../utils'

const props = defineProps<{ start: string; count?: number }>()

const days = ref<string[]>([])
onMounted(async () => {
  try {
    days.value = await (await fetch(`/data/days.json?t=${Date.now()}`)).json()
  } catch {
    days.value = []
  }
})

const WD = '日一二三四五六'

const list = computed(() => {
  const out: { date: string; wd: string; exists: boolean }[] = []
  const [y, m, d] = props.start.split('-').map(Number)
  for (let i = 0; i < (props.count ?? 7); i++) {
    const dt = new Date(y, m - 1, d + i)
    const ds = `${dt.getFullYear()}-${String(dt.getMonth() + 1).padStart(2, '0')}-${String(dt.getDate()).padStart(2, '0')}`
    out.push({
      date: ds,
      wd: '周' + WD[dt.getDay()],
      exists: days.value.includes(ds),
    })
  }
  return out
})
</script>

<template>
  <div class="day-nav">
    <span class="day-nav-label">每日任务：</span>
    <template v-for="d in list" :key="d.date">
      <a v-if="d.exists" class="day-chip" :href="url(`/days/${d.date}`)">{{ d.date.slice(5) }} {{ d.wd }}</a>
      <span v-else class="day-chip pending" :title="'当日用 /today 生成'">{{ d.date.slice(5) }} {{ d.wd }}</span>
    </template>
  </div>
</template>