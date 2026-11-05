import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
import route from './routers/main.ts'

createApp(App).use(route).mount('#app')
