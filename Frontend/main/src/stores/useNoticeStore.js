import { defineStore } from 'pinia'
import { useUser } from './useUserStore'

export const useNotice = defineStore('notice', {
    state: () => ({
        // 通知弹窗相关
        taskList: [],
        nextId: 1,
        settings: {
            matter: { show: true, duration: 0 },
            usual: { show: true, duration: 10 },
            ignore: { show: true, duration: 5 }
        },
        // 通知列表
        notifications: [],
        unreadCount: 0,
        // 连接状态（从 Socket.IO 获取）
        isConnected: false
    }),
    actions: {
        // ==================== 通知弹窗功能 ====================
        
        // matter usual ignore
        addTask(type, text, command = null) {
            // 检查该类型消息是否显示
            if (!this.settings[type]?.show) {
                return
            }
            
            this.taskList.push({
                id: this.nextId++,
                type: type,
                text: text,
                command: command
            })
        },
        
        clearTask() {
            this.taskList = []
        },
        
        updateSettings(settings) {
            this.settings = settings
        },

        // ==================== 通知管理功能 ====================

        /**
         * 初始化事件监听
         */
        initEventListeners() {
            // 监听通知接收事件
            window.addEventListener('notification-received', this.handleNotificationReceived.bind(this))
            
            // 监听通知已读事件
            window.addEventListener('notification-read', this.handleNotificationRead.bind(this))
            
            // 监听所有通知已读事件
            window.addEventListener('all-notifications-read', this.handleAllNotificationsRead.bind(this))
        },

        /**
         * 处理收到的新通知
         */
        handleNotificationReceived(event) {
            const notification = event.detail
            console.log("[Notice] 收到新通知:", notification)
            
            this.notifications.unshift(notification)
            
            if (!notification.is_read) {
                this.unreadCount++
                
                // 根据优先级确定弹窗类型
                let taskType = 'usual'
                if (notification.priority === 2) {
                    taskType = 'matter'
                } else if (notification.priority === 0) {
                    taskType = 'ignore'
                }
                
                // 只有不在 /chat 页面时才显示通知弹窗
                if (window.location.pathname !== '/chat') {
                    this.addTask(taskType, notification.title, {
                        type: 'open_notifications'
                    })
                }
            }
        },

        /**
         * 处理通知已读事件
         */
        handleNotificationRead(event) {
            const data = event.detail
            const notification = this.notifications.find(n => n.id === data.notification_id)
            if (notification) {
                const wasUnread = !notification.is_read
                notification.is_read = true
                if (wasUnread) {
                    this.unreadCount = Math.max(0, this.unreadCount - 1)
                }
            }
        },

        /**
         * 处理所有通知已读事件
         */
        handleAllNotificationsRead() {
            this.notifications.forEach(n => n.is_read = true)
            this.unreadCount = 0
        },

        /**
         * 获取通知列表
         */
        async fetchNotifications() {
            const userStore = useUser()
            try {
                console.log("[Notice] 获取通知列表...")
                const response = await fetch("/api/notification/list?limit=20", {
                    headers: {
                        "Authorization": `Bearer ${userStore.token}`
                    }
                })
                const result = await response.json()
                console.log("[Notice] 通知列表响应:", result)
                if (result.message === "success" && result.data) {
                    this.notifications = result.data.notifications || []
                    this.unreadCount = result.data.unread_count || 0
                    console.log("[Notice] 加载通知:", this.notifications.length, "条，未读:", this.unreadCount)
                }
            } catch (error) {
                console.error("[Notice] 获取通知失败:", error)
            }
        },

        /**
         * 标记通知为已读（通过 Socket.IO）
         */
        markAsRead(notificationId) {
            // 先在本地更新
            const notification = this.notifications.find(n => n.id === notificationId)
            if (notification && !notification.is_read) {
                notification.is_read = true
                this.unreadCount = Math.max(0, this.unreadCount - 1)
            }

            // 通过 Socket.IO 发送
            import('./useSocketStore.js').then(module => {
                const socketStore = module.useSocketStore()
                socketStore.markNotificationRead(notificationId)
            })
        },

        /**
         * 标记所有通知为已读（通过 Socket.IO）
         */
        markAllAsRead() {
            // 先在本地更新
            this.notifications.forEach(n => n.is_read = true)
            this.unreadCount = 0

            // 通过 Socket.IO 发送
            import('./useSocketStore.js').then(module => {
                const socketStore = module.useSocketStore()
                socketStore.markAllNotificationsRead()
            })
        },

        /**
         * 设置连接状态（由 Socket.IO 更新）
         */
        setConnected(connected) {
            this.isConnected = connected
        },

        /**
         * 断开连接（清理）
         */
        disconnect() {
            // 移除事件监听
            window.removeEventListener('notification-received', this.handleNotificationReceived.bind(this))
            window.removeEventListener('notification-read', this.handleNotificationRead.bind(this))
            window.removeEventListener('all-notifications-read', this.handleAllNotificationsRead.bind(this))
            
            this.notifications = []
            this.unreadCount = 0
            this.isConnected = false
        }
    }
})
