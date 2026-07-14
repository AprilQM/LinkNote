<template>
    <div class="chat-container">
        <!-- 左侧会话列表 -->
        <div class="chat-list" :class="{ 'mobile-hidden': isMobileChatOpen }">
            <!-- 搜索栏 -->
            <div class="list-header">
                <div class="search-input-wrapper">
                    <input 
                        type="text" 
                        v-model="searchQuery" 
                        placeholder="搜索会话" 
                        class="search-input"
                        @focus="showSearchInterface = true"
                    >
                    <button class="search-input-btn iconfont icon-search" @click="openSearchInterface"></button>
                </div>
                <button class="reminder-btn iconfont icon-tongzhiNotice" @click="openReminders" title="通知">
                    <span v-if="unreadNotificationCount > 0" class="reminder-badge">{{ unreadNotificationCount }}</span>
                </button>
                <button class="friend-requests-btn iconfont icon-user" @click="openFriendRequests" title="好友请求">
                    <span v-if="friendRequests.length > 0" class="request-badge">{{ friendRequests.length }}</span>
                </button>
            </div>
            
            <!-- 会话列表 -->
            <div class="chat-items">
                <!-- 加载动画 -->
                <div v-if="loadingSessionList" class="loading-spinner">
                    <div class="spinner-border" role="status" style="width: 2rem; height: 2rem; color: var(--primary-blue_3);">
                    </div>
                </div>
                <!-- 会话列表 -->
                <div v-else-if="filteredSessionList.length > 0">
                    <div
                        v-for="session in filteredSessionList"
                        :key="session.sessionId"
                        :class="['chat-item', { 'active': currentSessionInfo?.sessionId === session.sessionId }]"
                        @click="selectSession(session)"
                    >
                        <div class="chat-avatar-wrapper">
                            <img :src="session.avatar" class="chat-avatar" alt="">
                            <span v-if="session.unreadCount > 0" class="unread-badge">{{ session.unreadCount }}</span>
                            <span v-if="session.isSetTop" class="pinned-badge iconfont icon-pushpin"></span>
                        </div>
                        <div class="chat-info">
                            <div class="chat-header-row">
                                <span class="chat-name">{{ session.name }}</span>
                                <span v-if="session.isMuted" class="muted-icon iconfont icon-mute"></span>
                            </div>
                            <div class="chat-last-message">{{ session.lastMessage }}</div>
                        </div>
                    </div>
                </div>
                <!-- 空状态 -->
                <div v-else class="no-sessions">
                    <p>暂无会话</p>
                </div>
            </div>
        </div>

        <!-- 右侧聊天框 -->
        <div class="chat-box" :class="{ 'mobile-open': isMobileChatOpen }">
            <!-- 返回按钮（移动端） -->
            <div class="mobile-back-btn" @click="closeMobileChat">
                <span class="iconfont icon-arrow-left"></span>
            </div>

            <!-- 搜索界面 -->
            <div v-if="showSearchInterface" class="search-interface">
                <div class="search-header">
                    <h3>搜索用户</h3>
                    <button class="close-btn iconfont icon-close" @click="closeSearchInterface"></button>
                </div>
                <div class="search-input-wrapper-outer">
                    <input
                        type="text"
                        v-model="searchKeyword"
                        placeholder="输入用户名搜索"
                        class="search-input-outer"
                        @keydown.enter="searchUsers"
                    >
                    <button class="search-btn-outer" @click="searchUsers">
                        <span class="iconfont icon-search"></span>
                    </button>
                </div>
                <div class="search-results">
                    <!-- 加载动画 -->
                    <div v-if="loadingSearchResults" class="loading-spinner">
                        <div class="spinner-border" role="status" style="width: 2rem; height: 2rem; color: var(--primary-blue_3);">
                        </div>
                    </div>
                    <!-- 搜索结果 -->
                    <div v-else-if="searchResults.length > 0">
                        <div
                            v-for="(user, index) in searchResults"
                            :key="user.userId"
                            class="search-result-item"
                            :style="{ animationDelay: `${index * 0.05}s` }"
                            @click="goToUserProfile(user.userId)"
                        >
                            <img :src="user.avatar" class="search-result-avatar" alt="">
                            <div class="search-result-info">
                                <div class="search-result-name">{{ user.username }}</div>
                                <div class="search-result-slogan">{{ user.slogan || '这个人很懒，什么都没写' }}</div>
                            </div>
                        </div>
                    </div>
                    <!-- 空状态 -->
                    <div v-else-if="hasSearched" class="no-results">
                        <p>未找到匹配的用户</p>
                    </div>
                    <!-- 初始状态 -->
                    <div v-else class="no-results">
                        <p>输入关键词搜索用户</p>
                    </div>
                </div>
            </div>

            <!-- 好友请求界面 -->
            <div v-else-if="showFriendRequests" class="friend-requests-interface">
                <div class="friend-requests-header">
                    <h3>好友请求</h3>
                    <button class="close-btn iconfont icon-close" @click="closeFriendRequests"></button>
                </div>
                <div class="friend-requests-list">
                    <!-- 加载动画 -->
                    <div v-if="loadingFriendList" class="loading-spinner">
                        <div class="spinner-border" role="status" style="width: 2rem; height: 2rem; color: var(--primary-blue_3);">
                        </div>
                    </div>
                    <!-- 好友请求列表 -->
                    <div v-else-if="friendRequests.length > 0">
                        <div
                            v-for="request in friendRequests"
                            :key="request.requesterId"
                            class="friend-request-item"
                        >
                            <img :src="request.avatar" class="request-avatar" alt="">
                            <div class="request-info">
                                <div class="request-name">{{ request.name }}</div>
                                <div class="request-message">请求添加你为好友</div>
                            </div>
                            <div class="request-actions">
                                <button class="accept-btn" @click="acceptFriendRequest(request.requesterId)">接受</button>
                                <button class="reject-btn" @click="rejectFriendRequest(request.requesterId)">拒绝</button>
                            </div>
                        </div>
                    </div>
                    <!-- 空状态 -->
                    <div v-else class="no-requests">
                        <p>暂无好友请求</p>
                    </div>
                </div>
            </div>

            <!-- 通知界面 -->
            <div v-else-if="showReminders" class="reminders-interface">
                <div class="reminders-header">
                    <h3>通知</h3>
                    <div class="reminders-actions">
                        <button class="toolbar-btn compact-btn" @click="markAllNotificationsAsRead" :disabled="unreadNotificationCount === 0" title="标记全部已读">
                            <span class="iconfont icon-check"></span>
                        </button>
                        <button class="toolbar-btn compact-btn danger-btn" @click="deleteReadNotifications" :disabled="!hasReadNotifications" title="清空已读">
                            <span class="iconfont icon-trash"></span>
                        </button>
                    </div>
                    <button class="close-btn iconfont icon-close" @click="closeReminders"></button>
                </div>
                <div class="reminders-list">
                    <div v-if="notificationList.length === 0" class="no-reminders">
                        <p>暂无通知</p>
                    </div>
                    <div
                        v-for="notification in notificationList"
                        :key="notification.notificationId"
                        class="reminder-item"
                        :class="[{ 'unread': !notification.isRead }, 'priority-' + notification.priority]"
                        @click="handleNotificationClick"
                    >
                        <div class="reminder-info">
                            <div class="reminder-title">{{ notification.title }}</div>
                            <div class="reminder-content" v-html="notification.content" @click.stop="handleLinkClick"></div>
                            <div class="reminder-date">{{ notification.time }}</div>
                        </div>
                        <div class="reminder-actions">
                            <button
                                class="reminder-complete-btn"
                                @click.stop="markAsRead(notification.notificationId)"
                                :class="{ 'is-read': notification.isRead }"
                                :title="notification.isRead ? '已读' : '标记为已读'"
                            >
                                <span class="iconfont icon-check"></span>
                            </button>
                            <button
                                class="reminder-delete-btn"
                                @click.stop="deleteNotification(notification.notificationId)"
                                title="删除通知"
                            >
                                <span class="iconfont icon-trash"></span>
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <!-- 聊天内容 -->
            <div v-else-if="currentSessionInfo && !showChatSettings" class="chat-content">
                <!-- 聊天头部 -->
                <div class="chat-header">
                    <img :src="currentSessionInfo.avatar" class="header-avatar" alt="">
                    <div class="header-info">
                        <div class="header-name">{{ currentSessionInfo.name }}</div>
                    </div>
                    <button class="chat-settings-btn iconfont icon-settings" @click="openChatSettings" title="会话设置"></button>
                </div>

                <!-- 消息列表 -->
                <div class="messages-container" ref="messagesContainer">
                    <!-- 加载更多历史消息提示 -->
                    <div v-if="loadingMoreMessages" class="load-more-loading">
                        <div class="spinner-border" role="status" style="width: 1.5rem; height: 1.5rem; color: var(--primary-blue_3);">
                        </div>
                        <span>加载历史消息...</span>
                    </div>

                    <div 
                        v-for="message in currentMessageList" 
                        :key="message.messageId"
                        :class="['message-item', {
                            'system-message': message.type === 'system',
                            'user-message': message.type === 'user',
                            'self-message': message.isSelf
                        }]"
                    >
                        <div v-if="message.type === 'system'" class="system-message-content">
                            {{ message.content }}
                        </div>
                        <div v-else :class="['message-bubble', { 'self-bubble': message.isSelf }]" @contextmenu.prevent="showMessageContextMenu($event, message)">
                            <img :src="message.senderAvatar" class="message-avatar" alt="" @click="jumpToPage('/user_space/' + message.senderId)">
                            <div class="message-content-wrapper">
                                <div class="message-sender-name">{{ message.senderName }}</div>
                                <!-- 文本消息 -->
                                <div v-if="message.type === 'text'" class="message-text" v-html="formatMessageText(message.content)"></div>
                                <!-- 图片消息 -->
                                <div v-else-if="message.type === 'image'" class="message-image">
                                    <img :src="`/api/file/${message.content}`" alt="图片" @contextmenu.prevent="showImageContextMenu($event, message.content, message)">
                                </div>
                                <!-- 视频消息 -->
                                <div v-else-if="message.type === 'video'" class="message-video">
                                    <video :src="`/api/file/${message.content}`" controls></video>
                                </div>
                                <!-- 文件消息 -->
                                <div v-else-if="message.type === 'file'" class="message-file">
                                    <span class="iconfont icon-file"></span>
                                    <a :href="`/api/file/${message.content}`" target="_blank" download>文件</a>
                                </div>
                                <!-- 已删除消息 -->
                                <div v-else-if="message.type === 'deleted'" class="message-deleted">
                                    <span class="iconfont icon-trash"></span>
                                    <span>消息已被撤回</span>
                                </div>
                                <!-- 引用消息（在实际内容下面） -->
                                <div v-if="message.reference" class="message-reference">
                                    <div class="reference-header">
                                        <span class="reference-sender">{{ message.reference.senderName }}：</span>
                                    </div>
                                    <div class="reference-content">
                                        <!-- 文本引用 -->
                                        <span v-if="message.reference.type === 'text'" v-html="formatMessageText(getReferenceContentText(message.reference))"></span>
                                        <!-- 图片引用 -->
                                        <div v-else-if="message.reference.type === 'image'" class="reference-image">
                                            <img :src="`/api/file/${message.reference.content}`" alt="引用图片">
                                        </div>
                                        <!-- 视频引用 -->
                                        <div v-else-if="message.reference.type === 'video'" class="reference-video">
                                            <video :src="`/api/file/${message.reference.content}`"></video>
                                        </div>
                                        <!-- 文件引用 -->
                                        <span v-else v-html="formatMessageText(getReferenceContentText(message.reference))"></span>
                                    </div>
                                </div>
                                <div class="message-time">{{ message.sendTime }}</div>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 输入区域 -->
                <div class="input-area">
                    <!-- 引用提示 -->
                    <div v-if="currentReference" class="reference-input-bar">
                        <div class="reference-input-content">
                            <span class="iconfont icon-reply"></span>
                            <span class="reference-input-text">引用 {{ currentReference.senderName }} 的{{ getReferenceTypeText(currentReference.type) }}</span>
                        </div>
                        <button class="reference-input-close" @click="cancelReference">
                            <span class="iconfont icon-close"></span>
                        </button>
                    </div>
                    <!-- 字符计数 -->
                    <div v-if="inputMessage" class="char-count" :class="{ 'near-limit': isNearLimit, 'over-limit': isOverLimit }">
                        {{ charCount }}/500
                    </div>
                    <div class="input-area-inner">
                        <button class="emoji-btn iconfont icon-emoji" @click="toggleEmojiPicker" title="表情"></button>
                        <button class="action-btn iconfont icon-add" @click="toggleActionPanel" title="更多"></button>
                        <textarea
                            ref="messageInputRef"
                            v-model="inputMessage"
                            placeholder="输入消息"
                            class="message-input"
                            @keydown="handleInputKeydown"
                            @input="handleInput"
                            rows="1"
                        ></textarea>
                        <button class="send-btn" @click="sendMessage">发送</button>
                    </div>

                    <!-- 隐藏的文件输入 -->
                    <input
                        ref="imageInput"
                        type="file"
                        accept="image/*"
                        style="display: none"
                        @change="handleImageSelect"
                    >
                    <input
                        ref="videoInput"
                        type="file"
                        accept="video/*"
                        style="display: none"
                        @change="handleVideoSelect"
                    >
                    <input
                        ref="fileInput"
                        type="file"
                        style="display: none"
                        @change="handleFileSelect"
                    >
                </div>

                <!-- Emoji选择器 -->
                <div v-if="showEmojiPicker" class="emoji-picker">
                    <div
                        v-for="emoji in emojiList"
                        :key="emoji"
                        class="emoji-item"
                        @click="insertEmoji(emoji)"
                    >
                        {{ emoji }}
                    </div>
                </div>

                <!-- 操作面板 -->
                <div v-if="showActionPanel" class="action-panel">
                    <div class="action-item" @click="selectImage">
                        <div class="action-icon iconfont icon-picture"></div>
                        <span class="action-label">图片</span>
                    </div>
                    <div class="action-item" @click="selectVideo">
                        <div class="action-icon iconfont icon-video"></div>
                        <span class="action-label">视频</span>
                    </div>
                    <div class="action-item" @click="selectFile">
                        <div class="action-icon iconfont icon-file"></div>
                        <span class="action-label">文件</span>
                    </div>
                </div>
            </div>

            <!-- 会话设置界面 -->
            <div v-else-if="showChatSettings && currentSessionInfo" class="chat-settings-interface">
                <div class="settings-header">
                    <h3>会话设置</h3>
                    <button class="close-btn iconfont icon-close" @click="showChatSettings = false"></button>
                </div>

                <div class="settings-content">
                    <!-- 基础设置 -->
                    <div class="settings-section">
                        <h4>基础设置</h4>
                        <!-- 群聊名称修改（仅群主可见） -->
                        <div v-if="currentSessionInfo.isGroup && currentSessionInfo.isOwner" class="setting-item">
                            <span class="setting-label">群聊名称</span>
                            <div class="group-name-edit">
                                <input
                                    type="text"
                                    v-model="newGroupName"
                                    class="group-name-input"
                                    placeholder="输入群聊名称"
                                    maxlength="20"
                                >
                                <button class="save-group-name-btn" @click="saveGroupName" :disabled="!newGroupName.trim()">
                                    保存
                                </button>
                            </div>
                        </div>
                        <div class="setting-item">
                            <span class="setting-label">消息免打扰</span>
                            <div class="setting-toggle" :class="{ 'active': currentSessionInfo.isMuted }" @click="toggleMute">
                                <div class="toggle-knob"></div>
                            </div>
                        </div>
                        <div class="setting-item">
                            <span class="setting-label">会话置顶</span>
                            <div class="setting-toggle" :class="{ 'active': currentSessionInfo.isSetTop }" @click="togglePin">
                                <div class="toggle-knob"></div>
                            </div>
                        </div>
                    </div>

                    <!-- 创建群聊按钮（仅在非群聊会话中显示） -->
                    <div v-if="!currentSessionInfo.isGroup" class="settings-section">
                        <h4>群聊操作</h4>
                        <div class="setting-item">
                            <span class="setting-label">创建群聊</span>
                            <button class="create-group-btn iconfont icon-add" @click="openCreateGroupModal" title="创建群聊"></button>
                        </div>
                    </div>

                    <!-- 邀请好友按钮（仅在群聊会话中显示） -->
                    <div v-if="currentSessionInfo.isGroup" class="settings-section">
                        <h4>邀请成员</h4>
                        <div class="setting-item">
                            <span class="setting-label">邀请好友</span>
                            <button class="invite-btn iconfont icon-add" @click="openInviteModal" title="邀请好友"></button>
                        </div>
                    </div>

                    <!-- 群聊成员列表 -->
                    <div v-if="currentSessionInfo.isGroup" class="settings-section">
                        <h4>成员列表</h4>
                        <div class="user-matrix">
                            <div
                                v-for="member in currentSessionInfo.members"
                                :key="member.userId"
                                class="user-matrix-item"
                                @click="goToUserProfileFromMembers(member.userId)"
                            >
                                <img :src="member.avatar" class="user-matrix-avatar" alt="">
                                <div class="user-matrix-info">
                                    <div class="user-matrix-name">{{ member.name }}</div>
                                    <div class="user-matrix-role">
                                        <span v-if="member.isOwner" class="owner-badge">群主</span>
                                        <span v-else-if="member.role === 'admin'">管理员</span>
                                        <span v-else>成员</span>
                                    </div>
                                </div>
                                <div class="user-matrix-actions" v-if="currentSessionInfo.isAdmin && member.userId !== currentSessionInfo.currentUserId && !member.isOwner" @click.stop>
                                    <!-- 只有群主可以取消管理员 -->
                                    <button
                                        v-if="currentSessionInfo.isOwner || member.role !== 'admin'"
                                        class="role-btn"
                                        :class="{ 'admin-btn': member.role === 'admin' }"
                                        @click="toggleMemberRole(member)"
                                    >
                                        {{ member.role === 'admin' ? '取消管理员' : '设为管理员' }}
                                    </button>
                                    <!-- 管理员和群主可以踢出成员 -->
                                    <button
                                        class="kick-btn"
                                        @click="kickMember(member)"
                                    >
                                        踢出
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- 退出/删除 -->
                    <div class="settings-section danger-section">
                        <h4>危险操作</h4>
                        <button class="danger-btn" @click="handleLeaveOrDelete">
                            {{ currentSessionInfo.isGroup ? '退出群聊' : '删除好友' }}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- 确认对话框 -->
    <Confirm
        v-model:visible="confirmVisible"
        :title="confirmTitle"
        :content="confirmContent"
        :yesCallback="confirmYesCallback"
    />

    <!-- 上传进度条 -->
    <UploadProgress ref="uploadProgressRef" />

    <!-- 创建群聊弹窗 -->
    <Teleport to="body">
        <div v-if="showCreateGroupModal" class="create-group-modal">
            <div class="create-group-modal-content">
            <div class="create-group-header">
                <h3>选择群聊成员</h3>
                <button class="close-btn iconfont icon-close" @click="closeCreateGroupModal"></button>
            </div>
            <div class="create-group-body">
                <div v-if="loadingSessionList" class="loading-spinner">
                    <div class="spinner-border" role="status" style="width: 2rem; height: 2rem; color: var(--primary-blue_3);">
                    </div>
                </div>
                <div v-else-if="availableFriends.length > 0" class="friends-list">
                    <div
                        v-for="friend in availableFriends"
                        :key="friend.sessionId"
                        class="friend-item"
                        :class="{ 'selected': isFriendSelected(friend.sessionId) }"
                        @click="toggleFriendSelection(friend)"
                    >
                        <img :src="friend.avatar" class="friend-avatar" alt="">
                        <div class="friend-info">
                            <div class="friend-name">{{ friend.name }}</div>
                        </div>
                        <div class="friend-check" v-if="isFriendSelected(friend.sessionId)">
                            <span class="iconfont icon-check"></span>
                        </div>
                    </div>
                </div>
                <div v-else class="no-friends">
                    <p>暂无可添加的好友</p>
                </div>
            </div>
            <div class="create-group-footer">
                <button class="cancel-btn" @click="closeCreateGroupModal">取消</button>
                <button class="confirm-btn" @click="createGroupChat" :disabled="selectedFriends.length === 0">
                    确认创建 ({{ selectedFriends.length }})
                </button>
            </div>
        </div>
    </div>
    </Teleport>

    <!-- 邀请好友弹窗 -->
    <Teleport to="body">
        <div v-if="showInviteModal" class="create-group-modal">
            <div class="create-group-modal-content">
                <div class="create-group-header">
                    <h3>选择要邀请的好友</h3>
                    <button class="close-btn iconfont icon-close" @click="closeInviteModal"></button>
                </div>
                <div class="create-group-body">
                    <div v-if="loadingSessionList" class="loading-spinner">
                        <div class="spinner-border" role="status" style="width: 2rem; height: 2rem; color: var(--primary-blue_3);">
                        </div>
                    </div>
                    <div v-else-if="availableFriends.length > 0" class="friends-list">
                        <div
                            v-for="friend in availableFriends"
                            :key="friend.sessionId"
                            class="friend-item"
                            :class="{ 'selected': isFriendSelected(friend.sessionId) }"
                            @click="toggleFriendSelection(friend)"
                        >
                            <img :src="friend.avatar" class="friend-avatar" alt="">
                            <div class="friend-info">
                                <div class="friend-name">{{ friend.name }}</div>
                            </div>
                            <div class="friend-check" v-if="isFriendSelected(friend.sessionId)">
                                <span class="iconfont icon-check"></span>
                            </div>
                        </div>
                    </div>
                    <div v-else class="no-friends">
                        <p>暂无可邀请的好友</p>
                    </div>
                </div>
                <div class="create-group-footer">
                    <button class="cancel-btn" @click="closeInviteModal">取消</button>
                    <button class="confirm-btn" @click="inviteMembers" :disabled="selectedFriends.length === 0">
                        确认邀请 ({{ selectedFriends.length }})
                    </button>
                </div>
            </div>
        </div>
    </Teleport>

    <!-- 消息右键菜单 -->
    <div
        v-if="contextMenu.visible"
        class="context-menu"
        :style="{ left: contextMenu.x + 'px', top: contextMenu.y + 'px' }"
    >
        <div v-if="contextMenu.message.type === 'text'" class="context-menu-item" @click="copyMessage">
            <span class="iconfont icon-copy"></span>
            <span>复制</span>
        </div>
        <div class="context-menu-item" @click="referenceMessage">
            <span class="iconfont icon-reply"></span>
            <span>引用</span>
        </div>
        <div
            v-if="canDeleteMessage(contextMenu.message)"
            class="context-menu-item danger"
            @click="deleteMessage"
        >
            <span class="iconfont icon-trash"></span>
            <span>删除</span>
        </div>
    </div>

    <!-- 图片右键菜单 -->
    <div
        v-if="imageContextMenu.visible"
        class="context-menu"
        :style="{ left: imageContextMenu.x + 'px', top: imageContextMenu.y + 'px' }"
    >
        <div class="context-menu-item" @click="downloadImage">
            <span class="iconfont icon-download"></span>
            <span>下载</span>
        </div>
        <div class="context-menu-item" @click="referenceMessage">
            <span class="iconfont icon-reply"></span>
            <span>引用</span>
        </div>
        <div
            v-if="canDeleteMessage(imageContextMenu.message)"
            class="context-menu-item danger"
            @click="deleteMessage"
        >
            <span class="iconfont icon-trash"></span>
            <span>删除</span>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted, onUnmounted } from 'vue';
