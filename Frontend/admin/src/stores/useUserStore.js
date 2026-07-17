import { defineStore } from "pinia"
import { useRandomUtil } from "@/utils/randomUtil"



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
        is_system:false,
        is_ban: false,
        avatar: "/api/file/default_avatar",
        background: "/api/file/default_background",
        token: "",
        session_id: "",
        notification_settings: {
            matter: { show: true, duration: 0 },
            usual: { show: true, duration: 10 },
            ignore: { show: true, duration: 5 }
        }
    }),
    getters: {
        is_authenticated: (state) => !!state.token,
    },
    actions: {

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
                this.is_system = user.is_system
                this.is_ban = user.is_ban
                this.avatar = user.avatar
                this.background = user.background
                this.token = user.token
                this.notification_settings = user.notification_settings || {
                    matter: { show: true, duration: 0 },
                    usual: { show: true, duration: 10 },
                    ignore: { show: true, duration: 5 }
                }
            }
        }
    }
})