import { defineStore } from 'pinia'
import { useUser } from './useUserStore'
import { io } from 'socket.io-client'

export const useSocketStore = defineStore('socket', {
    state: () => ({
        socket: null,
        isConnected: false,
        currentChatId: null,  // 当前所在的聊天房间
        reconnectAttempts: 0,
        maxReconnectAttempts: 10
    }),
    
    getters: {
        connectionStatus: (state) => state.isConnected ? 'connected' : 'disconnected'
    },
    
    actions: {
        /**
         * 连接 Socket.IO
         */
        connect() {
            const userStore = useUser()
            if (!userStore.token) {
                console.error("[Socket.IO] 用户未登录，无法连接")
                return
            }

            // 如果已经连接，先断开
            if (this.socket) {
                this.socket.disconnect()
                this.socket = null
            }

            // 获取连接 URL
            const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:'
            const host = window.location.host
            const socketUrl = `${protocol}//${host}`

            console.log("[Socket.IO] 正在连接...", socketUrl)

            this.socket = io(socketUrl, {
                path: '/socket.io',
                auth: {
                    token: `Bearer ${userStore.token}`
                },
                transports: ['polling', 'websocket'],  // 先用 polling，再升级 websocket
                reconnection: true,
                reconnectionAttempts: this.maxReconnectAttempts,
                reconnectionDelay: 1000,
                reconnectionDelayMax: 5000,
                upgrade: true,
                rememberUpgrade: true,
                forceNew: true
            })

            this.setupEventListeners()
        },

        /**
         * 设置事件监听器
         */
        setupEventListeners() {
            if (!this.socket) return

            // 连接成功
            this.socket.on('connect', () => {
                console.log("[Socket.IO] 已连接")
                this.isConnected = true
                this.reconnectAttempts = 0
            })

            // 连接确认（服务端发送）
            this.socket.on('connected', (data) => {
                console.log("[Socket.IO] 连接确认:", data)
            })

            // 未读计数推送
            this.socket.on('unread_count', (data) => {
                console.log("[Socket.IO] 收到未读计数:", data)
                const userStore = useUser()
                if (userStore.message_count) {
                    userStore.message_count.notification = data.notification || 0
                    userStore.message_count.chat = data.chat || 0
                }
            })

            // 未读计数更新
            this.socket.on('unread_count_update', (data) => {
                console.log("[Socket.IO] 未读计数更新:", data)
                const userStore = useUser()
                if (userStore.message_count) {
                    if (data.notification !== undefined) {
                        userStore.message_count.notification = data.notification
                    }
                    if (data.chat !== undefined) {
                        userStore.message_count.chat = data.chat
                    }
                }
            })

            // 收到聊天消息
            this.socket.on('chat_message', (data) => {
                console.log("[Socket.IO] 收到聊天消息:", data)
                this.handleChatMessage(data)
            })

            // 收到通知
            this.socket.on('notification', (data) => {
                console.log("[Socket.IO] 收到通知:", data)
                this.handleNotification(data)
            })

            // 通知已读
            this.socket.on('notification_read', (data) => {
                console.log("[Socket.IO] 通知已读:", data)
                window.dispatchEvent(new CustomEvent('notification-read', { detail: data }))
            })

            // 所有通知已读
            this.socket.on('all_notifications_read', (data) => {
                console.log("[Socket.IO] 所有通知已读:", data)
                window.dispatchEvent(new CustomEvent('all-notifications-read', { detail: data }))
            })

            // 加入聊天房间成功
            this.socket.on('join_chat', (data) => {
                console.log("[Socket.IO] 加入聊天房间:", data)
            })

            // 离开聊天房间成功
            this.socket.on('leave_chat', (data) => {
                console.log("[Socket.IO] 离开聊天房间:", data)
            })

            // 连接错误
            this.socket.on('connect_error', (error) => {
                console.error("[Socket.IO] 连接错误:", error)
                this.isConnected = false
                this.reconnectAttempts++
            })

            // 断开连接
            this.socket.on('disconnect', (reason) => {
                console.log("[Socket.IO] 断开连接:", reason)
                this.isConnected = false
            })

            // 重连失败
            this.socket.on('reconnect_failed', () => {
                console.error("[Socket.IO] 重连失败")
            })
        },

        /**
         * 处理聊天消息
         */
        handleChatMessage(data) {
            const userStore = useUser()
            const isSelf = data.sender_id === userStore.id

            // 如果不是自己发的消息，增加未读计数
            if (!isSelf && data.chat_id !== this.currentChatId) {
                if (userStore.message_count && typeof userStore.message_count === 'object') {
                    userStore.message_count.chat++
                }
            }

            // 触发自定义事件，通知其他组件
            window.dispatchEvent(new CustomEvent('chat-message-received', {
                detail: data
            }))
        },

        /**
         * 处理通知
         */
        handleNotification(notification) {
            // 忽略聊天相关的通知
            const chatKeywords = ['聊天', '消息', 'message', 'chat']
            const isChatNotification = chatKeywords.some(keyword => 
                notification.title.toLowerCase().includes(keyword.toLowerCase()) ||
                (notification.content && notification.content.toLowerCase().includes(keyword.toLowerCase()))
            )

            if (isChatNotification) {
                console.log("[Socket.IO] 忽略聊天相关通知:", notification.title)
                return
            }

            // 更新未读计数
            const userStore = useUser()
            if (!notification.is_read) {
                if (userStore.message_count && typeof userStore.message_count === 'object') {
                    userStore.message_count.notification++
                }
            }

            // 触发自定义事件，通知其他组件
            window.dispatchEvent(new CustomEvent('notification-received', {
                detail: notification
            }))

            // 显示通知弹窗（不在 /chat 页面时）
            if (window.location.pathname !== '/chat') {
                // 根据优先级确定弹窗类型
                let taskType = 'usual'
                if (notification.priority === 2) {
                    taskType = 'matter'
                } else if (notification.priority === 0) {
                    taskType = 'ignore'
                }

                // 导入 useNotice 来显示弹窗
                import('./useNoticeStore.js').then(module => {
                    const noticeStore = module.useNotice()
                    noticeStore.addTask(taskType, notification.title, {
                        type: 'open_notifications'
                    })
                })
            }
        },

        /**
         * 加入聊天房间
         */
        joinChat(chatId) {
            if (!this.socket || !this.isConnected) {
                console.warn("[Socket.IO] 未连接，无法加入聊天房间")
                return
            }
            
            // 如果已经在其他聊天房间，先离开
            if (this.currentChatId && this.currentChatId !== chatId) {
                this.leaveChat(this.currentChatId)
            }

            this.socket.emit('join_chat', { chat_id: chatId })
            this.currentChatId = chatId
            console.log("[Socket.IO] 加入聊天房间:", chatId)
        },

        /**
         * 离开聊天房间
         */
        leaveChat(chatId) {
            if (!this.socket || !this.isConnected) {
                return
            }

            this.socket.emit('leave_chat', { chat_id: chatId })
            if (this.currentChatId === chatId) {
                this.currentChatId = null
            }
            console.log("[Socket.IO] 离开聊天房间:", chatId)
        },

        /**
         * 发送聊天消息（通过 Socket.IO）
         */
        sendChatMessage(chatId, content) {
            if (!this.socket || !this.isConnected) {
                console.warn("[Socket.IO] 未连接，无法发送消息")
                return false
            }

            this.socket.emit('chat_message', {
                chat_id: chatId,
                content: content
            })
            return true
        },

        /**
         * 标记通知为已读
         */
        markNotificationRead(notificationId) {
            if (!this.socket || !this.isConnected) {
                console.warn("[Socket.IO] 未连接，无法标记已读")
                return
            }

            this.socket.emit('mark_notification_read', {
                notification_id: notificationId
            })
        },

        /**
         * 标记所有通知为已读
         */
        markAllNotificationsRead() {
            if (!this.socket || !this.isConnected) {
                console.warn("[Socket.IO] 未连接，无法标记已读")
                return
            }

            this.socket.emit('mark_all_notifications_read', {})
        },

        /**
         * 断开连接
         */
        disconnect() {
            if (this.socket) {
                this.socket.disconnect()
                this.socket = null
            }
            this.isConnected = false
            this.currentChatId = null
            this.reconnectAttempts = 0
            console.log("[Socket.IO] 已断开连接")
        }
    }
})
