<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { fetchJSON } from '../utils'

const props = defineProps<{ date: string }>()

type Item = { id: string; kind: string; front: string; day?: string }
type Progress = Record<string, { status: string }>

const items = ref<Item[]>([])
const progress = ref<Progress>({})

onMounted(async () => {
  let j = await fetchJSON<any>('/api/memory')
  if (!j) {
    const all = await fetchJSON<Item[]>(`/data/memory/items.json?t=${Date.now()}`)
    j = { items: all || [], progress: {} }
  }
  items.value = (j.items || []).filter((i: Item) => i.day === props.date)
  progress.value = j.progress || {}
})

const count = computed(() => items.value.length)

function statusOf(i: Item): string {
  const s = progress.value[i.id]?.status
  return s === 'known' ? '掌握' : s === 'fuzzy' ? '模糊' : '陌生'
}
</script>

<template>
  <div v-if="count" class="day-mem">
    <div class="day-mem-head">
      今日记忆清单（{{ count }} 条）· 去记忆页背诵 →
      <a :href="`/memory?day=${date}`" class="day-mem-link">打开</a>
    </div>
    <ul class="day-mem-list">
      <li v-for="i in items" :key="i.id">
        <span class="day-mem-kind">{{ i.kind === 'concept' ? '概念' : i.kind === 'command' ? '命令' : '代码' }}</span>
        {{ i.front }}
        <span class="day-mem-st">{{ statusOf(i) }}</span>
      </li>
    </ul>
  </div>
</template>