import { useRoute, useRouter } from 'vue-router'
import { useUrlUtil } from '@/utils/urlUtil'
import { useTip } from '@/stores/useTipStore'
import { useUser } from '@/stores/useUserStore'
import { useNotice } from '@/stores/useNoticeStore'
import { useSocketStore } from '@/stores/useSocketStore'
import { loadIconFont, removeLoadedIconFonts } from '@/utils/iconManager'
import Confirm from '@/components/confirm.vue'
import UploadProgress from '@/components/uploadProgress.vue'
import SparkMD5 from 'spark-md5';
import "@/assets/icon/chat/iconfont.css";


const route = useRoute()
const router = useRouter()
const { jumpToPage, apiAjax, fileAjax } = useUrlUtil(route, router)
const tip = useTip()
const user = useUser()
const noticeStore = useNotice()
const socketStore = useSocketStore()

// 加载图标字体
loadIconFont('chat', '/src/assets/icon/chat/iconfont.css')

// 会话列表: Array<{sessionId: number, avatar: string, name: string, lastMessage: string, unreadCount: number, isSetTop: boolean, isMuted: boolean, isGroup: boolean}>
const sessionList = ref([]);
const loadingSessionList = ref(false);

// 通知列表: Array<{notificationId: number, type: string, title: string, content: string, time: string, isRead: boolean, priority: number}>
const notificationList = ref([]);

// 当前消息列表: Array<{messageId: number, type: string, content: string, sendTime: string, senderId: number, senderName: string, senderAvatar: string, isSelf: boolean}>
const currentMessageList = ref([]);

// 消息分页相关状态
const currentSkip = ref(0);
const currentLimit = ref(30);
const hasMoreMessages = ref(true);
const loadingMoreMessages = ref(false);

// 好友请求列表: Array<{requesterId: number, avatar: string, name: string}>
const friendRequests = ref([]);

// 当前会话信息: {sessionId: number, avatar: string, name: string, isSetTop: boolean, isMuted: boolean, isGroup: boolean, isAdmin: boolean, currentUserId: number, members: Array}
const currentSessionInfo = ref(null);

// 新群聊名称
const newGroupName = ref('');

const isMobileChatOpen = ref(false);
const showSearchInterface = ref(false);
const showFriendRequests = ref(false);
const showReminders = ref(false);
const showEmojiPicker = ref(false);
const showChatSettings = ref(false);
const showActionPanel = ref(false);
const searchQuery = ref('');
const inputMessage = ref('');
const messageInputRef = ref(null);
const messagesContainer = ref(null);
const previousSession = ref(null);
const imageInput = ref(null);
const videoInput = ref(null);
const fileInput = ref(null);
const uploadProgressRef = ref(null);

// 消息历史记录（用于上下键浏览）
const messageHistory = ref([]);
const historyIndex = ref(-1);
const savedCursorPosition = ref(0);

// 确认对话框状态
const confirmVisible = ref(false);
const confirmTitle = ref('');
const confirmContent = ref('');
const confirmYesCallback = ref(null);

// 右键菜单状态
const contextMenu = ref({
    visible: false,
    x: 0,
    y: 0,
    message: null
});

// 图片右键菜单状态
const imageContextMenu = ref({
    visible: false,
    x: 0,
    y: 0,
    imageUrl: '',
    message: null
});

// 当前引用消息
const currentReference = ref(null);

// 搜索用户相关状态
const searchKeyword = ref('');
const searchResults = ref([]);
const loadingSearchResults = ref(false);
const hasSearched = ref(false);

