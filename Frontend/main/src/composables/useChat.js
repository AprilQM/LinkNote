import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUrlUtil } from '@/utils/urlUtil'
import { useTip } from '@/stores/useTipStore'

export function useChat() {
    const route = useRoute()
    const router = useRouter()
    const { jumpToPage, apiAjax } = useUrlUtil(route, router)
    const tip = useTip()

    // 会话列表
    const sessionList = ref([])
    const loadingSessionList = ref(false)
    const searchQuery = ref('')

    // 当前会话
    const currentSessionInfo = ref(null)
    const currentMessageList = ref([])

    // 通知
    const notificationList = ref([])
    const unreadNotificationCount = computed(() => {
        return notificationList.value.filter(n => !n.isRead).length
    })

    // 好友请求
    const friendRequests = ref([])
    const loadingFriendList = ref(false)

    // 搜索用户
    const searchKeyword = ref('')
    const searchResults = ref([])
    const loadingSearchResults = ref(false)
    const hasSearched = ref(false)

    // UI状态
    const isMobileChatOpen = ref(false)
    const showSearchInterface = ref(false)
    const showFriendRequests = ref(false)
    const showReminders = ref(false)
    const showChatSettings = ref(false)

    // 过滤后的会话列表
    const filteredSessionList = computed(() => {
        let list = [...sessionList.value]
        
        // 先按置顶排序
        list.sort((a, b) => {
            if (a.isSetTop && !b.isSetTop) return -1
            if (!a.isSetTop && b.isSetTop) return 1
            return 0
        })
        
        // 按搜索关键词过滤
        if (searchQuery.value.trim()) {
            const query = searchQuery.value.toLowerCase()
            list = list.filter(session => 
                session.name.toLowerCase().includes(query) ||
                session.lastMessage.toLowerCase().includes(query)
            )
        }
        
        return list
    })

    // 加载会话列表
    function loadSessionList() {
        loadingSessionList.value = true
        apiAjax(
            'GET',
            '/api/chat/session/list',
            {},
            (response) => {
                const sessions = response.data.lists || []
                sessionList.value = sessions.map(session => ({
                    sessionId: session.sessionId,
                    avatar: session.avatar,
                    name: session.name,
                    lastMessage: session.lastMessage,
                    unreadCount: session.unreadCount || 0,
                    isSetTop: session.isSetTop || false,
                    isMuted: session.isMuted || false,
                    isGroup: session.isGroup || false
                }))
                loadingSessionList.value = false
            },
            (error) => {
                console.error('获取会话列表失败:', error)
                loadingSessionList.value = false
                tip.addTip('error', '获取会话列表失败')
            }
        )
    }

    // 选择会话
    function selectSession(session) {
        currentSessionInfo.value = {
            sessionId: session.sessionId,
            avatar: session.avatar,
            name: session.name,
            isSetTop: session.isSetTop,
            isMuted: session.isMuted,
            isGroup: session.isGroup
        }

        // 清空未读数
        const sessionIndex = sessionList.value.findIndex(s => s.sessionId === session.sessionId)
        if (sessionIndex !== -1) {
            sessionList.value[sessionIndex].unreadCount = 0
        }

        // 关闭所有特殊界面
        showSearchInterface.value = false
        showFriendRequests.value = false
        showReminders.value = false
        showChatSettings.value = false

        if (window.innerWidth <= 768) {
            isMobileChatOpen.value = true
        }
    }

    // 打开搜索界面
    function openSearchInterface() {
        showSearchInterface.value = true
        showFriendRequests.value = false
        showReminders.value = false
        showChatSettings.value = false

        searchKeyword.value = ''
        searchResults.value = []
        hasSearched.value = false

        if (window.innerWidth <= 768) {
            isMobileChatOpen.value = true
        }
    }

    // 关闭搜索界面
    function closeSearchInterface() {
        showSearchInterface.value = false
        isMobileChatOpen.value = false
    }

    // 打开好友请求
    function openFriendRequests() {
        showFriendRequests.value = true
        showSearchInterface.value = false
        showReminders.value = false
        showChatSettings.value = false

        if (window.innerWidth <= 768) {
            isMobileChatOpen.value = true
        }
    }

    // 关闭好友请求
    function closeFriendRequests() {
        showFriendRequests.value = false
        isMobileChatOpen.value = false
    }

    // 打开通知
    function openReminders() {
        showReminders.value = true
        showSearchInterface.value = false
        showFriendRequests.value = false
        showChatSettings.value = false

        if (window.innerWidth <= 768) {
            isMobileChatOpen.value = true
        }
    }

    // 关闭通知
    function closeReminders() {
        showReminders.value = false
        isMobileChatOpen.value = false
    }

    // 关闭移动端聊天
    function closeMobileChat() {
        isMobileChatOpen.value = false
    }

    // 搜索用户
    function searchUsers() {
        const keyword = searchKeyword.value.trim()
        if (keyword.length < 2) {
            tip.addTip('error', '请输入至少两个字符')
            return
        }

        loadingSearchResults.value = true
        hasSearched.value = true

        apiAjax(
            'GET',
            '/api/user/search',
            { keyword: keyword, skip: 0, limit: 20 },
            (response) => {
                searchResults.value = response.data.users || []
                loadingSearchResults.value = false
            },
            (error) => {
                console.error('搜索用户失败:', error)
                searchResults.value = []
                loadingSearchResults.value = false
                tip.addTip('error', '搜索失败，请重试')
            }
        )
    }

    // 跳转到用户主页
    function goToUserProfile(userId) {
        jumpToPage(`/user_space/${userId}`)
        closeSearchInterface()
    }

    // 加载好友请求
    function loadFriendRequests() {
        loadingFriendList.value = true
        apiAjax(
            'GET',
            '/api/chat/request/list',
            {},
            (response) => {
                const requests = response.data.requests || []
                friendRequests.value = requests.map(req => ({
                    requesterId: req.requester_id,
                    avatar: req.avatar,
                    name: req.username
                }))
                loadingFriendList.value = false
            },
            (error) => {
                console.error('获取好友请求失败:', error)
                loadingFriendList.value = false
            }
        )
    }

    // 接受好友请求
    function acceptFriendRequest(requesterId) {
        apiAjax(
            'POST',
            '/api/chat/request/accept',
            { target_id: requesterId },
            (response) => {
                const index = friendRequests.value.findIndex(r => r.requesterId === requesterId)
                if (index !== -1) {
                    friendRequests.value.splice(index, 1)
                }
                tip.addTip('success', '已接受好友请求')
                loadSessionList()
            },
            (error) => {
                tip.addTip('error', '接受好友请求失败，请重试')
            }
        )
    }

    // 拒绝好友请求
    function rejectFriendRequest(requesterId) {
        apiAjax(
            'POST',
            '/api/chat/request/reject',
            { target_id: requesterId },
            (response) => {
                const index = friendRequests.value.findIndex(r => r.requesterId === requesterId)
                if (index !== -1) {
                    friendRequests.value.splice(index, 1)
                }
                tip.addTip('success', '已拒绝好友请求')
            },
            (error) => {
                tip.addTip('error', '拒绝好友请求失败，请重试')
            }
        )
    }

    // 加载通知列表
    function loadNotifications() {
        apiAjax(
            'GET',
            '/api/notification/list',
            { skip: 0, limit: 50, unread_only: false },
            (response) => {
                const notifications = response.data.notifications || []
                notificationList.value = notifications.map(n => ({
                    notificationId: n.id,
                    title: n.title,
                    content: n.content,
                    time: formatNotificationTime(n.created_at),
                    isRead: n.is_read,
                    priority: n.priority
                }))
            },
            (error) => {
                console.error('获取通知列表失败:', error)
            }
        )
    }

    // 格式化通知时间
    function formatNotificationTime(timestamp) {
        const date = new Date(timestamp * 1000)
        const now = new Date()
        const diff = now - date

        const minute = 60 * 1000
        const hour = 60 * minute
        const day = 24 * hour

        if (diff < minute) {
            return '刚刚'
        } else if (diff < hour) {
            return `${Math.floor(diff / minute)}分钟前`
        } else if (diff < day) {
            return `${Math.floor(diff / hour)}小时前`
        } else if (diff < 7 * day) {
            return `${Math.floor(diff / day)}天前`
        } else {
            return date.toLocaleDateString('zh-CN')
        }
    }

    return {
        // 会话列表
        sessionList,
        loadingSessionList,
        searchQuery,
        filteredSessionList,
        loadSessionList,
        selectSession,

        // 当前会话
        currentSessionInfo,
        currentMessageList,

        // 通知
        notificationList,
        unreadNotificationCount,
        loadNotifications,

        // 好友请求
        friendRequests,
        loadingFriendList,
        loadFriendRequests,
        acceptFriendRequest,
        rejectFriendRequest,

        // 搜索
        searchKeyword,
        searchResults,
        loadingSearchResults,
        hasSearched,
        searchUsers,
        goToUserProfile,

        // UI状态
        isMobileChatOpen,
        showSearchInterface,
        showFriendRequests,
        showReminders,
        showChatSettings,
        openSearchInterface,
        closeSearchInterface,
        openFriendRequests,
        closeFriendRequests,
        openReminders,
        closeReminders,
        closeMobileChat
    }
}