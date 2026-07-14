import { useUrlUtil } from '@/utils/urlUtil'
import { useUser } from "@/stores/useUserStore"

export function useUserUtil(route, router) { 

    const { jumpToPage, apiAjax } = useUrlUtil(route, router)

    const updateUser = () => {
        apiAjax(
            "get",
            "/api/user/me",
            {},
            (res) => { 
                const user = useUser()
                
                for (let key in res.data) {
                    user[key] = res.data[key]
                }

                const saved = localStorage.getItem("user")
                const saved_user = JSON.parse(saved)
                const token = saved_user.token

                const messageCount = typeof res.data.message_count === 'object'
                    ? res.data.message_count
                    : { notification: res.data.message_count || 0, chat: 0 }

                localStorage.setItem("user", JSON.stringify({
                    id: res.data.id,
                    username: res.data.username,
                    register_type: res.data.register_type,
                    register_value: res.data.register_value,
                    can_check_in: res.data.can_check_in,
                    experience: res.data.experience,
                    slogan: res.data.slogan,
                    avatar: res.data.avatar,
                    background: res.data.background,
                    is_admin: res.data.is_admin,
                    is_ban: res.data.is_ban,
                    is_system: res.data.is_system,
                    token: token,
                    notification_settings: res.data.notification_settings,
                    message_count: messageCount
                }))
            },
            (err) => { 
                console.error(err)
            }
        )

    }

    return {
        updateUser
    }
}