// 创建群聊相关状态
const showCreateGroupModal = ref(false);
const showInviteModal = ref(false);
const availableFriends = ref([]);
const selectedFriends = ref([]);

// Socket.IO 连接由 useSocketStore 管理

// ============ 计算属性 ============

// 未读通知数量
const unreadNotificationCount = computed(() => {
    return notificationList.value.filter(n => !n.isRead).length;
});

// 是否有已读通知
const hasReadNotifications = computed(() => {
    return notificationList.value.some(n => n.isRead);
});

const filteredSessionList = computed(() => {
    let list = [...sessionList.value];
    
    // 先按置顶排序
    list.sort((a, b) => {
        if (a.isSetTop && !b.isSetTop) return -1;
        if (!a.isSetTop && b.isSetTop) return 1;
        return 0;
    });
    
    // 按搜索关键词过滤
    if (searchQuery.value.trim()) {
        const query = searchQuery.value.toLowerCase();
        list = list.filter(session => 
            session.name.toLowerCase().includes(query) ||
            session.lastMessage.toLowerCase().includes(query)
        );
    }
    
    return list;
});

// 字符计数（包括换行符）
const charCount = computed(() => {
    return inputMessage.value.length;
});

// 是否接近字符限制
const isNearLimit = computed(() => {
    return charCount.value > 450;
});

// 是否超出字符限制
const isOverLimit = computed(() => {
    return charCount.value > 500;
});

const emojiList = [
    '😀', '😃', '😄', '😁', '😆', '😅', '😂', '🤣',
    '😊', '😇', '🙂', '🙃', '😉', '😌', '😍', '🥰',
    '😘', '😗', '😙', '😚', '😋', '😛', '😜', '🤪',
    '😝', '🤑', '🤗', '🤭', '🤫', '🤔', '🤐', '🤨',
    '😐', '😑', '😶', '😏', '😒', '🙄', '😬', '🤥',
    '😌', '😔', '😪', '🤤', '😴', '😷', '🤒', '🤕',
    '🤢', '🤮', '🤧', '🥵', '🥶', '🥴', '😵', '🤯',
    '🤠', '🥳', '😎', '🤓', '🧐', '😕', '😟', '🙁',
    '☹️', '😮', '😯', '😲', '😳', '🥺', '😦', '😧',
    '😨', '😰', '😥', '😢', '😭', '😱', '😖', '😣',
    '😞', '😓', '😩', '😫', '🥱', '😤', '😡', '😠',
    '🤬', '😈', '👿', '💀', '☠️', '💩', '🤡', '👹',
    '👺', '👻', '👽', '👾', '🤖', '😺', '😸', '😹',
    '😻', '😼', '😽', '🙀', '😿', '😾', '🙈', '🙉',
    '🙊', '💋', '💌', '💘', '💝', '💖', '💗', '💓',
    '💞', '💕', '💟', '❣️', '💔', '❤️', '🧡', '💛',
    '💚', '💙', '💜', '🖤', '🤍', '🤎', '💯', '💢',
    '💥', '💫', '💦', '💨', '🕳️', '💣', '💬', '🗯️',
    '💭', '💤', '👋', '🤚', '🖐️', '✋', '🖖', '👌',
    '🤏', '✌️', '🤞', '🤟', '🤘', '🤙', '👈', '👉',
    '👆', '🖕', '👇', '☝️', '👍', '👎', '✊', '👊',
    '🤛', '🤜', '👏', '🙌', '👐', '🤲', '🤝', '🙏'
];

// ============ 方法 ============

function selectSession(session) {
    currentSessionInfo.value = {
        sessionId: session.sessionId,
        avatar: session.avatar,
        name: session.name,
        isSetTop: session.isSetTop,
        isMuted: session.isMuted,
        isGroup: session.isGroup,
        isAdmin: session.isGroup ? true : false,
        currentUserId: 0,
        members: session.isGroup ? [] : []
    };

    // 重置分页状态
    currentSkip.value = 0;
    currentLimit.value = 30;
    hasMoreMessages.value = true;
    loadingMoreMessages.value = false;

    loadSessionMessages(session.sessionId);
    // 加入 Socket.IO 聊天房间
    socketStore.joinChat(session.sessionId);

    const sessionIndex = sessionList.value.findIndex(s => s.sessionId === session.sessionId);
    if (sessionIndex !== -1) {
        const oldUnreadCount = sessionList.value[sessionIndex].unreadCount || 0;
        sessionList.value[sessionIndex].unreadCount = 0;
        // 更新 user.message_count.chat
        if (user && user.message_count && typeof user.message_count === 'object') {
            user.message_count.chat = Math.max(0, user.message_count.chat - oldUnreadCount);
        }
    }

    // 重新加载会话列表以更新未读计数
    loadSessionList();

    // 退出所有特殊界面
    showSearchInterface.value = false;
    showFriendRequests.value = false;
    showReminders.value = false;
    showChatSettings.value = false;

    if (window.innerWidth <= 768) {
        isMobileChatOpen.value = true;
    }

    scrollToBottom();
}

// Socket.IO 聊天房间管理由 useSocketStore 处理
// 消息接收通过 'chat-message-received' 事件处理

// 处理 Socket.IO 聊天消息
function handleChatMessage(data) {
    console.log('收到聊天消息:', data);
    // 消息处理在 handleGlobalChatMessage 中统一进行
}

// 全局聊天WebSocket连接已移至useChatSocketStore



// 处理全局WebSocket聊天消息
function handleGlobalChatMessage(data) {
    console.log('收到全局聊天消息:', data);

    if (data.type === 'connected') {
        // 连接成功
        console.log('全局聊天连接成功', data);
    } else if (data.id) {
        // 新消息
        const savedUser = localStorage.getItem('user');
        const user = savedUser ? JSON.parse(savedUser) : null;
        const isSelf = data.sender_id === (user ? user.id : 0);

        // 更新会话列表的最后一条消息
        const sessionIndex = sessionList.value.findIndex(s => s.sessionId === data.chat_id);
        if (sessionIndex !== -1) {
            // 更新最后一条消息
            let lastMessage = '';
            if (data.content && data.content.type === 'text') {
                lastMessage = data.content.content || '';
            } else if (data.content && data.content.type === 'image') {
                lastMessage = '[图片]';
            } else if (data.content && data.content.type === 'video') {
                lastMessage = '[视频]';
            } else if (data.content && data.content.type === 'file') {
                lastMessage = '[文件]';
            } else if (data.content && data.content.type === 'system') {
                lastMessage = data.content.content || '';
            } else {
                lastMessage = data.content?.content || '';
            }

            sessionList.value[sessionIndex].lastMessage = lastMessage;

            // 如果不是自己发的消息，增加未读计数
            if (!isSelf) {
                sessionList.value[sessionIndex].unreadCount = (sessionList.value[sessionIndex].unreadCount || 0) + 1;

                // 只有不在/chat页面时才显示全局通知
                if (window.location.pathname !== '/chat') {
                    // 检查是否免打扰
                    const session = sessionList.value[sessionIndex];
                    if (!session.isMuted) {
                        // 根据会话等级决定通知等级
                        let taskType = 'usual'; // 普通会话等级1
                        if (session.isSetTop) {
                            taskType = 'matter'; // 置顶会话等级2
                        }
                        
                        // 构建通知文本
                        const senderName = data.sender_username || '未知用户';
                        const notificationText = `${senderName}: ${lastMessage}`;
                        
                        // 显示通知
                        noticeStore.addTask(taskType, notificationText, {
                            type: 'open_chat',
                            chatId: data.chat_id
                        });
                    }
                }
            }

            // 将该会话移到列表顶部（如果已置顶则不移动）
            if (!sessionList.value[sessionIndex].isSetTop) {
                const session = sessionList.value.splice(sessionIndex, 1)[0];
                // 找到第一个非置顶的会话位置
                let insertIndex = 0;
                while (insertIndex < sessionList.value.length && sessionList.value[insertIndex].isSetTop) {
                    insertIndex++;
                }
                sessionList.value.splice(insertIndex, 0, session);
            }
        }

        // 如果当前正在查看这个会话，直接添加消息到消息列表
        if (currentSessionInfo.value && currentSessionInfo.value.sessionId === data.chat_id) {
            console.log('添加消息到当前会话列表, sessionId:', currentSessionInfo.value.sessionId);
            const newMessage = {
                messageId: data.id,
                type: data.content?.type || 'text',
                content: data.content?.content || '',
                sendTime: formatMessageTime(data.created_at),
                senderId: data.sender_id,
                senderName: data.sender_username,
                senderAvatar: data.sender_avatar,
                isSelf: isSelf,
                reference: data.content?.reference || null
            };

            currentMessageList.value.push(newMessage);
            console.log('消息列表长度:', currentMessageList.value.length);
            scrollToBottom();

            // 如果是自己发的消息，清零未读计数
            if (isSelf) {
                const idx = sessionList.value.findIndex(s => s.sessionId === data.chat_id);
                if (idx !== -1) {
                    sessionList.value[idx].unreadCount = 0;
                }
            }
        } else {
            console.log('不添加消息, currentSessionId:', currentSessionInfo.value?.sessionId, 'data.chat_id:', data.chat_id);
        }
    } else if (data.type === 'pong') {
        // 心跳响应
        console.log('收到全局WebSocket心跳响应');
    }
}

// 从后端加载会话消息
function loadSessionMessages(sessionId, isLoadMore = false, oldScrollHeight = null, oldScrollTop = null) {
    const savedUser = localStorage.getItem('user');
    if (!savedUser) return;

    // 只有首次加载（不是加载更多）且切换到不同会话时，才清空消息列表
    if (!isLoadMore) {
        currentMessageList.value = [];
    }

    apiAjax(
        'GET',
        '/api/chat/message',
        {
            chat_id: sessionId,
            skip: currentSkip.value,
            limit: currentLimit.value
        },
        (response) => {
            const rawMessages = response.data.messages || [];

            // 转换消息数据格式，确保时间和内容正确显示
            const messages = rawMessages.map(msg => {
                const processedMsg = {
                    ...msg,
                    // 后端返回的 sendTime 是秒级时间戳，需要转换为可读格式
                    sendTime: formatMessageTime(msg.sendTime),
                    // 后端返回的 content 是对象
                    type: msg.content && msg.content.type ? msg.content.type : 'text',
                    content: msg.content && msg.content.content ? msg.content.content : '',
                    // 保留引用信息
                    reference: msg.content && msg.content.reference ? msg.content.reference : null
                };
                return processedMsg;
            }).reverse(); // 后端返回的是倒序（最新的在前），需要反转成正序（最早的在上）

            if (isLoadMore) {
                // 加载更多时，将新消息插入到现有消息列表的头部
                currentMessageList.value = [...messages, ...currentMessageList.value];
                loadingMoreMessages.value = false;
            } else {
                // 首次加载时，直接替换消息列表
                currentMessageList.value = messages;
            }

            // 判断是否还有更多消息
            hasMoreMessages.value = messages.length >= currentLimit.value;

            // 滚动到消息底部（首次加载）或保持位置（加载更多）
            if (!isLoadMore) {
                scrollToBottom();
                // 首次加载消息后，添加滚动监听器
                nextTick(() => {
                    if (messagesContainer.value && !messagesContainer.value.hasAttribute('data-scroll-listener')) {
                        messagesContainer.value.addEventListener('scroll', handleScroll);
                        messagesContainer.value.setAttribute('data-scroll-listener', 'true');
                    }
                });
            } else if (oldScrollHeight !== null && oldScrollTop !== null) {
                // 加载更多时，恢复滚动位置
                nextTick(() => {
                    if (messagesContainer.value) {
                        const newScrollHeight = messagesContainer.value.scrollHeight;
                        messagesContainer.value.scrollTop = oldScrollTop + (newScrollHeight - oldScrollHeight);
                    }
                });
            }
        },
        (error) => {
            console.error('获取消息失败:', error);
            loadingMoreMessages.value = false;
            tip.addTip('error', '获取消息失败');
        }
    );
}

// 加载更多历史消息
function loadMoreMessages() {
    if (!currentSessionInfo.value || loadingMoreMessages.value || !hasMoreMessages.value) {
        console.log('loadMoreMessages 被阻止');
        return;
    }

    // 保存当前滚动位置
    const container = messagesContainer.value;
    const oldScrollHeight = container.scrollHeight;
    const oldScrollTop = container.scrollTop;

    loadingMoreMessages.value = true;
    currentSkip.value += currentLimit.value;

    loadSessionMessages(currentSessionInfo.value.sessionId, true, oldScrollHeight, oldScrollTop);
}

function openSearchInterface() {
    previousSession.value = currentSessionInfo.value;
    currentSessionInfo.value = null;
    currentMessageList.value = [];
    showSearchInterface.value = true;
    showFriendRequests.value = false;
    showChatSettings.value = false;

    // 重置搜索状态
    searchKeyword.value = '';
    searchResults.value = [];
    hasSearched.value = false;

    if (window.innerWidth <= 768) {
        isMobileChatOpen.value = true;
    }
}

// 搜索用户
function searchUsers() {
    const keyword = searchKeyword.value.trim();
    if (keyword.length < 2) {
        tip.addTip('error', '请输入至少两个字符');
    }
    if (!keyword) {
        return;
    }

    loadingSearchResults.value = true;
    hasSearched.value = true;

    apiAjax(
        'GET',
        '/api/user/search',
        { keyword: keyword, skip: 0, limit: 20 },
        (response) => {
            searchResults.value = response.data.users || [];
            loadingSearchResults.value = false;
        },
        (error) => {
            console.error('搜索用户失败:', error);
            searchResults.value = [];
            loadingSearchResults.value = false;
            tip.addTip('error', '搜索失败，请重试');
        }
    );
}

