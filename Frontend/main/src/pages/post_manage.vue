<template>
    <Loading text="加载帖子管理中" v-if="showLoading"/>
    <div class="post-manage" v-if="!showLoading">
        <div class="header">
            <h2>帖子管理</h2>
        </div>

        <div class="status-tabs">
            <button
                v-for="tab in statusTabs"
                :key="tab.value"
                :class="['tab-button', { active: currentStatus === tab.value }]"
                @click="changeStatus(tab.value)"
            >
                {{ tab.label }}
                <span v-if="tab.value !== -1 && counts[tab.value] !== undefined" class="count">
                    {{ counts[tab.value] }}
                </span>
            </button>
        </div>

        <div class="posts-container">
            <div v-if="loading" class="loading-state">
                <div class="spinner-border" role="status">
                    <span class="visually-hidden">加载中...</span>
                </div>
                <span>加载中...</span>
            </div>
            <div v-else-if="posts.length === 0" class="empty-state">
                <p>暂无帖子</p>
            </div>
            <div v-else class="posts-list">
                <div
                    v-for="post in posts"
                    :key="post.id"
                    class="post-item"
                >
                    <div class="post-cover" @click="viewPost(post.id)">
                        <img
                            :src="getCoverUrl(post)"
                            :alt="post.content?.postTitle || '帖子封面'"
                            loading="lazy"
                        />
                    </div>
                    <div class="post-info">
                        <h3 class="post-title" @click="viewPost(post.id)">{{ JSON.parse(post.content).postTitle || '无标题' }}</h3>
                        <div class="post-meta">
                            <span class="post-status" :class="getStatusClass(post.status)">
                                {{ getStatusText(post.status) }}
                            </span>
                            <span class="post-time">{{ formatTime(post.create_at) }}</span>
                        </div>
                        <div class="post-actions">
                            <button
                                v-if="canChangeStatus(post.status, 2)"
                                class="action-btn btn-offline"
                                @click="updateStatus(post.id, 2)"
                                title="下架"
                            >
                                下架
                            </button>
                            <button
                                v-if="canChangeStatus(post.status, 0)"
                                class="action-btn btn-pending"
                                @click="updateStatus(post.id, 0)"
                                :title="post.status === 2 ? '重新上架（需要审核）' : '重新审核（需要审核）'"
                            >
                                {{ post.status === 2 ? '重新上架' : '重新审核' }}
                            </button>
                            <button
                                class="action-btn btn-edit"
                                @click="editPost(post.id)"
                                title="编辑"
                            >
                                编辑
                            </button>
                            <button
                                class="action-btn btn-delete"
                                @click="deletePost(post.id)"
                                title="删除"
                            >
                                删除
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <div v-if="hasMore && !loading" class="load-more">
                <button class="btn-load-more" @click="loadMore">
                    加载更多
                </button>
            </div>
        </div>
    </div>
    <Confirm
        v-model:visible="confirmVisible"
        :title="confirmTitle"
        :content="confirmContent"
        :yes-callback="confirmYesCallback"
        :no-callback="confirmNoCallback"
    />
</template>

