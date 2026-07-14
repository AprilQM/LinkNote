<template>
  <div class="notice-container">
    <div class="notice-header">
      <h2>通知中心</h2>
      <div class="header-actions">
        <span class="unread-count" v-if="notificationStore.unreadCount > 0">
          {{ notificationStore.unreadCount }} 条未读
        </span>
        <button @click="markAllAsRead" class="mark-all-btn" v-if="notificationStore.unreadCount > 0">
          全部标为已读
        </button>
      </div>
    </div>

    <div class="connection-status" :class="{ connected: notificationStore.isConnected }">
      {{ notificationStore.isConnected ? "已连接" : "未连接" }}
    </div>

    <div class="notice-list">
      <div v-if="notificationStore.notifications.length === 0" class="empty-state">
        <p>暂无通知</p>
      </div>
      
      <div 
        v-for="notification in notificationStore.notifications" 
        :key="notification.id"
        class="notice-item"
        :class="{ 
          unread: !notification.is_read,
          priority: notification.priority 
        }"
        @click="markAsRead(notification.id)"
      >
        <div class="notice-icon">
          <span class="priority-badge" :class="'priority-' + notification.priority">
            {{ priorityText(notification.priority) }}
          </span>
        </div>

        <div class="notice-content">
          <div class="notice-header-info">
            <h3 class="notice-title">{{ notification.title }}</h3>
            <span class="notice-time">{{ formatTime(notification.created_at) }}</span>
          </div>
          
          <div class="notice-details" v-if="notification.content">
            <p v-html="notification.content"></p>
          </div>
        </div>

        <div class="notice-status">
          <span v-if="!notification.is_read" class="unread-dot"></span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useNotice } from "@/stores/useNoticeStore"

const notificationStore = useNotice()

function markAsRead(notificationId) {
  notificationStore.markAsRead(notificationId)
}

function markAllAsRead() {
  notificationStore.markAllAsRead()
}

function priorityText(priority) {
  const texts = { 0: "忽略", 1: "正常", 2: "紧急" }
  return texts[priority] || "正常"
}

function formatTime(timestamp) {
  const date = new Date(timestamp * 1000)
  const now = new Date()
  const diff = (now - date) / 1000

  if (diff < 60) return "刚刚"
  if (diff < 3600) return `${Math.floor(diff / 60)} 分钟前`
  if (diff < 86400) return `${Math.floor(diff / 3600)} 小时前`
  if (diff < 604800) return `${Math.floor(diff / 86400)} 天前`
  
  return date.toLocaleDateString("zh-CN")
}
</script>

<style scoped>
.notice-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.notice-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #eee;
}

.notice-header h2 {
  margin: 0;
  font-size: 24px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 15px;
}

.unread-count {
  background: #ff4757;
  color: white;
  padding: 5px 12px;
  border-radius: 12px;
  font-size: 14px;
}

.mark-all-btn {
  background: #007bff;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
}

.mark-all-btn:hover {
  background: #0056b3;
}

.connection-status {
  padding: 8px 12px;
  border-radius: 6px;
  background: #ff4757;
  color: white;
  text-align: center;
  margin-bottom: 20px;
  font-size: 14px;
}

.connection-status.connected {
  background: #2ed573;
}

.notice-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: #999;
}

.notice-item {
  display: flex;
  gap: 15px;
  padding: 15px;
  background: white;
  border-radius: 8px;
  border: 1px solid #eee;
  cursor: pointer;
  transition: all 0.3s;
}

.notice-item:hover {
  background: #f8f9fa;
}

.notice-item.unread {
  background: #f0f7ff;
  border-left: 4px solid #007bff;
}

.notice-item.priority-0 {
  border-left-color: #ccc;
}

.notice-item.priority-1 {
  border-left-color: #007bff;
}

.notice-item.priority-2 {
  border-left-color: #ff4757;
  background: #fff5f5;
}

.notice-icon {
  flex-shrink: 0;
}

.priority-badge {
  display: inline-block;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: bold;
}

.priority-0 .priority-badge {
  background: #f1f2f6;
  color: #747d8c;
}

.priority-1 .priority-badge {
  background: #e3f2fd;
  color: #1976d2;
}

.priority-2 .priority-badge {
  background: #ffebee;
  color: #d32f2f;
}

.notice-content {
  flex: 1;
}

.notice-header-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.notice-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
}

.notice-time {
  font-size: 12px;
  color: #999;
}

.notice-details {
  font-size: 14px;
  color: #666;
  line-height: 1.6;
}

.notice-details p {
  margin: 4px 0;
}

.notice-status {
  flex-shrink: 0;
  display: flex;
  align-items: center;
}

.unread-dot {
  width: 10px;
  height: 10px;
  background: #007bff;
  border-radius: 50%;
}
</style>