// 跳转到用户主页
function goToUserProfile(userId) {
    jumpToPage(`/user_space/${userId}`);
    closeSearchInterface();
}

// 跳转到用户主页（从群聊成员列表）
function goToUserProfileFromMembers(userId) {
    jumpToPage(`/user_space/${userId}`);
}

// 选择图片
function selectImage() {
    imageInput.value?.click();
}

// 选择视频
function selectVideo() {
    videoInput.value?.click();
}

// 选择文件
function selectFile() {
    fileInput.value?.click();
}

// 处理图片选择
function handleImageSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    // 检查文件类型
    if (!file.type.startsWith('image/')) {
        tip.addTip('error', '请选择图片文件');
        return;
    }

    // 检查文件大小（限制10MB）
    if (file.size > 10 * 1024 * 1024) {
        tip.addTip('error', '图片大小不能超过10MB');
        return;
    }

    uploadFile(file, 'image');
}

// 处理视频选择
function handleVideoSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    // 检查文件类型
    if (!file.type.startsWith('video/')) {
        tip.addTip('error', '请选择视频文件');
        return;
    }

    // 检查文件大小（限制50MB）
    if (file.size > 50 * 1024 * 1024) {
        tip.addTip('error', '视频大小不能超过50MB');
        return;
    }

    uploadFile(file, 'video');
}

// 处理文件选择
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    // 检查文件大小（限制100MB）
    if (file.size > 100 * 1024 * 1024) {
        tip.addTip('error', '文件大小不能超过100MB');
        return;
    }

    uploadFile(file, 'file');
}

// 上传文件并发送消息
function uploadFile(file, type) {
    if (!currentSessionInfo.value) return;

    // 添加上传任务到进度条
    const uploadId = uploadProgressRef.value?.addUpload(file.name, type);

    // 计算文件hash (使用MD5)
    const reader = new FileReader();
    reader.onload = function(e) {
        const arrayBuffer = e.target.result;
        const spark = new SparkMD5.ArrayBuffer();
        spark.append(arrayBuffer);
        const hashHex = spark.end();

        console.log('准备上传文件，hash:', hashHex, 'type:', type);

        // 上传文件
        fileAjax(
            file,
            { file_hash: hashHex },
            (response) => {
                console.log('文件上传响应:', response);
                // 文件上传成功，发送消息
                if (response.message === 'success' && response.web_id) {
                    uploadProgressRef.value?.updateProgress(uploadId, 100);
                    sendFileMessage(response.web_id, type);
                } else {
                    console.error('上传响应格式错误:', response);
                    uploadProgressRef.value?.markFailed(uploadId);
                    tip.addTip('error', '文件上传失败');
                }
            },
            (error) => {
                console.error('文件上传失败:', error);
                console.error('错误详情:', error.response?.data);
                uploadProgressRef.value?.markFailed(uploadId);
                tip.addTip('error', error.response?.data?.detail || '文件上传失败，请重试');
            },
            (progress) => {
                // 更新上传进度
                if (uploadProgressRef.value) {
                    uploadProgressRef.value.updateProgress(uploadId, progress);
                }
            }
        );
    };
    reader.readAsArrayBuffer(file);
}

// 发送文件消息
function sendFileMessage(webId, type) {
    if (!currentSessionInfo.value) return;

    apiAjax(
        'POST',
        '/api/chat/message',
        {
            chat_id: currentSessionInfo.value.sessionId,
            content: {
                type: type,
                content: webId
            }
        },
        (response) => {
            // 消息发送成功
        },
        (error) => {
            console.error('发送消息失败:', error);
            tip.addTip('error', error.response?.data?.detail || '发送消息失败，请重试');
        }
    );
}

// 加载状态
const loadingFriendList = ref(false);

function loadSessionList() {
    // 开始加载会话列表
    loadingSessionList.value = true;

    // 调用后端接口获取会话列表
    apiAjax(
        'GET',
        '/api/chat/session/list',
        {},
        (response) => {
            // 将后端返回的数据转换为前端期望的格式
            sessionList.value = (response.data.lists || []).map(session => ({
                sessionId: session.sessionId,
                avatar: session.avatar,
                name: session.name,
                lastMessage: session.lastMessage,
                unreadCount: session.unreadCount,
                isSetTop: session.isSetTop,
                isMuted: session.isMute,
                isGroup: session.isGroup
            }));
            loadingSessionList.value = false;

            // 计算总的未读数量并更新 user.message_count.chat
            const totalUnreadCount = sessionList.value.reduce((sum, session) => sum + (session.unreadCount || 0), 0);
            if (user && user.message_count && typeof user.message_count === 'object') {
                user.message_count.chat = totalUnreadCount;
            }

            // 如果没有当前选中的会话，自动选中第一个
            if (!currentSessionInfo.value && sessionList.value.length > 0) {
                selectSession(sessionList.value[0]);
            }
        },
        (error) => {
            console.error('获取会话列表失败:', error);
            tip.addTip('error', '获取会话列表失败');
            loadingSessionList.value = false;
        }
    );
}

function loadFriendRequests() {
    // 开始加载好友请求列表
    loadingFriendList.value = true;

    // 调用后端接口获取好友请求列表
    apiAjax(
        'GET',
        '/api/chat/request/list',
        {},
        (response) => {
            // 将后端返回的数据转换为前端期望的格式
            friendRequests.value = (response.data.requests || []).map(request => ({
                requesterId: request.requesterId,
                avatar: request.avatar,
                name: request.name
            }));
            loadingFriendList.value = false;
        },
        (error) => {
            console.error('获取好友请求列表失败:', error);
            loadingFriendList.value = false;
        }
    );
}

function openFriendRequests() {
    previousSession.value = currentSessionInfo.value;
    currentSessionInfo.value = null;
    currentMessageList.value = [];
    showSearchInterface.value = false;
    showFriendRequests.value = true;
    showReminders.value = false;
    showChatSettings.value = false;

    if (window.innerWidth <= 768) {
        isMobileChatOpen.value = true;
    }
}

function openReminders() {
    previousSession.value = currentSessionInfo.value;
    currentSessionInfo.value = null;
    currentMessageList.value = [];
    showSearchInterface.value = false;
    showFriendRequests.value = false;
    showReminders.value = true;
    showChatSettings.value = false;

    // 每次打开通知界面时重新加载通知列表
    loadNotifications();

    if (window.innerWidth <= 768) {
        isMobileChatOpen.value = true;
    }
}

function closeReminders() {
    if (window.innerWidth <= 768) {
        isMobileChatOpen.value = false;
    } else {
        if (previousSession.value) {
            selectSession(sessionList.value.find(s => s.sessionId === previousSession.value.sessionId));
            previousSession.value = null;
        }
    }
    showReminders.value = false;
}

function handleNotificationClick() {
    // 处理整个通知项的点击
}

function handleLinkClick(event) {
    const target = event.target;
    if (target.tagName === 'JUMP') {
        const url = target.getAttribute('url');
        jumpToPage(url)
    }
}

function openChatSettings() {
    if (!currentSessionInfo.value) return;

    showSearchInterface.value = false;
    showFriendRequests.value = false;
    showChatSettings.value = true;

    // 获取当前用户信息
    const savedUser = localStorage.getItem('user');
    if (savedUser) {
        const user = JSON.parse(savedUser);
        currentSessionInfo.value.currentUserId = user.id;
    }

    // 如果是群聊，加载成员列表
    if (currentSessionInfo.value.isGroup) {
        loadChatMembers();
        // 初始化新群聊名称输入框
        newGroupName.value = currentSessionInfo.value.name;
    }

    if (window.innerWidth <= 768) {
        isMobileChatOpen.value = true;
    }
}

// 加载会话成员列表
function loadChatMembers() {
    if (!currentSessionInfo.value) return;

    apiAjax(
        'GET',
        `/api/chat/session/${currentSessionInfo.value.sessionId}/members`,
        {},
        (response) => {
            const members = response.data.members || [];
            currentSessionInfo.value.members = members.map(member => ({
                userId: member.user_id,
                name: member.username,
                avatar: member.avatar,
                role: member.is_admin ? 'admin' : 'member',
                isOwner: member.is_owner
            }));

            // 检查当前用户是否是管理员
            const currentUserMember = currentSessionInfo.value.members.find(m => m.userId === currentSessionInfo.value.currentUserId);
            if (currentUserMember) {
                currentSessionInfo.value.isAdmin = currentUserMember.role === 'admin';
                currentSessionInfo.value.isOwner = currentUserMember.isOwner;
            }
        },
        (error) => {
            console.error('获取会话成员失败:', error);
            // 如果API不存在，暂时使用空列表
            currentSessionInfo.value.members = [];
            currentSessionInfo.value.isAdmin = false;
            currentSessionInfo.value.isOwner = false;
            tip.addTip('error', '获取成员列表失败');
        }
    );
}

function closeSearchInterface() {
    if (window.innerWidth <= 768) {
        isMobileChatOpen.value = false;
    } else {
        if (previousSession.value) {
            selectSession(sessionList.value.find(s => s.sessionId === previousSession.value.sessionId));
            previousSession.value = null;
        }
    }
    showSearchInterface.value = false;
}

function closeFriendRequests() {
    if (window.innerWidth <= 768) {
        isMobileChatOpen.value = false;
    } else {
        if (previousSession.value) {
            selectSession(sessionList.value.find(s => s.sessionId === previousSession.value.sessionId));
            previousSession.value = null;
        }
    }
    showFriendRequests.value = false;
}

function closeMobileChat() {
    isMobileChatOpen.value = false;
    currentSessionInfo.value = null;
    currentMessageList.value = [];
    previousSession.value = null;
}

function toggleEmojiPicker() {
    showEmojiPicker.value = !showEmojiPicker.value;
    if (showEmojiPicker.value) {
        showActionPanel.value = false;
    }
}

function toggleActionPanel() {
    showActionPanel.value = !showActionPanel.value;
    if (showActionPanel.value) {
        showEmojiPicker.value = false;
    }
}

// 处理输入框按键事件
function handleInputKeydown(event) {
    // Enter 发送消息（不按任何修饰键）
    if (event.key === 'Enter' && !event.ctrlKey && !event.shiftKey && !event.altKey) {
        event.preventDefault();
        sendMessage();
        return;
    }

    // Ctrl+Enter 或 Shift+Enter 换行
    if ((event.ctrlKey || event.shiftKey) && event.key === 'Enter') {
        // 允许默认行为（换行）
        return;
    }

    // 上键：浏览历史消息
    if (event.key === 'ArrowUp') {
        if (messageHistory.value.length > 0 && historyIndex.value < messageHistory.value.length - 1) {
            event.preventDefault();
            // 保存当前光标位置
            if (historyIndex.value === -1 && messageInputRef.value) {
                savedCursorPosition.value = messageInputRef.value.selectionStart;
            }
            historyIndex.value++;
            inputMessage.value = messageHistory.value[messageHistory.value.length - 1 - historyIndex.value];
            // 恢复光标位置（如果保存过）
            if (savedCursorPosition.value > 0 && messageInputRef.value) {
                const textLength = inputMessage.value.length;
                const cursorPos = Math.min(savedCursorPosition.value, textLength);
                messageInputRef.value.setSelectionRange(cursorPos, cursorPos);
            }
        }
        return;
    }

    // 下键：浏览历史消息
    if (event.key === 'ArrowDown') {
        if (historyIndex.value > 0) {
            event.preventDefault();
            historyIndex.value--;
            inputMessage.value = messageHistory.value[messageHistory.value.length - 1 - historyIndex.value];
            // 恢复光标位置
            if (savedCursorPosition.value > 0 && messageInputRef.value) {
                const textLength = inputMessage.value.length;
                const cursorPos = Math.min(savedCursorPosition.value, textLength);
                messageInputRef.value.setSelectionRange(cursorPos, cursorPos);
            }
        } else if (historyIndex.value === 0) {
            event.preventDefault();
            historyIndex.value = -1;
            inputMessage.value = '';
            savedCursorPosition.value = 0;
        }
        return;
    }
}

// 处理输入事件，自动调整textarea高度
function handleInput(event) {
    const textarea = event.target;
    // 重置高度以获取正确的scrollHeight
    textarea.style.height = 'auto';
    // 限制最大高度
    const maxHeight = 120;
    const newHeight = Math.min(textarea.scrollHeight, maxHeight);
    textarea.style.height = newHeight + 'px';
}

function insertEmoji(emoji) {
    inputMessage.value += emoji;
    showEmojiPicker.value = false;
}

// 发送消息到后端
function sendMessage() {
    if (!inputMessage.value.trim() || !currentSessionInfo.value) {
        tip.addTip('error', '请输入内容');
        return;
    };

    const content = inputMessage.value.trim();

    // 检查字符数限制（包括换行符）
    if (content.length > 500) {
        tip.addTip('error', `消息长度不可超过500个字符，当前${content.length}个字符`);
        return;
    }

    // 保存到消息历史记录（最多保存50条）
    if (content && (!messageHistory.value.length || messageHistory.value[messageHistory.value.length - 1] !== content)) {
        messageHistory.value.push(content);
        if (messageHistory.value.length > 50) {
            messageHistory.value.shift();
        }
    }
    historyIndex.value = -1;

    // 构建消息内容，包含引用信息
    const messageContent = {
        type: 'text',
        content: content
    };

    // 如果有引用，添加引用信息
    if (currentReference.value) {
        messageContent.reference = {
            messageId: currentReference.value.messageId,
            senderId: currentReference.value.senderId,
            senderName: currentReference.value.senderName,
            type: currentReference.value.type,
            content: currentReference.value.content
        };
    }

    // 通过HTTP发送消息（直接发送 messageContent 对象）
    apiAjax(
        'POST',
        '/api/chat/message',
        {
            chat_id: currentSessionInfo.value.sessionId,
            content: messageContent
        },
        (response) => {
            // 消息发送成功，清空输入框和引用
            inputMessage.value = '';
            currentReference.value = null;
            showEmojiPicker.value = false;
            savedCursorPosition.value = 0;
            
            // 重置textarea高度
            if (messageInputRef.value) {
                messageInputRef.value.style.height = 'auto';
            }
        },
        (error) => {
            console.error('发送消息失败:', error);
            tip.addTip('error', error.response?.data?.detail || '发送消息失败，请重试');
        }
    );
}

