import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import Heatmap from './components/Heatmap.vue'
import Checkin from './components/Checkin.vue'
import DayNav from './components/DayNav.vue'
import WeekDays from './components/WeekDays.vue'
import DayNotes from './components/DayNotes.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('Heatmap', Heatmap)
    app.component('Checkin', Checkin)
    app.component('DayNav', DayNav)
    app.component('WeekDays', WeekDays)
    app.component('DayNotes', DayNotes)
  },
} satisfies Theme
