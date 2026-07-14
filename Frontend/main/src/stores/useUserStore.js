import { defineStore } from "pinia"
import { useRandomUtil } from "@/utils/randomUtil"
import { useNotice } from "./useNoticeStore"
import { useSocketStore } from "./useSocketStore"

const { generateUUID } = useRandomUtil()


export const useUser = defineStore("user", {
    state: () => ({
        id: -1,
        username: "",
        register_type: "",
        register_value: "",
        can_check_in: false,
        experience: 0,
        slogan: "",
        is_admin: false,
        is_ban: false,
        is_system: false,
        avatar: "/api/file/default_avatar",
        background: "/api/file/default_background",
        token: "",
        session_id: "",
        notification_settings: {
            matter: { show: true, duration: 0 },
            usual: { show: true, duration: 10 },
            ignore: { show: true, duration: 5 }
        },
        message_count: { notification: 0, chat: 0 }
    }),
    getters: {
        is_authenticated: (state) => !!state.token,
    },
    actions: {
        login(id, username, register_type, register_value, can_check_in, experience, slogan, is_admin, is_ban, is_system ,avatar ,background, token, notification_settings, message_count) {
            this.id = id
            this.username = username
            this.register_type = register_type
            this.register_value = register_value
            this.can_check_in = can_check_in
            this.experience = experience
            this.slogan = slogan
            this.is_admin = is_admin
            this.is_ban = is_ban
            this.is_system = is_system
            this.avatar = avatar
            this.background = background
            this.token = token
            this.session_id = generateUUID()
            this.notification_settings = notification_settings || {
                matter: { show: true, duration: 0 },
                usual: { show: true, duration: 10 },
                ignore: { show: true, duration: 5 }
            },
            this.message_count = typeof message_count === 'object' ? message_count : { notification: message_count, chat: 0 }

            localStorage.setItem("user", JSON.stringify({
                id, username, register_type, register_value, can_check_in, experience, slogan, is_admin, is_ban, is_system, avatar, background, token, notification_settings: this.notification_settings, message_count: this.message_count
            }))

            // 延迟连接 Socket.IO，确保 token 已经设置好
            setTimeout(() => {
                const socketStore = useSocketStore()
                socketStore.connect()
            }, 100)
        },
        logout() {
            this.id = -1
            this.username = ""
            this.register_type = ""
            this.register_value = ""
            this.can_check_in = false
            this.experience = 0
            this.slogan = ""
            this.is_admin = false
            this.is_ban = false
            this.is_system = false
            this.avatar = "/api/file/default_avatar"
            this.background = "/api/file/default_background"
            this.token = ""
            this.session_id = ""
            this.notification_settings = {
                matter: { show: true, duration: 0 },
                usual: { show: true, duration: 10 },
                ignore: { show: true, duration: 5 }
            },
            this.message_count = { notification: 0, chat: 0 }
            
            localStorage.removeItem("user")

            // 登出时断开 Socket.IO 连接
            const socketStore = useSocketStore()
            socketStore.disconnect()
            
            // 同时清理通知 Store
            const noticeStore = useNotice()
            noticeStore.disconnect()
        },

        restoreFromStorage() {
            const saved = localStorage.getItem("user")
            if (saved) {
                const user = JSON.parse(saved)
                this.id = user.id
                this.username = user.username
                this.register_type = user.register_type
                this.register_value = user.register_value
                this.can_check_in = user.can_check_in
                this.experience = user.experience
                this.slogan = user.slogan
                this.is_admin = user.is_admin
                this.is_ban = user.is_ban
                this.is_system = user.is_system
                this.avatar = user.avatar
                this.background = user.background
                this.token = user.token
                this.notification_settings = user.notification_settings || {
                    matter: { show: true, duration: 0 },
                    usual: { show: true, duration: 10 },
                    ignore: { show: true, duration: 5 }
                },
                this.message_count = typeof user.message_count === 'object' ? user.message_count : { notification: user.message_count || 0, chat: 0 }

                // 从存储恢复后延迟连接 Socket.IO
                setTimeout(() => {
                    const socketStore = useSocketStore()
                    socketStore.connect()
                }, 100)
            }
        }
    }
})