// TODO: 接受好友请求，调用后端API
function acceptFriendRequest(requesterId) {
    apiAjax(
        'POST',
        '/api/chat/request/accept',
        { target_id: requesterId },
        (response) => {
            // 从好友请求列表中移除该请求
            const index = friendRequests.value.findIndex(r => r.requesterId === requesterId);
            if (index !== -1) {
                friendRequests.value.splice(index, 1);
            }
            // 显示成功提示
            tip.addTip('success', '已接受好友请求');
            // 重新加载会话列表（因为接受了好友请求后会创建新的会话）
            loadSessionList();
        },
        (error) => {
            tip.addTip('error', err.response?.data?.detail || '接受好友请求失败，请重试');
        }
    );
}

function rejectFriendRequest(requesterId) {
    apiAjax(
        'POST',
        '/api/chat/request/reject',
        { target_id: requesterId },
        (response) => {
            // 从好友请求列表中移除该请求
            const index = friendRequests.value.findIndex(r => r.requesterId === requesterId);
            if (index !== -1) {
                friendRequests.value.splice(index, 1);
            }
            // 显示成功提示
            tip.addTip('success', '已拒绝好友请求');
        },
        (error) => {
            console.error('拒绝好友请求失败:', error);
            tip.addTip('error', err.response?.data?.detail || '拒绝好友请求失败，请重试');
        }
    );
}

function scrollToBottom() {
    nextTick(() => {
        if (messagesContainer.value) {
            messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
        }
    });
}

// 处理消息列表滚动事件
function handleScroll(event) {
    const container = event.target;
    // 当滚动到顶部附近（距离顶部小于50px）时加载更多消息
    if (container.scrollTop < 50 && hasMoreMessages.value && !loadingMoreMessages.value) { 
        loadMoreMessages();
    }
}

// 显示消息右键菜单
function showMessageContextMenu(event, message) {
    contextMenu.value = {
        visible: true,
        x: event.clientX,
        y: event.clientY,
        message: message
    };
}

// 隐藏右键菜单
function hideContextMenu() {
    contextMenu.value.visible = false;
    imageContextMenu.value.visible = false;
}

// 显示图片右键菜单
function showImageContextMenu(event, imageUrl, message) {
    event.preventDefault();
    event.stopPropagation();

    imageContextMenu.value = {
        visible: true,
        x: event.clientX,
        y: event.clientY,
        imageUrl: imageUrl,
        message: message
    };

    // 同时设置消息右键菜单的引用信息，以便引用功能使用
    contextMenu.value.message = message;
}

// 下载图片
function downloadImage() {
    if (imageContextMenu.value.imageUrl) {
        const link = document.createElement('a');
        link.href = `/api/file/${imageContextMenu.value.imageUrl}`;
        link.download = imageContextMenu.value.imageUrl;
        link.click();
    }
    hideContextMenu();
}

// 检查是否可以删除消息
function canDeleteMessage(message) {
    if (!currentSessionInfo.value || !message) return false;

    const savedUser = localStorage.getItem('user');
    if (!savedUser) return false;

    const user = JSON.parse(savedUser);

    // 群组：群主和管理员可以删除
    if (currentSessionInfo.value.isGroup && currentSessionInfo.value.isAdmin) {
        return true;
    }

    // 非群组或普通成员：只有发送者可以删除自己的消息
    return message.isSelf;
}

// 复制消息
function copyMessage() {
    if (!contextMenu.value.message) return;

    const content = contextMenu.value.message.content;
    
    // 使用兼容性更好的复制方式
    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(content).then(() => {
            tip.addTip('success', '已复制到剪贴板');
        }).catch(() => {
            fallbackCopy(content);
        });
    } else {
        fallbackCopy(content);
    }

    hideContextMenu();
}

// 兼容性复制方法（用于非 HTTPS 环境）
function fallbackCopy(text) {
    const textarea = document.createElement('textarea');
    textarea.value = text;
    textarea.style.position = 'fixed';
    textarea.style.left = '-9999px';
    textarea.style.top = '0';
    document.body.appendChild(textarea);
    textarea.focus();
    textarea.select();
    try {
        document.execCommand('copy');
        tip.addTip('success', '已复制到剪贴板');
    } catch (err) {
        tip.addTip('error', '复制失败');
    }
    document.body.removeChild(textarea);
}

// 引用消息
function referenceMessage() {
    if (!contextMenu.value.message) return;

    const message = contextMenu.value.message;

    // 保存引用信息到状态中
    currentReference.value = {
        messageId: message.messageId,
        senderId: message.senderId,
        senderName: message.senderName,
        type: message.type,
        content: message.content
    };

    // 清空输入框并聚焦
    inputMessage.value = '';
    showActionPanel.value = false;
    hideContextMenu();

    // 聚焦输入框
    nextTick(() => {
        const inputElement = document.querySelector('.message-input');
        if (inputElement) {
            inputElement.focus();
        }
    });
}

// 获取引用类型文本
function getReferenceTypeText(type) {
    const typeMap = {
        'text': '文本',
        'image': '图片',
        'video': '视频',
        'file': '文件'
    };
    return typeMap[type] || '消息';
}

// 获取引用内容文本
function getReferenceContentText(reference) {
    if (reference.type === 'text') {
        return reference.content;
    } else if (reference.type === 'image') {
        return '[图片]';
    } else if (reference.type === 'video') {
        return '[视频]';
    } else if (reference.type === 'file') {
        return '[文件]';
    }
    return '[消息]';
}

// 取消引用
function cancelReference() {
    currentReference.value = null;
}

// 删除消息
function deleteMessage() {
    if (!contextMenu.value.message) return;

    const messageId = contextMenu.value.message.messageId;

    confirmTitle.value = '删除消息';
    confirmContent.value = '确定要删除这条消息吗？';
    confirmYesCallback.value = () => {
        apiAjax(
            'DELETE',
            '/api/chat/message',
            { 
                chat_id: currentSessionInfo.value.sessionId,
                message_id: messageId 
            },
            (response) => {
                // 将消息类型改为deleted，而不是从列表中移除
                const index = currentMessageList.value.findIndex(m => m.messageId === messageId);
                if (index !== -1) {
                    currentMessageList.value[index].type = 'deleted';
                }
                tip.addTip('success', '消息已删除');
                // 重新加载会话列表以更新未读计数
                loadSessionList();
            },
            (error) => {
                console.error('删除消息失败:', error);
                tip.addTip('error', error.response?.data?.detail || '删除消息失败');
            }
        );
    };
    confirmVisible.value = true;

    hideContextMenu();
}

// 跳转到引用的消息
function jumpToReferenceMessage(messageId) {
    const messageIndex = currentMessageList.value.findIndex(m => m.messageId === messageId);
    if (messageIndex !== -1) {
        // 滚动到引用的消息位置
        nextTick(() => {
            if (messagesContainer.value) {
                const messageElements = messagesContainer.value.querySelectorAll('.message-item');
                if (messageElements[messageIndex]) {
                    messageElements[messageIndex].scrollIntoView({ behavior: 'smooth', block: 'center' });
                    // 添加高亮效果
                    messageElements[messageIndex].classList.add('reference-highlight');
                    setTimeout(() => {
                        messageElements[messageIndex].classList.remove('reference-highlight');
                    }, 2000);
                }
            }
        });
    } else {
        tip.addTip('error', '引用的消息不在当前聊天记录中');
    }
}

// 切换会话免打扰状态，调用后端API
function toggleMute() {
    if (!currentSessionInfo.value) return;

    const newMuteState = !currentSessionInfo.value.isMuted;

    apiAjax(
        'PUT',
        '/api/chat/setting',
        {
            chat_id: currentSessionInfo.value.sessionId,
            is_mute: newMuteState,
            is_set_top: currentSessionInfo.value.isSetTop
        },
        (response) => {
            currentSessionInfo.value.isMuted = newMuteState;

            const sessionIndex = sessionList.value.findIndex(s => s.sessionId === currentSessionInfo.value.sessionId);
            if (sessionIndex !== -1) {
                sessionList.value[sessionIndex].isMuted = newMuteState;
            }
        },
        (error) => {
            console.error('更新会话设置失败:', error);
            tip.addTip('error', error.response?.data?.detail || '更新设置失败，请重试');
        }
    );
}

// 切换会话置顶状态，调用后端API
function togglePin() {
    if (!currentSessionInfo.value) return;

    const newPinState = !currentSessionInfo.value.isSetTop;

    apiAjax(
        'PUT',
        '/api/chat/setting',
        {
            chat_id: currentSessionInfo.value.sessionId,
            is_mute: currentSessionInfo.value.isMuted,
            is_set_top: newPinState
        },
        (response) => {
            currentSessionInfo.value.isSetTop = newPinState;

            const sessionIndex = sessionList.value.findIndex(s => s.sessionId === currentSessionInfo.value.sessionId);
            if (sessionIndex !== -1) {
                sessionList.value[sessionIndex].isSetTop = newPinState;
            }
        },
        (error) => {
            console.error('更新会话设置失败:', error);
            tip.addTip('error', error.response?.data?.detail || '更新设置失败，请重试');
        }
    );
}

// 保存群聊名称，调用后端API
function saveGroupName() {
    if (!currentSessionInfo.value || !currentSessionInfo.value.isGroup || !currentSessionInfo.value.isOwner) return;

    const name = newGroupName.value.trim();
    if (!name) {
        tip.addTip('error', '群聊名称不能为空');
        return;
    }

    if (name === currentSessionInfo.value.name) {
        tip.addTip('error', '群聊名称未变化');
        return;
    }

    apiAjax(
        'PUT',
        `/api/chat/session/${currentSessionInfo.value.sessionId}`,
        { chat_name: name },
        (response) => {
            tip.addTip('success', '群聊名称修改成功');
            // 更新当前会话信息
            currentSessionInfo.value.name = name;
            // 更新会话列表中的名称
            const sessionIndex = sessionList.value.findIndex(s => s.sessionId === currentSessionInfo.value.sessionId);
            if (sessionIndex !== -1) {
                sessionList.value[sessionIndex].name = name;
            }
        },
        (error) => {
            console.error('修改群聊名称失败:', error);
            tip.addTip('error', error.response?.data?.detail || '修改群聊名称失败，请重试');
            // 恢复原始名称
            newGroupName.value = currentSessionInfo.value.name;
        }
    );
}

// 切换成员角色，调用后端API
function toggleMemberRole(member) {
    const newRole = member.role === 'admin' ? false : true;

    apiAjax(
        'PUT',
        `/api/chat/session/${currentSessionInfo.value.sessionId}/set_role`,
        {
            chat_id: currentSessionInfo.value.sessionId,
            user_id: member.userId,
            is_admin: newRole
        },
        (response) => {
            tip.addTip('success', newRole ? '已设为管理员' : '已取消管理员');
            // 重新加载成员列表
            loadChatMembers();
        },
        (error) => {
            console.error('设置成员角色失败:', error);
            tip.addTip('error', error.response?.data?.detail || '设置成员角色失败，请重试');
        }
    );
}

// 打开创建群聊弹窗
function openCreateGroupModal() {
    // 获取所有非群聊会话（即好友会话）
    availableFriends.value = sessionList.value.filter(session => !session.isGroup);
    selectedFriends.value = [];
    showCreateGroupModal.value = true;
}

// 关闭创建群聊弹窗
function closeCreateGroupModal() {
    showCreateGroupModal.value = false;
    availableFriends.value = [];
    selectedFriends.value = [];
}

// 打开邀请好友弹窗
function openInviteModal() {
    // 获取所有非群聊会话（即好友会话）
    availableFriends.value = sessionList.value.filter(session => !session.isGroup);
    selectedFriends.value = [];
    showInviteModal.value = true;
}

// 关闭邀请好友弹窗
function closeInviteModal() {
    showInviteModal.value = false;
    availableFriends.value = [];
    selectedFriends.value = [];
}

// 邀请成员
function inviteMembers() {
    if (selectedFriends.value.length === 0) {
        tip.addTip('error', '请至少选择一个好友');
        return;
    }

    // 获取选中的好友的用户名（对于非群聊会话，name字段就是用户名）
    const usernames = selectedFriends.value.map(friend => friend.name);

    apiAjax(
        'POST',
        `/api/chat/session/${currentSessionInfo.value.sessionId}/invite`,
        { usernames: usernames },
        (response) => {
            // 安全地获取邀请数量
            const invitedCount = response?.data?.invited_count || response?.invited_count || 0;
            if (invitedCount > 0) {
                tip.addTip('success', `成功邀请 ${invitedCount} 位好友`);
            } else {
                tip.addTip('error', '所选好友已在群聊中');
            }
            closeInviteModal();
            // 重新加载成员列表
            loadChatMembers();
        },
        (error) => {
            console.error('邀请好友失败:', error);
            tip.addTip('error', error.response?.data?.detail || '邀请好友失败，请重试');
        }
    );
}

// 判断好友是否被选中
function isFriendSelected(sessionId) {
    return selectedFriends.value.some(f => f.sessionId === sessionId);
}

