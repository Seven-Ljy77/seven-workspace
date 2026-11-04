import { createApp } from 'vue'
import './style/main.css'

import App from './App.vue'
import router from './routers/router.ts'

createApp(App).use(router).mount('#app')
