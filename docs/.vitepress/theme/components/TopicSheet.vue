<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

type Point = { front: string; back: string }
type Section = { title: string; points: Point[] }
type Demo = { title: string; code: string; note?: string }
type Topic = {
  slug: string
  title: string
  intro: string
  sections: Section[]
  demos: Demo[]
  pitfalls: string[]
  interviews: string[]
}
type TopicIndex = { slug: string; title: string }

const index = ref<TopicIndex[]>([])
const topic = ref<Topic | null>(null)
const slug = ref('')

async function loadIndex() {
  try {
    index.value = await (await fetch(`/data/topics/index.json?t=${Date.now()}`)).json()
    if (!slug.value && index.value.length) slug.value = index.value[0].slug
  } catch {
    index.value = []
  }
  await loadTopic()
}

async function loadTopic() {
  if (!slug.value) return
  try {
    topic.value = await (await fetch(`/data/topics/${slug.value}.json?t=${Date.now()}`)).json()
  } catch {
    topic.value = null
  }
}

onMounted(loadIndex)

function onPick() {
  loadTopic()
}

const totalPoints = computed(() => (topic.value ? topic.value.sections.reduce((s, x) => s + x.points.length, 0) : 0))
</script>

<template>
  <div class="ts-wrap">
    <div class="cs-head">
      <label>专题：</label>
      <select v-model="slug" class="form-input small" @change="onPick">
        <option v-for="t in index" :key="t.slug" :value="t.slug">{{ t.title }}</option>
      </select>
      <span v-if="topic" class="cs-stats">{{ totalPoints }} 个知识点 · {{ topic.demos.length }} 个代码 demo</span>
    </div>

    <div v-if="!topic" class="notes-empty">专题内容加载中…（若为空，重启 npm run dev 生成索引）</div>
    <template v-else>
      <p class="ts-intro">{{ topic.intro }}</p>

      <section v-for="s in topic.sections" :key="s.title">
        <h2 class="cs-section">{{ s.title }}</h2>
        <div class="cs-list">
          <div v-for="(p, i) in s.points" :key="i" class="cs-row">
            <div class="cs-body">
              <div class="cs-front">{{ p.front }}</div>
              <div class="cs-back">{{ p.back }}</div>
            </div>
          </div>
        </div>
      </section>

      <h2 class="cs-section">代码 demo（可直接复制使用）</h2>
      <div v-for="d in topic.demos" :key="d.title" class="cs-code">
        <div class="cs-code-title">{{ d.title }}</div>
        <pre><code>{{ d.code }}</code></pre>
        <div v-if="d.note" class="ts-note">{{ d.note }}</div>
      </div>

      <h2 class="cs-section">易错点</h2>
      <ul class="ts-list">
        <li v-for="(p, i) in topic.pitfalls" :key="i">{{ p }}</li>
      </ul>

      <h2 class="cs-section">面试高频题</h2>
      <ol class="ts-list">
        <li v-for="(q, i) in topic.interviews" :key="i">{{ q }}</li>
      </ol>
    </template>
  </div>
</template>