// 切换好友选中状态
function toggleFriendSelection(friend) {
    const index = selectedFriends.value.findIndex(f => f.sessionId === friend.sessionId);
    if (index !== -1) {
        selectedFriends.value.splice(index, 1);
    } else {
        selectedFriends.value.push(friend);
    }
}

// 创建群聊
function createGroupChat() {
    if (selectedFriends.value.length === 0) {
        tip.addTip('error', '请至少选择一个好友');
        return;
    }

    // 获取选中的好友的用户名（对于非群聊会话，name字段就是用户名）
    const usernames = selectedFriends.value.map(friend => friend.name);

    apiAjax(
        'POST',
        '/api/chat/session/create_group',
        { usernames: usernames },
        (response) => {
            tip.addTip('success', '群聊创建成功');
            closeCreateGroupModal();
            // 重新加载会话列表
            loadSessionList();
        },
        (error) => {
            console.error('创建群聊失败:', error);
            tip.addTip('error', error.response?.data?.detail || '创建群聊失败，请重试');
        }
    );
}

// 退出群聊或删除好友，调用后端API
function handleLeaveOrDelete() {
    if (!currentSessionInfo.value) return;

    const actionName = currentSessionInfo.value.isGroup ? '退出群聊' : '删除好友';

    confirmTitle.value = currentSessionInfo.value.isGroup ? '退出群聊' : '删除好友';
    confirmContent.value = `确定要${actionName}吗？`;
    confirmYesCallback.value = () => {
        // 调用后端删除会话接口
        apiAjax(
            'DELETE',
            '/api/chat/session',
            { chat_id: currentSessionInfo.value.sessionId },
            (response) => {
                // 从会话列表中移除
                const index = sessionList.value.findIndex(s => s.sessionId === currentSessionInfo.value.sessionId);
                if (index !== -1) {
                    sessionList.value.splice(index, 1);
                }

                currentSessionInfo.value = null;
                currentMessageList.value = [];
                showChatSettings.value = false;

                if (window.innerWidth <= 768) {
                    isMobileChatOpen.value = false;
                }

                tip.addTip('success', actionName + '成功');
            },
            (error) => {
                console.error('删除会话失败:', error);
                tip.addTip('error', error.response?.data?.detail || actionName + '失败，请重试');
            }
        );
    };
    confirmVisible.value = true;
}

// 踢出成员，调用后端API
function kickMember(member) {
    if (!currentSessionInfo.value) return;

    confirmTitle.value = '踢出成员';
    confirmContent.value = `确定要踢出 ${member.name} 吗？`;
    confirmYesCallback.value = () => {
        apiAjax(
            'DELETE',
            `/api/chat/session/${currentSessionInfo.value.sessionId}/kick`,
            {
                chat_id: currentSessionInfo.value.sessionId,
                user_id: member.userId
            },
            (response) => {
                tip.addTip('success', '已踢出成员');
                // 重新加载成员列表
                loadChatMembers();
            },
            (error) => {
                console.error('踢出成员失败:', error);
                tip.addTip('error', error.response?.data?.detail || '踢出成员失败，请重试');
            }
        );
    };
    confirmVisible.value = true;
}

// ============ 通知相关 ============

// 加载通知列表
function loadNotifications() {
    apiAjax(
        'GET',
        '/api/notification/list',
        { skip: 0, limit: 50, unread_only: false },
        (response) => {
            const notifications = response.data.notifications || [];
            notificationList.value = notifications.map(n => ({
                notificationId: n.id,
                title: n.title,
                content: formatNotificationContent(n.content),
                time: formatNotificationTime(n.created_at),
                isRead: n.is_read,
                priority: n.priority
            }));
            // 计算未读数量并更新 user.message_count.notification
            const unreadCount = notifications.filter(n => !n.is_read).length;
            if (user && user.message_count && typeof user.message_count === 'object') {
                user.message_count.notification = unreadCount;
            }
        },
        (error) => {
            console.error('获取通知列表失败:', error);
        }
    );
}

// 格式化通知内容
function formatNotificationContent(content) {
    // 后端直接返回字符串
    if (typeof content === 'string') {
        return content;
    }
    // 兼容旧数据，如果 content 是对象，转换为字符串
    if (typeof content === 'object' && content !== null) {
        return JSON.stringify(content);
    }
    return '';
}

// 获取未读通知数量
function loadUnreadNotificationCount() {
    apiAjax(
        'GET',
        '/api/notification/unread_count',
        {},
        (response) => {
            // 通过WebSocket或定期刷新来更新未读数量
        },
        (error) => {
            console.error('获取未读通知数量失败:', error);
        }
    );
}

// 标记通知为已读（调用后端API）
function markAsRead(notificationId) {
    const index = notificationList.value.findIndex(n => n.notificationId === notificationId);
    const wasUnread = index !== -1 && !notificationList.value[index].isRead;

    apiAjax(
        'POST',
        '/api/notification/mark_as_read',
        { notification_id: notificationId },
        (response) => {
            // 更新本地状态
            if (index !== -1) {
                notificationList.value[index].isRead = true;
            }
            // 更新 user.message_count.notification
            if (wasUnread && user && user.message_count && typeof user.message_count === 'object') {
                user.message_count.notification = Math.max(0, user.message_count.notification - 1);
            }
            // 重新加载会话列表以更新未读计数
            loadSessionList();
        },
        (error) => {
            console.error('标记通知已读失败:', error);
            tip.addTip('error', '标记失败，请重试');
        }
    );
}

// 标记所有通知为已读
function markAllNotificationsAsRead() {
    apiAjax(
        'POST',
        '/api/notification/mark_all_as_read',
        {},
        (response) => {
            notificationList.value.forEach(n => n.isRead = true);
            // 更新 user.message_count.notification
            if (user && user.message_count && typeof user.message_count === 'object') {
                user.message_count.notification = 0;
            }
            console.log(user);
            
            // 重新加载会话列表以更新未读计数
            loadSessionList();
        },
        (error) => {
            console.error('标记全部已读失败:', error);
            tip.addTip('error', '操作失败，请重试');
        }
    );
}

// 删除通知
function deleteNotification(notificationId) {
    const index = notificationList.value.findIndex(n => n.notificationId === notificationId);
    const wasUnread = index !== -1 && !notificationList.value[index].isRead;

    apiAjax(
        'DELETE',
        '/api/notification/delete',
        { notification_id: notificationId },
        (response) => {
            if (index !== -1) {
                notificationList.value.splice(index, 1);
            }
            // 如果删除的是未读通知，更新 user.message_count.notification
            if (wasUnread && user && user.message_count && typeof user.message_count === 'object') {
                user.message_count.notification = Math.max(0, user.message_count.notification - 1);
            }
            // 重新加载会话列表以更新未读计数
            loadSessionList();
        },
        (error) => {
            console.error('删除通知失败:', error);
            tip.addTip('error', '删除失败，请重试');
        }
    );
}

// 删除已读通知
function deleteReadNotifications() {
    apiAjax(
        'DELETE',
        '/api/notification/delete_read',
        {},
        (response) => {
            notificationList.value = notificationList.value.filter(n => !n.isRead);
            tip.addTip('success', '已清空已读通知');
            // 重新加载会话列表以更新未读计数
            loadSessionList();
        },
        (error) => {
            console.error('清空已读通知失败:', error);
            tip.addTip('error', '操作失败，请重试');
        }
    );
}

// 处理 Socket.IO 通知消息（由 useNoticeStore 的事件监听处理）
function handleNotificationMessage(data) {
    switch (data.type) {
        case 'new_notification':
            // 新通知到达
            const newNotification = data.notification;
            notificationList.value.unshift({
                notificationId: newNotification.id,
                title: newNotification.title,
                content: formatNotificationContent(newNotification.content),
                time: '刚刚',
                isRead: false,
                priority: newNotification.priority || 1
            });
            // 显示提示
            tip.addTip('success', newNotification.title);
            break;

        case 'notification_updated':
            // 通知已读更新
            const updatedIndex = notificationList.value.findIndex(n => n.notificationId === data.notification_id);
            if (updatedIndex !== -1) {
                notificationList.value[updatedIndex].isRead = true;
            }
            break;

        case 'all_notifications_read':
            // 所有通知已读
            notificationList.value.forEach(n => n.isRead = true);
            // 更新 user.message_count.notification
            if (user && user.message_count && typeof user.message_count === 'object') {
                user.message_count.notification = 0;
            }
            break;
    }
}

// 格式化通知时间
function formatNotificationTime(timestamp) {
    // 后端返回的是秒级时间戳，需要转换为毫级
    const date = new Date(timestamp * 1000);
    const now = new Date();
    const diff = now - date;

    const minute = 60 * 1000;
    const hour = 60 * minute;
    const day = 24 * hour;

    if (diff < minute) {
        return '刚刚';
    } else if (diff < hour) {
        return `${Math.floor(diff / minute)}分钟前`;
    } else if (diff < day) {
        return `${Math.floor(diff / hour)}小时前`;
    } else if (diff < 7 * day) {
        return `${Math.floor(diff / day)}天前`;
    } else {
        return date.toLocaleDateString('zh-CN');
    }
}

// TODO: 组件挂载时的初始化逻辑，从后端加载数据
onMounted(() => {
    // 组件挂载时的初始化逻辑
    loadSessionList();
    loadFriendRequests();
    loadNotifications();
    
    // 初始化通知 Store 的事件监听
    noticeStore.initEventListeners();

    // 监听打开通知界面的自定义事件
    window.addEventListener('open-chat-notifications', handleOpenNotifications);
    
    // 监听打开聊天会话的事件
    window.addEventListener('open-chat-session', (event) => {
        const { chatId } = event.detail;
        if (chatId) {
            // 找到对应的会话
            const session = sessionList.value.find(s => s.sessionId === chatId);
            if (session) {
                selectSession(session);
            }
        }
    });

    // 监听聊天消息接收事件（由 Socket.IO 触发）
    window.addEventListener('chat-message-received', (event) => {
        const data = event.detail;
        handleGlobalChatMessage(data);
    });

    // 监听点击事件，关闭右键菜单
    document.addEventListener('click', hideContextMenu);
});

// 组件卸载时清理
onUnmounted(() => {
    // 离开当前聊天房间
    if (currentSessionInfo.value) {
        socketStore.leaveChat(currentSessionInfo.value.sessionId);
    }

    // 移除事件监听
    window.removeEventListener('open-chat-notifications', handleOpenNotifications);

    // 移除点击事件监听
    document.removeEventListener('click', hideContextMenu);

    // 移除滚动监听器
    if (messagesContainer.value) {
        messagesContainer.value.removeEventListener('scroll', handleScroll);
    }
});

