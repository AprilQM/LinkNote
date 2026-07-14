import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import "@/assets/styles/main.css"
import VxeUIBase from 'vxe-pc-ui'
import 'vxe-pc-ui/es/style.css'
import VxeUITable from 'vxe-table'
import 'vxe-table/es/style.css'
import { useUser } from "@/stores/useUserStore"


const app = createApp(App)
app.use(VxeUIBase)
app.use(VxeUITable)
const pinia = createPinia()
app.use(pinia)
app.use(router)
const userStore = useUser()
userStore.restoreFromStorage()
app.mount('#app')
