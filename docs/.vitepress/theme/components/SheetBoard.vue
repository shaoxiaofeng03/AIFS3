<script setup lang="ts">
import { ref } from 'vue'

const mode = ref<'week' | 'topic'>('week')
</script>

<template>
  <div class="sheet-board">
    <div class="mem-mode" style="margin-bottom: 12px">
      <button :class="{ on: mode === 'week' }" @click="mode = 'week'">周速记</button>
      <button :class="{ on: mode === 'topic' }" @click="mode = 'topic'">专题速记</button>
    </div>
    <WeekSheet v-if="mode === 'week'" />
    <TopicSheet v-else />
  </div>
</template>