// 格式化消息时间
function formatMessageTime(timestamp) {
    // 后端返回的可能是秒级时间戳或毫秒级时间戳
    const date = new Date(timestamp * 1000);
    const now = new Date();
    const diff = now - date;

    const minute = 60 * 1000;
    const hour = 60 * minute;
    const day = 24 * hour;

    // 如果是今天的消息，显示时间
    if (diff < day && now.getDate() === date.getDate()) {
        return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    }
    // 如果是昨天的消息
    else if (diff < 2 * day && now.getDate() - date.getDate() === 1) {
        return '昨天 ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    }
    // 如果是今年之前的消息，显示完整日期
    else if (date.getFullYear() !== now.getFullYear()) {
        return date.toLocaleDateString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit' }) +
               ' ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    }
    // 其他情况，显示月日和时间
    else {
        return date.toLocaleDateString('zh-CN', { month: '2-digit', day: '2-digit' }) +
               ' ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    }
}

// 格式化消息文本，处理换行符
function formatMessageText(text) {
    if (!text) return '';
    // 将换行符转换为<br>标签，并防止XSS攻击
    return text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;')
        .replace(/\n/g, '<br>');
}

// 预览图片
function previewImage(url) {
    // 简单实现：在新窗口打开图片
    window.open(url, '_blank');
}

// 处理打开通知界面的事件
function handleOpenNotifications() {
    openReminders();
}
</script>

<style scoped>
.chat-container {
    display: flex;
    width: 100%;
    height: 100%;
    background-color: #f2f2f8;
    gap: 8px;
    padding: 8px;
    animation: show-content 0.3s ease-in-out;
}

@keyframes show-content {
    0% {
        opacity: 0;
        transform: translateY(12px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
    }
}

/* 左侧会话列表 */
.chat-list {
    width: 280px;
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 0 8px var(--primary-shadow);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    flex-shrink: 0;
}

.list-header {
    padding: 16px;
    border-bottom: 1px solid var(--primary-grey_5);
    display: flex;
    gap: 8px;
    align-items: center;
}

.search-input-wrapper {
    flex: 1;
    position: relative;
}

.search-input {
    width: 100%;
    height: 40px;
    padding: 0 40px 0 12px;
    border: 1px solid var(--primary-grey_4);
    border-radius: 20px;
    outline: none;
    font-size: 14px;
    transition: 0.3s all ease;
}

.search-input:focus {
    border-color: var(--primary-blue_3);
    box-shadow: 0 0 4px var(--primary-blue_6);
}

.search-input-btn {
    position: absolute;
    right: 8px;
    top: 50%;
    transform: translateY(-50%);
    width: 24px;
    height: 24px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_2);
    cursor: pointer;
    font-size: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.search-input-btn:hover {
    color: var(--primary-blue_3);
}

.notification-btn,
.reminder-btn,
.friend-requests-btn {
    width: 40px;
    height: 40px;
    border: none;
    background-color: var(--primary-grey_6);
    border-radius: 20px;
    color: var(--primary-grey_2);
    cursor: pointer;
    transition: 0.3s all ease;
    font-size: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
}

.notification-btn:hover,
.reminder-btn:hover,
.friend-requests-btn:hover {
    background-color: var(--primary-grey_5);
    color: var(--primary-blue_3);
}

.notification-badge,
.reminder-badge,
.request-badge {
    position: absolute;
    top: -4px;
    right: -4px;
    background-color: var(--primary-blue_2);
    color: #fff;
    font-size: 12px;
    min-width: 18px;
    height: 18px;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0 5px;
    font-weight: bold;
}

.chat-items {
    flex: 1;
    overflow-y: auto;
}

.no-sessions {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 100%;
    color: var(--primary-grey_2);
}

.chat-item {
    display: flex;
    padding: 12px 16px;
    cursor: pointer;
    transition: 0.3s all ease;
    border-bottom: 1px solid var(--primary-grey_6);
}

.chat-item:hover {
    background-color: var(--primary-blue_7);
}

.chat-item.active {
    background-color: var(--primary-blue_6);
}

.chat-avatar-wrapper {
    position: relative;
    margin-right: 12px;
    flex-shrink: 0;
}

.chat-avatar {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    object-fit: cover;
}

.unread-badge {
    position: absolute;
    top: -4px;
    right: -4px;
    background-color: var(--primary-red);
    color: #fff;
    font-size: 12px;
    min-width: 18px;
    height: 18px;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0 5px;
    font-weight: bold;
}

.pinned-badge {
    position: absolute;
    bottom: -4px;
    right: -4px;
    background-color: var(--primary-blue_3);
    color: #fff;
    font-size: 12px;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.chat-info {
    flex: 1;
    min-width: 0;
}

.chat-header-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 4px;
}

.chat-name {
    font-size: 16px;
    font-weight: 500;
    color: var(--primary-grey_1);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    flex: 1;
}

.muted-icon {
    font-size: 14px;
    color: var(--primary-grey_2);
    margin-left: 4px;
}

.chat-last-message {
    font-size: 13px;
    color: var(--primary-grey_2);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

/* 右侧聊天框 */
.chat-box {
    flex: 1;
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 0 8px var(--primary-shadow);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    position: relative;
}

.mobile-back-btn {
    display: none;
    position: absolute;
    top: 16px;
    left: 16px;
    width: 36px;
    height: 36px;
    background-color: var(--primary-grey_6);
    border-radius: 50%;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    z-index: 1;
    color: var(--primary-grey_1);
    font-size: 20px;
}

.mobile-back-btn:hover {
    background-color: var(--primary-grey_5);
}

/* 搜索界面 */
.search-interface,
.friend-requests-interface,
.chat-settings-interface {
    display: flex;
    flex-direction: column;
    height: 100%;
    padding: 20px;
    animation: fadeIn 0.3s ease;
    position: relative;
    z-index: 5;
    background-color: #fff;
}

@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.search-header,
.friend-requests-header,
.settings-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
}

.search-header h3,
.friend-requests-header h3,
.settings-header h3 {
    margin: 0;
    font-size: 20px;
    font-weight: 600;
    color: var(--primary-grey_1);
}

.close-btn {
    width: 32px;
    height: 32px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_2);
    cursor: pointer;
    font-size: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: 0.3s all ease;
}

.close-btn:hover {
    color: var(--primary-grey_1);
    background-color: var(--primary-grey_6);
    border-radius: 50%;
}

.search-results,
.friend-requests-list,
.settings-content {
    flex: 1;
    overflow-y: auto;
}

.search-input-wrapper-outer {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 20px;
}

.search-input-outer {
    flex: 1;
    height: 40px;
    padding: 0 16px;
    border: 1px solid var(--primary-grey_4);
    border-radius: 20px;
    outline: none;
    font-size: 14px;
    transition: 0.3s all ease;
}

.search-input-outer:focus {
    border-color: var(--primary-blue_3);
    box-shadow: 0 0 4px var(--primary-blue_6);
}

.search-btn-outer {
    width: 40px;
    height: 40px;
    border: none;
    background-color: var(--primary-blue_3);
    color: #fff;
    border-radius: 20px;
    cursor: pointer;
    transition: 0.3s all ease;
    display: flex;
    align-items: center;
    justify-content: center;
}

.search-btn-outer:hover {
    background-color: var(--primary-blue_2);
}

.search-result-item {
    display: flex;
    align-items: center;
    padding: 12px 16px;
    background-color: var(--primary-grey_6);
    border-radius: 8px;
    margin-bottom: 12px;
    cursor: pointer;
    transition: 0.3s all ease;
    animation: slideIn 0.3s ease-out;
}

.search-result-item:hover {
    background-color: var(--primary-grey_5);
    transform: translateY(-4px);
}

@keyframes slideIn {
    from {
        opacity: 0;
        transform: translateY(16px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.search-result-avatar {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    object-fit: cover;
    margin-right: 12px;
}

.search-result-info {
    flex: 1;
}

.search-result-name {
    font-size: 16px;
    font-weight: 500;
    color: var(--primary-grey_1);
    margin-bottom: 4px;
}

.search-result-slogan {
    font-size: 13px;
    color: var(--primary-grey_2);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.no-results {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 100%;
    color: var(--primary-grey_2);
}

.no-requests {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 100%;
    color: var(--primary-grey_2);
}

/* 提醒界面 */
.reminders-interface {
    display: flex;
    flex-direction: column;
    height: 100%;
    padding: 20px;
    animation: fadeIn 0.3s ease;
    position: relative;
    z-index: 5;
    background-color: #fff;
}

.reminders-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
    gap: 12px;
}

.reminders-header h3 {
    margin: 0;
    font-size: 20px;
    font-weight: 600;
    color: var(--primary-grey_1);
    flex: 1;
}

.reminders-actions {
    display: flex;
    gap: 6px;
}

.toolbar-btn {
    flex: 1;
    padding: 8px 16px;
    border: none;
    background-color: var(--primary-grey_5);
    color: var(--primary-grey_1);
    border-radius: 6px;
    font-size: 13px;
    cursor: pointer;
    transition: 0.3s all ease;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    aspect-ratio: 1;
}

.toolbar-btn.compact-btn {
    flex: 0;
    width: 32px;
    height: 32px;
    padding: 0;
    border-radius: 50%;
    background-color: var(--primary-grey_5);
}

.toolbar-btn:hover:not(:disabled) {
    background-color: var(--primary-grey_4);
}

.toolbar-btn:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

.toolbar-btn.danger-btn:hover:not(:disabled) {
    background-color: var(--primary-red);
    color: #fff;
}

.reminders-list {
    flex: 1;
    overflow-y: auto;
}

.no-reminders {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 100%;
    color: var(--primary-grey_2);
}

.reminder-item {
    display: flex;
    align-items: flex-start;
    padding: 16px;
    background-color: #f6f6f6;
    border-radius: 8px;
    margin-bottom: 12px;
    border: 1px solid #eee;
    border-left: 4px solid #ccc;
    cursor: pointer;
    transition: 0.3s all ease;
}

.reminder-item:hover {
    background-color: #fafafa;
}

.reminder-item.unread {
    background-color: #f0f7ff;
}

.reminder-item.priority-0 {
    border-left-color: #ccc;
}

.reminder-item.priority-1 {
    border-left-color: #007bff;
}

.reminder-item.priority-2 {
    border-left-color: #ff4757;
    background-color: #fff5f5;
}

.reminder-item.priority-2.unread {
    background-color: #ffebee;
}


.priority-badge {
    display: inline-block;
    width: 12px;
    height: 12px;
    border-radius: 50%;
}

.priority-0 .priority-badge {
    background: #ccc;
}

.priority-1 .priority-badge {
    background: #007bff;
}

.priority-2 .priority-badge {
    background: #ff4757;
}

.reminder-info {
    flex: 1;
    min-width: 0;
}

.reminder-title {
    font-size: 15px;
    font-weight: 600;
    color: var(--primary-grey_1);
    margin-bottom: 6px;
}

.reminder-content {
    font-size: 14px;
    color: var(--primary-grey_2);
    margin-bottom: 6px;
    line-height: 1.5;
}

:deep(jump) {
    color: var(--primary-blue_3);
    cursor: pointer;
    text-decoration: none;
    transition: 0.2s all ease;
    display: inline;
}

:deep(jump:hover) {
    color: var(--primary-blue_2);
    text-decoration: underline;
}

.reminder-date {
    font-size: 12px;
    color: var(--primary-grey_3);
}

.reminder-actions {
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin-left: 8px;
}

.reminder-complete-btn {
    width: 24px;
    height: 24px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_3);
    cursor: pointer;
    font-size: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: 0.3s all ease;
    flex-shrink: 0;
}

.reminder-complete-btn.is-read {
    color: var(--primary-green);
    opacity: 0.5;
}

.reminder-complete-btn:hover {
    color: var(--primary-green);
    background-color: rgba(76, 175, 80, 0.1);
    border-radius: 50%;
}

.reminder-complete-btn.is-read:hover {
    color: var(--primary-green);
    opacity: 0.8;
}

.reminder-delete-btn {
    width: 24px;
    height: 24px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_3);
    cursor: pointer;
    font-size: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: 0.3s all ease;
    flex-shrink: 0;
}

.reminder-delete-btn:hover {
    color: var(--primary-red);
    background-color: rgba(244, 67, 54, 0.1);
    border-radius: 50%;
}

.friend-request-item {
    display: flex;
    align-items: center;
    padding: 16px;
    background-color: var(--primary-grey_6);
    border-radius: 8px;
    margin-bottom: 12px;
}

.request-avatar {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    object-fit: cover;
    margin-right: 12px;
}

.request-info {
    flex: 1;
}

.request-name {
    font-size: 16px;
    font-weight: 500;
    color: var(--primary-grey_1);
    margin-bottom: 4px;
}

.request-message {
    font-size: 14px;
    color: var(--primary-grey_2);
}

.request-actions {
    display: flex;
    gap: 8px;
}

.accept-btn,
.reject-btn {
    padding: 8px 16px;
    border: none;
    border-radius: 6px;
    font-size: 14px;
    cursor: pointer;
    transition: 0.3s all ease;
}

.accept-btn {
    background-color: var(--primary-blue_3);
    color: #fff;
}

.accept-btn:hover {
    background-color: var(--primary-blue_2);
}

.reject-btn {
    background-color: var(--primary-grey_5);
    color: var(--primary-grey_1);
}

.reject-btn:hover {
    background-color: var(--primary-grey_4);
}

/* 加载动画 */
.loading-spinner {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 40px 0;
}

.spinner-border {
    animation: spinner-border 0.75s linear infinite;
}

@keyframes spinner-border {
    0% {
        transform: rotate(0deg);
    }
    100% {
        transform: rotate(360deg);
    }
}

/* 聊天内容 */
.chat-content {
    display: flex;
    flex-direction: column;
    height: 100%;
}

.chat-header {
    display: flex;
    align-items: center;
    padding: 16px;
    border-bottom: 1px solid var(--primary-grey_5);
}

.header-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    object-fit: cover;
    margin-right: 12px;
}

.header-info {
    flex: 1;
}

.header-name {
    font-size: 16px;
    font-weight: 600;
    color: var(--primary-grey_1);
}

.header-status {
    font-size: 12px;
    color: var(--primary-grey_2);
}

.chat-settings-btn {
    width: 32px;
    height: 32px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_2);
    cursor: pointer;
    font-size: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: 0.3s all ease;
}

.chat-settings-btn:hover {
    color: var(--primary-blue_3);
    background-color: var(--primary-grey_6);
    border-radius: 50%;
}

.messages-container {
    flex: 1;
    overflow-y: auto;
    padding: 16px;
}

.load-more-loading {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 12px 0;
    font-size: 13px;
    color: var(--primary-grey_2);
}

.message-item {
    margin-bottom: 16px;
}

.system-message {
    display: flex;
    justify-content: center;
}

.system-message-content {
    padding: 8px 16px;
    background-color: var(--primary-grey_6);
    border-radius: 12px;
    font-size: 12px;
    color: var(--primary-grey_2);
}

.user-message {
    display: flex;
}

.user-message.self-message {
    flex-direction: row-reverse;
}

.message-bubble {
    display: flex;
    max-width: 70%;
}

.message-bubble.self-bubble {
    flex-direction: row-reverse;
    margin-left: 30%;
}

.message-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    object-fit: cover;
    margin: 0 8px;
    flex-shrink: 0;
    cursor: pointer;
}

.message-content-wrapper {
    display: flex;
    flex-direction: column;
    max-width: 100%;
    min-width: 0;
}
.self-message .message-content-wrapper {
    align-items: flex-end;
}


.message-sender-name {
    font-size: 12px;
    color: var(--primary-grey_2);
    margin-bottom: 4px;
}

.message-reference {
    padding: 8px 12px;
    background-color: var(--primary-grey_3);
    border-radius: 8px;
    margin-top: 8px;
    margin-bottom: 4px;
}

.reference-header {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 4px;
}

.reference-sender {
    font-size: 12px;
    font-weight: 500;
    color: #fff;
}

.reference-content {
    font-size: 13px;
    color: var(--primary-grey_1);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.self-bubble .reference-content {
    color: rgba(255, 255, 255, 0.9);
}

.reference-image img {
    max-width: 100px;
    max-height: 70px;
    border-radius: 4px;
    object-fit: cover;
    display: block;
}

.reference-video video {
    max-width: 140px;
    max-height: 80px;
    border-radius: 4px;
    display: block;
}

.reference-highlight {
    animation: referencePulse 0.5s ease-in-out 3;
}

@keyframes referencePulse {
    0%, 100% {
        background-color: transparent;
    }
    50% {
        background-color: var(--primary-blue_7);
    }
}

.message-text {
    padding: 10px 14px;
    background-color: var(--primary-grey_6);
    border-radius: 12px;
    font-size: 14px;
    color: var(--primary-grey_1);
    line-height: 1.4;
    width: fit-content;
    word-break: break-all;
}

.self-bubble .message-text {
    background-color: var(--primary-blue_3);
    color: #fff;
}

.message-time {
    font-size: 11px;
    color: var(--primary-grey_3);
    margin-top: 4px;
    text-align: right;
}

.self-bubble .message-time {
    text-align: left;
}

/* 图片消息 */
.message-image img {
    max-width: 200px;
    max-height: 200px;
    border-radius: 8px;
}

/* 视频消息 */
.message-video video {
    max-width: 240px;
    max-height: 240px;
    border-radius: 8px;
}

/* 文件消息 */
.message-file {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 14px;
    background-color: var(--primary-grey_6);
    border-radius: 8px;
    transition: 0.2s all ease;
}

.message-file:hover {
    background-color: var(--primary-grey_5);
}

.message-file .iconfont {
    font-size: 24px;
    color: var(--primary-blue_3);
}

/* 已删除消息 */
.message-deleted {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 14px;
    background-color: var(--primary-grey_6);
    border-radius: 8px;
    color: var(--primary-grey_3);
    font-size: 14px;
}

.message-deleted .iconfont {
    font-size: 16px;
    color: var(--primary-grey_3);
}

.message-file a {
    color: var(--primary-blue_3);
    text-decoration: none;
    font-size: 14px;
}

.message-file a:hover {
    text-decoration: underline;
}

/* 输入区域 */
.input-area {
    display: flex;
    flex-direction: column;
    padding: 16px;
    border-top: 1px solid var(--primary-grey_5);
    gap: 8px;
}

.input-area-inner {
    display: flex;
    align-items: center;
    gap: 8px;
}

.char-count {
    font-size: 12px;
    color: var(--primary-grey_3);
    text-align: right;
    padding: 0 4px;
    transition: all 0.3s ease;
}

.char-count.near-limit {
    color: #ff9800;
}

.char-count.over-limit {
    color: #f44336;
    font-weight: bold;
}

.reference-input-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 12px;
    background-color: var(--primary-grey_6);
    border-radius: 8px;
    margin-bottom: 8px;
}

.reference-input-content {
    display: flex;
    align-items: center;
    gap: 8px;
    flex: 1;
}

.reference-input-content .iconfont {
    color: var(--primary-blue_3);
    font-size: 14px;
}

.reference-input-text {
    font-size: 13px;
    color: var(--primary-grey_1);
}

.reference-input-close {
    width: 24px;
    height: 24px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_2);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    transition: all 0.2s ease;
}

