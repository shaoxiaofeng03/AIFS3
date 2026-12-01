import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import Heatmap from './components/Heatmap.vue'
import Checkin from './components/Checkin.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('Heatmap', Heatmap)
    app.component('Checkin', Checkin)
  },
} satisfies Theme
