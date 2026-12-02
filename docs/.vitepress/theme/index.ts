import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import Heatmap from './components/Heatmap.vue'
import Checkin from './components/Checkin.vue'
import DayNav from './components/DayNav.vue'
import WeekDays from './components/WeekDays.vue'
import DayNotes from './components/DayNotes.vue'
import DayPractice from './components/DayPractice.vue'
import DayMemory from './components/DayMemory.vue'
import MemoryBoard from './components/MemoryBoard.vue'
import PracticeBoard from './components/PracticeBoard.vue'
import TodayBoard from './components/TodayBoard.vue'
import WeekSheet from './components/WeekSheet.vue'
import TopicSheet from './components/TopicSheet.vue'
import SheetBoard from './components/SheetBoard.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('Heatmap', Heatmap)
    app.component('Checkin', Checkin)
    app.component('DayNav', DayNav)
    app.component('WeekDays', WeekDays)
    app.component('DayNotes', DayNotes)
    app.component('DayPractice', DayPractice)
    app.component('DayMemory', DayMemory)
    app.component('MemoryBoard', MemoryBoard)
    app.component('PracticeBoard', PracticeBoard)
    app.component('TodayBoard', TodayBoard)
    app.component('WeekSheet', WeekSheet)
    app.component('TopicSheet', TopicSheet)
    app.component('SheetBoard', SheetBoard)
  },
} satisfies Theme