.reference-input-close:hover {
    background-color: var(--primary-grey_5);
    color: var(--primary-grey_1);
}

.emoji-btn {
    width: 36px;
    height: 36px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_2);
    cursor: pointer;
    font-size: 22px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: 0.3s all ease;
}

.emoji-btn:hover {
    color: var(--primary-blue_3);
}

.action-btn {
    width: 36px;
    height: 36px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_2);
    cursor: pointer;
    font-size: 22px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: 0.3s all ease;
}

.action-btn:hover {
    color: var(--primary-blue_3);
}

.message-input {
    flex: 1;
    min-height: 40px;
    max-height: 120px;
    padding: 8px 16px;
    border: 1px solid var(--primary-grey_4);
    border-radius: 20px;
    outline: none;
    font-size: 16px;
    transition: 0.3s all ease;
    resize: none;
    overflow-y: auto;
    line-height: 1.5;
    font-family: inherit;
}

.message-input:focus {
    border-color: var(--primary-blue_3);
    box-shadow: 0 0 4px var(--primary-blue_6);
}

.send-btn {
    padding: 0 20px;
    height: 40px;
    border: none;
    background-color: var(--primary-blue_3);
    color: #fff;
    border-radius: 20px;
    font-size: 14px;
    cursor: pointer;
    transition: 0.3s all ease;
    white-space: nowrap;
}

.send-btn:hover {
    background-color: var(--primary-blue_2);
}

/* Emoji选择器 */
.emoji-picker {
    position: absolute;
    bottom: 80px;
    left: 20px;
    max-height: 200px;
    background-color: #fff;
    border: 1px solid var(--primary-grey_4);
    border-radius: 8px;
    padding: 12px;
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    gap: 2px;
    overflow-y: auto;
    box-shadow: 0 4px 12px var(--primary-shadow);
    z-index: 10;
    overflow-x: hidden;
}

.emoji-item {
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    cursor: pointer;
    border-radius: 4px;
    transition: 0.2s all ease;
}

.emoji-item:hover {
    background-color: var(--primary-grey_6);
}

/* 操作面板 */
.action-panel {
    position: absolute;
    bottom: 80px;
    left: 20px;
    background-color: #fff;
    border: 1px solid var(--primary-grey_4);
    border-radius: 8px;
    padding: 12px;
    display: flex;
    gap: 8px;
    box-shadow: 0 4px 12px var(--primary-shadow);
    z-index: 10;
    animation: slideUp 0.2s ease-out;
}

@keyframes slideUp {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.action-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    transition: 0.3s all ease;
    padding: 8px;
    border-radius: 8px;
    width: 64px;
}

.action-item:hover {
    background-color: var(--primary-grey_6);
}

.action-icon {
    font-size: 28px;
    color: var(--primary-grey_1);
}

.action-label {
    font-size: 12px;
    color: var(--primary-grey_2);
}

/* 会话设置界面 */
.settings-section {
    margin-bottom: 24px;
}

.settings-section h4 {
    margin: 0 0 12px 0;
    font-size: 16px;
    font-weight: 600;
    color: var(--primary-grey_1);
}

.setting-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 0;
    border-bottom: 1px solid var(--primary-grey_6);
    height: 64px;
}

.setting-label {
    font-size: 14px;
    color: var(--primary-grey_1);
}

.setting-toggle {
    width: 48px;
    height: 24px;
    background-color: var(--primary-grey_4);
    border-radius: 12px;
    cursor: pointer;
    position: relative;
    transition: 0.3s all ease;
}

.setting-toggle.active {
    background-color: var(--primary-blue_3);
}

.toggle-knob {
    width: 20px;
    height: 20px;
    background-color: #fff;
    border-radius: 50%;
    position: absolute;
    top: 2px;
    left: 2px;
    transition: 0.3s all ease;
}

.setting-toggle.active .toggle-knob {
    left: 26px;
}

.group-name-edit {
    display: flex;
    gap: 8px;
    align-items: center;
}

.group-name-input {
    flex: 1;
    padding: 6px 12px;
    border: 1px solid var(--primary-grey_4);
    border-radius: 6px;
    outline: none;
    font-size: 14px;
    transition: 0.3s all ease;
}

.group-name-input:focus {
    border-color: var(--primary-blue_3);
    box-shadow: 0 0 4px var(--primary-blue_6);
}

.save-group-name-btn {
    padding: 6px 16px;
    border: none;
    background-color: var(--primary-blue_3);
    color: #fff;
    border-radius: 6px;
    font-size: 14px;
    cursor: pointer;
    transition: 0.3s all ease;
}

.save-group-name-btn:hover {
    background-color: var(--primary-blue_2);
}

.save-group-name-btn:disabled {
    background-color: var(--primary-grey_4);
    cursor: not-allowed;
}

.user-matrix {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.user-matrix-item {
    display: flex;
    align-items: center;
    padding: 12px;
    background-color: var(--primary-grey_6);
    border-radius: 8px;
    cursor: pointer;
    transition: 0.2s all ease;
}

.user-matrix-item:hover {
    background-color: var(--primary-grey_5);
}

.user-matrix-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    object-fit: cover;
    margin-right: 12px;
}

.user-matrix-info {
    flex: 1;
}

.user-matrix-name {
    font-size: 14px;
    font-weight: 500;
    color: var(--primary-grey_1);
    margin-bottom: 4px;
}

.user-matrix-role {
    font-size: 12px;
    color: var(--primary-grey_2);
}

.owner-badge {
    color: var(--primary-blue_3);
    font-weight: 600;
}

.user-matrix-actions {
    display: flex;
    gap: 8px;
}

.role-btn,
.kick-btn {
    padding: 6px 12px;
    border: none;
    border-radius: 4px;
    font-size: 12px;
    cursor: pointer;
    transition: 0.3s all ease;
}

.role-btn {
    background-color: var(--primary-grey_5);
    color: var(--primary-grey_1);
}

.role-btn.admin-btn {
    background-color: var(--primary-blue_3);
    color: #fff;
}

.role-btn:hover,
.kick-btn:hover {
    opacity: 0.8;
}

.kick-btn {
    background-color: var(--primary-red);
    color: #fff;
}

.danger-section {
    margin-top: 32px;
}

.danger-btn {
    width: 100%;
    padding: 12px;
    border: none;
    background-color: var(--primary-red);
    color: #fff;
    border-radius: 8px;
    font-size: 14px;
    cursor: pointer;
    transition: 0.3s all ease;
}

.danger-btn:hover {
    background-color: #d32f2f;
}

/* 右键菜单 */
.context-menu {
    position: fixed;
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    padding: 0;
    min-width: 120px;
    z-index: 1001;
    animation: fadeIn 0.15s ease;
    overflow: hidden;
}

.context-menu-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 16px;
    cursor: pointer;
    transition: 0.2s all ease;
    font-size: 14px;
    color: var(--primary-grey_1);
}

.context-menu-item:hover {
    background-color: var(--primary-grey_6);
}

.context-menu-item.danger {
    color: var(--primary-red);
}

.context-menu-item.danger:hover {
    background-color: var(--primary-red);
    color: #fff;
}

.context-menu-item .iconfont {
    font-size: 16px;
}

/* 响应式设计 */
@media (max-width: 768px) {
    .chat-list {
        width: 100%;
        position: absolute;
        left: 0;
        top: 0;
        height: 100%;
        z-index: 2;
        transition: transform 0.3s ease;
    }

    .chat-list.mobile-hidden {
        transform: translateX(-100%);
    }

    .chat-box {
        width: 100%;
        position: absolute;
        left: 0;
        top: 0;
        height: 100%;
        z-index: 1;
        transform: translateX(100%);
        transition: transform 0.3s ease;
    }

    .chat-box.mobile-open {
        transform: translateX(0);
        z-index: 3;
    }

    .mobile-back-btn {
        display: flex;
    }

    .message-bubble {
        max-width: 85%;
    }
    .chat-header {
        padding-left: 72px;
    }
}

/* 创建群聊按钮 */
.create-group-btn {
    width: 40px;
    height: 40px;
    border: none;
    background-color: #fff;
    border: dashed 2px var(--primary-blue_3);
    color: var(--primary-blue_3);
    border-radius: 4px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    transition: 0.3s all ease;
}

.create-group-btn:hover {
    border: solid 2px var(--primary-blue_3);
    color: #fff;
    background-color: var(--primary-blue_3);
}

.invite-btn {
    width: 40px;
    height: 40px;
    border: none;
    background-color: #fff;
    border: dashed 2px var(--primary-blue_3);
    color: var(--primary-blue_3);
    border-radius: 4px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    transition: 0.3s all ease;
}

.invite-btn:hover {
    border: solid 2px var(--primary-blue_3);
    color: #fff;
    background-color: var(--primary-blue_3);
}

/* 创建群聊弹窗 */
.create-group-modal {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-color: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 1001;
    animation: fadeIn 0.2s ease;
}

.create-group-modal-content {
    background-color: #fff;
    border-radius: 12px;
    width: 90%;
    max-width: 450px;
    max-height: 80vh;
    display: flex;
    flex-direction: column;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
}

.create-group-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 20px;
    border-bottom: 1px solid var(--primary-grey_4);
}

.create-group-header h3 {
    font-size: 18px;
    font-weight: 600;
    color: var(--primary-grey_1);
    margin: 0;
}

.create-group-body {
    flex: 1;
    overflow-y: auto;
    padding: 16px;
}

.friends-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.friend-item {
    display: flex;
    align-items: center;
    padding: 12px;
    border-radius: 8px;
    cursor: pointer;
    transition: 0.2s all ease;
    position: relative;
}

.friend-item:hover {
    background-color: var(--primary-grey_6);
}

.friend-item.selected {
    background-color: var(--primary-blue_6);
}

.friend-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    object-fit: cover;
    margin-right: 12px;
}

.friend-info {
    flex: 1;
}

.friend-name {
    font-size: 14px;
    font-weight: 500;
    color: var(--primary-grey_1);
}

.friend-check {
    width: 24px;
    height: 24px;
    background-color: var(--primary-blue_3);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    font-size: 14px;
}

.no-friends {
    text-align: center;
    padding: 40px 20px;
    color: var(--primary-grey_2);
}

.create-group-footer {
    display: flex;
    gap: 12px;
    padding: 16px 20px;
    border-top: 1px solid var(--primary-grey_4);
}

.cancel-btn,
.confirm-btn {
    flex: 1;
    padding: 12px;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    cursor: pointer;
    transition: 0.3s all ease;
}

.cancel-btn {
    background-color: var(--primary-grey_5);
    color: var(--primary-grey_1);
}

.cancel-btn:hover {
    background-color: var(--primary-grey_4);
}

.confirm-btn {
    background-color: var(--primary-blue_3);
    color: #fff;
}

.confirm-btn:hover {
    background-color: var(--primary-blue_2);
}

.confirm-btn:disabled {
    background-color: var(--primary-grey_4);
    cursor: not-allowed;
}
</style>