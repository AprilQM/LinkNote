import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'

import { useUser } from "@/stores/useUserStore"
import { useSocketStore } from "@/stores/useSocketStore"

import "bootstrap/dist/css/bootstrap.min.css"

import "@/assets/styles/main.css"

const app = createApp(App)


const pinia = createPinia()
app.use(pinia)

app.use(router)

const userStore = useUser()
userStore.restoreFromStorage()

// 连接 Socket.IO（由 useUserStore 的 restoreFromStorage 触发）
// 如果用户已登录，restoreFromStorage 会自动调用 socketStore.connect()

app.mount('#app')