<script setup>
import Loading from "@/components/loading.vue";
import Confirm from "@/components/confirm.vue";
import { useUrlUtil } from "@/utils/urlUtil.js";
import { useUser } from "@/stores/useUserStore";
import { useTip } from "@/stores/useTipStore";
import { ref, reactive, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();
const { jumpToPage, apiAjax } = useUrlUtil(route, router);
const User = useUser();
const Tip = useTip();

const showLoading = ref(true);
const loading = ref(false);
const posts = reactive([]);
const currentStatus = ref(-1);
const confirmVisible = ref(false);
const confirmTitle = ref('');
const confirmContent = ref('');
const confirmYesCallback = ref(null);
const confirmNoCallback = ref(null);
let pendingDeletePostId = null;
const skip = ref(0);
const limit = ref(20);
const total = ref(0);
const hasMore = ref(false);
const counts = reactive({ 0: 0, 1: 0, 2: 0, 3: 0 });

const statusTabs = [
    { label: "全部", value: -1 },
    { label: "审核中", value: 0 },
    { label: "审核未通过", value: 1 },
    { label: "下架", value: 2 },
    { label: "审核通过", value: 3 },
];

function apiRequest(method, url, data = {}) {
    return new Promise((resolve, reject) => {
        apiAjax(method, url, data, resolve, reject);
    });
}

function getCoverUrl(post) {
    const cover = JSON.parse(post.content).componentList?.[0]?.content?.web_id;
    return cover ? `/api/file/compressed/${cover}?max_size_kb=128` : '/api/file/default_background';
}

function getStatusText(status) {
    const statusMap = {
        0: "审核中",
        1: "审核未通过",
        2: "下架",
        3: "审核通过"
    };
    return statusMap[status] || "未知";
}

function getStatusClass(status) {
    const classMap = {
        0: "status-pending",
        1: "status-rejected",
        2: "status-offline",
        3: "status-approved"
    };
    return classMap[status] || "";
}

function formatTime(timestamp) {
    if (!timestamp) return "";
    const date = new Date(timestamp * 1000);
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const hours = String(date.getHours()).padStart(2, '0');
    const minutes = String(date.getMinutes()).padStart(2, '0');
    return `${year}-${month}-${day} ${hours}:${minutes}`;
}

function canChangeStatus(currentStatus, targetStatus) {
    // 所有人看到的界面和按钮都一样
    // 具体的权限由后端接口控制
    return currentStatus !== targetStatus;
}

async function loadPosts() {
    if (loading.value) return;
    loading.value = true;

    try {
        const res = await apiRequest("GET", "/api/post/manage/list", {
            status: currentStatus.value,
            skip: skip.value,
            limit: limit.value
        });

        if (res.data && res.data.posts) {
            posts.push(...res.data.posts);
            total.value = res.data.total || 0;
            skip.value += res.data.posts.length;
            hasMore.value = skip.value < total.value;

            if (currentStatus.value === -1) {
                calculateCounts();
            }
        }
    } catch (err) {
        console.error("加载帖子失败:", err);
        Tip.addTip("error", "加载帖子失败，请稍后再试");
    } finally {
        loading.value = false;
    }
}

function calculateCounts() {
    counts[0] = 0;
    counts[1] = 0;
    counts[2] = 0;
    counts[3] = 0;

    posts.forEach(post => {
        if (counts[post.status] !== undefined) {
            counts[post.status]++;
        }
    });
}

async function changeStatus(status) {
    if (currentStatus.value === status) return;
    
    currentStatus.value = status;
    posts.length = 0;
    skip.value = 0;
    total.value = 0;
    hasMore.value = false;
    
    await loadPosts();
}

async function loadMore() {
    await loadPosts();
}

async function updateStatus(postId, newStatus) {
    try {
        await apiRequest("PUT", "/api/post/manage/status", {
            post_id: postId,
            status: newStatus
        });
        
        Tip.addTip("success", "状态更新成功");
        
        const postIndex = posts.findIndex(p => p.id === postId);
        if (postIndex !== -1) {
            posts[postIndex].status = newStatus;
            calculateCounts();
        }
    } catch (err) {
        console.error("更新状态失败:", err);
        Tip.addTip("error", err.response?.data?.detail || "更新状态失败");
    }
}

async function deletePost(postId) {
    pendingDeletePostId = postId;
    confirmTitle.value = "删除确认";
    confirmContent.value = "确定要删除这个帖子吗？此操作不可恢复。";
    confirmYesCallback.value = async () => {
        try {
            await apiRequest("DELETE", `/api/post/manage/${pendingDeletePostId}`);
            
            Tip.addTip("success", "删除成功");
            
            const postIndex = posts.findIndex(p => p.id === pendingDeletePostId);
            if (postIndex !== -1) {
                posts.splice(postIndex, 1);
                total.value--;
                calculateCounts();
            }
        } catch (err) {
            console.error("删除失败:", err);
            Tip.addTip("error", err.response?.data?.detail || "删除失败");
        }
        pendingDeletePostId = null;
    };
    confirmNoCallback.value = () => {
        pendingDeletePostId = null;
    };
    confirmVisible.value = true;
}

function viewPost(postId) {
    jumpToPage(`/post/${postId}`);
}

function editPost(postId) {
    jumpToPage(`/edit/${postId}`);
}

onMounted(async () => {
    await loadPosts();
    showLoading.value = false;
});
</script>

<style scoped>
.post-manage {
    width: 100%;
    height: 100%;
    padding: 24px;
    overflow-y: auto;
    background-color: transparent;
    animation: show-content 0.3s ease-in-out;
}
@keyframes show-content {
    0%{
        opacity: 0;
        transform: translateY(12px);
    }
    100%{
        opacity: 1;
        transform: translateY(0);
    }
}

.header {
    margin-bottom: 24px;
}

.header h2 {
    font-size: 24px;
    font-weight: bold;
    color: var(--primary-grey_1);
    margin: 0;
}

.status-tabs {
    display: flex;
    gap: 8px;
    margin-bottom: 24px;
    flex-wrap: wrap;
}

.tab-button {
    padding: 8px 16px;
    border: none;
    border-radius: 8px;
    background-color: var(--primary-grey_6);
    color: var(--primary-grey_2);
    font-size: 14px;
    cursor: pointer;
    transition: all 0.3s ease;
    display: flex;
    align-items: center;
    gap: 4px;
}

.tab-button:hover {
    background-color: var(--primary-grey_5);
}

.tab-button.active {
    background-color: var(--primary-blue_1);
    color: #fff;
}

.tab-button .count {
    background-color: rgba(255, 255, 255, 0.2);
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 12px;
}

.posts-container {
    min-height: 400px;
}

.loading-state,
.empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 48px;
    color: var(--primary-grey_3);
}

