import { useUser } from '@/stores/useUserStore'

export function useChatUtil() {
    const user = useUser()

    // 获取聊天会话列表
    const getChatList = () => {
        return new Promise((resolve, reject) => {
            fetch('/api/chat/session/list', {
                headers: {
                    'Authorization': `Bearer ${user.token}`
                }
            })
            .then(response => response.json())
            .then(data => resolve(data))
            .catch(error => reject(error))
        })
    }

    // 获取会话成员
    const getChatMembers = (chatId) => {
        return new Promise((resolve, reject) => {
            fetch(`/api/chat/${chatId}/members`, {
                headers: {
                    'Authorization': `Bearer ${user.token}`
                }
            })
            .then(response => response.json())
            .then(data => resolve(data))
            .catch(error => reject(error))
        })
    }

    // 获取聊天消息
    const getChatMessages = (chatId, skip = 0, limit = 50) => {
        return new Promise((resolve, reject) => {
            fetch(`/api/chat/${chatId}/messages?skip=${skip}&limit=${limit}`, {
                headers: {
                    'Authorization': `Bearer ${user.token}`
                }
            })
            .then(response => response.json())
            .then(data => resolve(data))
            .catch(error => reject(error))
        })
    }

    // 更新用户设置（静音/置顶）
    const updateUserSettings = (chatId, settings) => {
        return new Promise((resolve, reject) => {
            fetch(`/api/chat/${chatId}/settings`, {
                method: 'PUT',
                headers: {
                    'Authorization': `Bearer ${user.token}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(settings)
            })
            .then(response => response.json())
            .then(data => resolve(data))
            .catch(error => reject(error))
        })
    }

    // 更新成员角色
    const updateMemberRole = (chatId, userId, role) => {
        return new Promise((resolve, reject) => {
            fetch(`/api/chat/${chatId}/members/${userId}/role`, {
                method: 'PUT',
                headers: {
                    'Authorization': `Bearer ${user.token}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ role })
            })
            .then(response => response.json())
            .then(data => resolve(data))
            .catch(error => reject(error))
        })
    }

    // 获取好友请求列表
    const getFriendRequests = () => {
        return new Promise((resolve, reject) => {
            fetch('/api/chat/friend-requests', {
                headers: {
                    'Authorization': `Bearer ${user.token}`
                }
            })
            .then(response => response.json())
            .then(data => resolve(data))
            .catch(error => reject(error))
        })
    }

    // 接受好友请求
    const acceptFriendRequest = (requestId) => {
        return new Promise((resolve, reject) => {
            fetch(`/api/chat/friend-requests/${requestId}/accept`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${user.token}`,
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => resolve(data))
            .catch(error => reject(error))
        })
    }

    // 拒绝好友请求
    const rejectFriendRequest = (requestId) => {
        return new Promise((resolve, reject) => {
            fetch(`/api/chat/friend-requests/${requestId}/reject`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${user.token}`,
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => resolve(data))
            .catch(error => reject(error))
        })
    }

    // 删除好友/退出群聊
    const leaveChatOrDeleteFriend = (chatId) => {
        return new Promise((resolve, reject) => {
            fetch(`/api/chat/${chatId}`, {
                method: 'DELETE',
                headers: {
                    'Authorization': `Bearer ${user.token}`
                }
            })
            .then(response => response.json())
            .then(data => resolve(data))
            .catch(error => reject(error))
        })
    }

    // WebSocket连接管理
    let ws = null
    let reconnectTimer = null
    let messageCallback = null

    // 连接WebSocket
    const connectWebSocket = (chatId, onMessage) => {
        if (ws) {
            ws.close()
        }

        messageCallback = onMessage

        const wsUrl = `ws://localhost:8000/api/chat/ws/${chatId}?token=${user.token}`
        ws = new WebSocket(wsUrl)

        ws.onopen = () => {
            console.log('WebSocket连接成功')
        }

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data)
            if (messageCallback) {
                messageCallback(data)
            }
        }

        ws.onerror = (error) => {
            console.error('WebSocket错误:', error)
        }

        ws.onclose = () => {
            console.log('WebSocket连接关闭')
            // 自动重连
            if (reconnectTimer) {
                clearTimeout(reconnectTimer)
            }
            reconnectTimer = setTimeout(() => {
                console.log('尝试重新连接WebSocket...')
                connectWebSocket(chatId, onMessage)
            }, 3000)
        }
    }

    // 发送消息
    const sendMessage = (chatId, content) => {
        if (ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({
                type: 'text',
                content: content
            }))
        } else {
            console.error('WebSocket未连接')
        }
    }

    // 断开WebSocket连接
    const disconnectWebSocket = () => {
        if (ws) {
            ws.close()
            ws = null
        }
        if (reconnectTimer) {
            clearTimeout(reconnectTimer)
            reconnectTimer = null
        }
    }

    return {
        getChatList,
        getChatMembers,
        getChatMessages,
        updateUserSettings,
        updateMemberRole,
        getFriendRequests,
        acceptFriendRequest,
        rejectFriendRequest,
        leaveChatOrDeleteFriend,
        connectWebSocket,
        sendMessage,
        disconnectWebSocket
    }
}