.loading-state .spinner-border {
    color: var(--primary-blue_1);
    margin-bottom: 16px;
}

.posts-list {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.post-item {
    display: flex;
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 0 4px var(--primary-shadow);
    padding: 16px;
    gap: 16px;
    transition: box-shadow 0.3s ease;
}

.post-item:hover {
    box-shadow: 0 2px 8px var(--primary-shadow);
}

.post-cover {
    width: 120px;
    height: 120px;
    flex-shrink: 0;
    border-radius: 4px;
    overflow: hidden;
    cursor: pointer;
    background-color: var(--primary-grey_6);
}

.post-cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.post-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-width: 0;
}

.post-title {
    font-size: 16px;
    font-weight: bold;
    color: var(--primary-grey_1);
    margin: 0 0 8px 0;
    cursor: pointer;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.post-title:hover {
    color: var(--primary-blue_1);
}

.post-meta {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
    font-size: 13px;
}

.post-status {
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: 500;
}

.status-pending {
    background-color: var(--secondary-orange_7);
    color: var(--secondary-orange_1);
}

.status-rejected {
    background-color: #fee2e2;
    color: #dc2626;
}

.status-offline {
    background-color: var(--primary-grey_6);
    color: var(--primary-grey_2);
}

.status-approved {
    background-color: var(--primary-blue_7);
    color: var(--primary-blue_1);
}

.post-time {
    color: var(--primary-grey_3);
}

.post-actions {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: auto;
}

.action-btn {
    padding: 6px 12px;
    border: none;
    border-radius: 4px;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.3s ease;
}

.action-btn:hover {
    opacity: 0.8;
}

.btn-approve {
    background-color: var(--primary-blue_1);
    color: #fff;
}

.btn-reject {
    background-color: #dc2626;
    color: #fff;
}

.btn-offline {
    background-color: var(--primary-grey_5);
    color: var(--primary-grey_1);
}

.btn-pending {
    background-color: var(--secondary-orange_1);
    color: #fff;
}

.btn-delete {
    background-color: #fff;
    color: #dc2626;
    border: 1px solid #dc2626;
}

.btn-delete:hover {
    background-color: #dc2626;
    color: #fff;
}

.btn-edit {
    background-color: var(--primary-blue_1);
    color: #fff;
}

.btn-edit:hover {
    background-color: var(--primary-blue_2);
}

.load-more {
    display: flex;
    justify-content: center;
    padding: 24px;
}

.btn-load-more {
    padding: 10px 32px;
    border: none;
    border-radius: 8px;
    background-color: var(--primary-blue_1);
    color: #fff;
    font-size: 14px;
    cursor: pointer;
    transition: all 0.3s ease;
}

.btn-load-more:hover {
    background-color: var(--primary-blue_2);
}

@media screen and (max-width: 768px) {
    .post-manage {
        padding: 16px;
    }

    .post-item {
        flex-direction: column;
    }

    .post-cover {
        width: 100%;
        height: 200px;
    }

    .post-actions {
        justify-content: flex-start;
    }

    .status-tabs {
        gap: 4px;
    }

    .tab-button {
        padding: 6px 12px;
        font-size: 13px;
    }
}
</style>