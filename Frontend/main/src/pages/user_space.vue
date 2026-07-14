<template>
    <Loading text="渲染用户空间中" v-if="showLoading"/>
    <div class="bg">
        <div v-if="!showLoading" :class="['view-content', showUserInfo.can_edit ? 'can_edit' : '']">
            <div class="backgound-in-pe">
                <img :src="showUserInfo.background" @click="showUserInfo.can_edit ? jumpToPage('/cut?type=background') : ''">
            </div>
            <div class="user-info">
                <div class="avatar" @click="showUserInfo.can_edit ? jumpToPage('/cut?type=avatar') : ''">
                    <img :src="showUserInfo.avatar" :alt="showUserInfo.username">
                </div>
                <div class="username-level">
                    <h6>{{ showUserInfo.username }}</h6>
                    <div class="level-img">
                    <LevelSVG :experience="showUserInfo.experience"/>
                    </div>
                </div>
                <div class="level-bar">
                    <LevelBar :experience="showUserInfo.experience"/>
                </div>
                <span class="slogan">{{ showUserInfo.slogan }}</span>
                <div class="tags" v-show="showUserInfo.is_admin || showUserInfo.is_ban || showUserInfo.tags.length > 0">
                    <div v-if="showUserInfo.is_admin" style="background-color: #EACD60">管理员</div>
                    <div v-if="showUserInfo.is_ban" style="background-color: #919CA8">封禁</div>
                    <div v-for="tag in showUserInfo.tags" :style="{
                        backgroundColor: tag.tag_color
                    }">{{ tag.tag_name }}</div>
                </div>
                <div class="action-buttons">
                    <button :class="['checkin-btn', {
                        'can-check-in': user.can_check_in,
                        'can_edit': showUserInfo.can_edit
                    }]" @click="handleCheckIn">{{ user.can_check_in ? "签 到" : "已签到" }}</button>
                    <div class="other-buttons">
                        <button :class="['action-btn', {
                            'can_edit': !showUserInfo.can_edit
                        }]" @click="sendFriendRequest" style="--content: '添加好友'">
                            <span class="iconfont icon-friendadd"></span>
                        </button>
                        <button :class="['action-btn', {
                            'can_edit': showUserInfo.can_edit
                        }]" @click="handleSetting" style="--content: '设置'">
                            <span class="iconfont icon-setting"></span>
                        </button>
                        <button :class="['action-btn', {
                            'can_edit': showUserInfo.can_edit
                        }]" @click="handleLogout" style="--content: '退出登录'">
                            <span class="iconfont icon-exit"></span>
                        </button>
                    </div>
                </div>
            </div>
            <div class="user-actions">
                <div class="backgound-in-pc">
                    <img :src="showUserInfo.background" @click="showUserInfo.can_edit ? jumpToPage('/cut?type=background') : ''">
                </div>
                <div class="forum-info">
                    <h4>发布的帖子 <span class="manage-btn" @click="jumpToPage('/post_manage')" v-if="showUserInfo.can_edit">管理帖子 ></span></h4>
                    <div class="posts-container">
                        <div v-if="loadingMyPosts" class="posts-loading">
                            <div class="spinner-border spinner-border-sm" role="status">
                                <span class="visually-hidden">加载中...</span>
                            </div>
                            <span class="loading-text-sm">加载中</span>
                        </div>
                        <div v-else-if="myPosts.length === 0" class="empty-state">
                            <p>还没有发布过帖子</p>
                        </div>
                        <div 
                            v-else
                            class="posts-grid"
                        >
                            <div
                                v-for="(post, index) in myPosts"
                                :key="index"
                                class="post-item"
                                @click="jumpToPage('/post/' + post.id)"
                            >
                                <div class="post-image-wrapper">
                                    <img
                                        :src="post.cover"
                                        class="cover"
                                        loading="lazy"
                                    />
                                </div>
                                <p class="title">{{ post.title }}</p>
                                <div class="post-info">
                                    <div class="author">
                                        <img
                                            :src="post.author_avatar"
                                            class="author-avatar"
                                            loading="lazy"
                                        />
                                        <span class="author-name">{{ post.author }}</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    <h4>点赞的帖子</h4>
                    <div class="posts-container">
                        <div v-if="loadingLikedPosts" class="posts-loading">
                            <div class="spinner-border spinner-border-sm" role="status">
                                <span class="visually-hidden">加载中...</span>
                            </div>
                            <span class="loading-text-sm">加载中</span>
                        </div>
                        <div v-else-if="likedPosts.length === 0" class="empty-state">
                            <p>还没有点赞过帖子</p>
                        </div>
                        <div 
                            v-else
                            class="posts-grid"
                        >
                            <div
                                v-for="(post, index) in likedPosts"
                                :key="index"
                                class="post-item"
                                @click="jumpToPage('/post/' + post.id)"
                            >
                                <div class="post-image-wrapper">
                                    <img
                                        :src="post.cover"
                                        class="cover"
                                        loading="lazy"
                                    />
                                </div>
                                <p class="title">{{ post.title }}</p>
                                <div class="post-info">
                                    <div class="author">
                                        <img
                                            :src="post.author_avatar"
                                            class="author-avatar"
                                            loading="lazy"
                                        />
                                        <span class="author-name">{{ post.author }}</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import Loading from "@/components/loading.vue";
import { useUser } from "@/stores/useUserStore"
import { useUrlUtil } from "@/utils/urlUtil.js"
import { ref, reactive, onMounted, nextTick, onUnmounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import LevelSVG from "@/components/level/levelSVG.vue"
import LevelBar from "@/components/level/levelBar.vue"
import { useTip } from "@/stores/useTipStore"
import { throttle } from "lodash"
// 图标
import { loadIconFont } from "@/utils/iconManager"
import "@/assets/icon/user_space/iconfont.css"
loadIconFont('user_space', '/src/assets/icon/user_space/iconfont.css')

const user = useUser()
const Tip = useTip()
const showLoading = ref(true)

const route = useRoute()
const router = useRouter()
const { jumpToPage, apiAjax } = useUrlUtil(route, router)


function apiRequest(method, url, data = {}) {
    return new Promise((resolve, reject) => {
        apiAjax(method, url, data, resolve, reject);
    });
}

let showUserInfo = reactive({
    "id": 0,
    "username": "加载中。。",
    "is_admin": false,
    "is_ban": false,
    "avatar": "/api/file/default_avatar",
    "background": "/api/file/default_background",
    "slogan": "加载中。。",
    "can_edit": true,
    "tags": [],
    "experience": 0
});

const myPosts = reactive([]);
const loadingMyPosts = ref(false);
const myPostsSkip = ref(0);
const myPostsHasMore = ref(true);
const myPostsTipText = ref("暂无更多帖子");

const likedPosts = reactive([]);
const loadingLikedPosts = ref(false);
const likedPostsSkip = ref(0);
const likedPostsHasMore = ref(true);
const likedPostsTipText = ref("暂无更多帖子");

// === 常量 ===
const PAGE_SIZE = 20;

// === 获取发布的帖子 ===
async function getMyPosts() {
    if (loadingMyPosts.value || !myPostsHasMore.value) return;
    loadingMyPosts.value = true;

    try {
        const userId = showUserInfo.id;
        
        // 使用后端专用接口获取用户发布的帖子
        const res = await apiRequest("GET", `/api/user/post/create/${userId}`);
        
        let postsList = [];
        if (res.data && res.data.posts) {
            // 直接使用后端返回的数据结构
            postsList = res.data.posts.map(post => ({
                id: post.id,
                title: post.title,
                cover: post.cover,
                author: post.author,
                author_avatar: post.author_avatar
            }));
        }
        
        // 分页
        const start = myPostsSkip.value;
        const end = start + PAGE_SIZE;
        const paginatedPosts = postsList.slice(start, end);

        if (paginatedPosts.length === 0) {
            myPostsHasMore.value = false;
            myPostsTipText.value = "暂无更多帖子";
        } else {
            myPosts.push(...paginatedPosts);
            myPostsSkip.value += paginatedPosts.length;
            myPostsHasMore.value = end < postsList.length;
            myPostsTipText.value = myPostsHasMore.value ? "加载更多中..." : "暂无更多帖子";
        }
    } catch (err) {
        console.error("获取发布的帖子失败:", err);
        Tip.addTip("error", "获取帖子失败，请稍后再试");
    } finally {
        loadingMyPosts.value = false;
    }
}

// === 获取点赞的帖子 ===
async function getLikedPosts() {
    if (loadingLikedPosts.value || !likedPostsHasMore.value) return;
    loadingLikedPosts.value = true;

    try {
        const userId = showUserInfo.id;
        
        // 使用后端专用接口获取用户点赞的帖子
        const res = await apiRequest("GET", `/api/user/post/like/${userId}`);
        
        let postsList = [];
        if (res.data && res.data.posts) {
            // 直接使用后端返回的数据结构
            postsList = res.data.posts.map(post => ({
                id: post.id,
                title: post.title,
                cover: post.cover,
                author: post.author,
                author_avatar: post.author_avatar
            }));
        }
        
        // 分页
        const start = likedPostsSkip.value;
        const end = start + PAGE_SIZE;
        const paginatedPosts = postsList.slice(start, end);

        if (paginatedPosts.length === 0) {
            likedPostsHasMore.value = false;
            likedPostsTipText.value = "暂无更多帖子";
        } else {
            likedPosts.push(...paginatedPosts);
            likedPostsSkip.value += paginatedPosts.length;
            likedPostsHasMore.value = end < postsList.length;
            likedPostsTipText.value = likedPostsHasMore.value ? "加载更多中..." : "暂无更多帖子";
        }
    } catch (err) {
        console.error("获取点赞的帖子失败:", err);
        Tip.addTip("error", "获取帖子失败，请稍后再试");
    } finally {
        loadingLikedPosts.value = false;
    }
}

// === 初始化 ===
async function init() {
    const userId = route.params.user_id ? parseInt(route.params.user_id) : user.id;

    const loadImage = (src) => {
        return new Promise((resolve) => {
        if (!src) return resolve();
        const img = new Image();
        img.onload = () => resolve();
        img.onerror = () => resolve();
        img.src = src;
        });
    };

    try {
        const userInfoRes = await apiRequest("GET", `/api/user/${userId}`);
        for (const key in userInfoRes.data) {
            showUserInfo[key] = userInfoRes.data[key];
        }

        if (userId !== user.id) {
            showUserInfo.can_edit = false;
        }

        // 并行加载标签和图片
        const [tagRes] = await Promise.all([
            apiRequest("GET", "/api/tag/user_list", { user_id: userId }),
            loadImage(showUserInfo.avatar),
            loadImage(showUserInfo.background)
        ]);

        showUserInfo.tags = tagRes.data.tags;
        showLoading.value = false;

        // 加载帖子数据
        await Promise.all([
            getMyPosts(),
            getLikedPosts()
        ]);
    } catch (err) {
        console.error("加载失败:", err);
        Tip.addTip("error", err.response?.data?.detail || "内容加载异常");
        showLoading.value = false;
    }
}

onMounted(() => {
    init();
});

// 签到
function handleCheckIn() {
    if (!user.can_check_in) {
        return
    }
    apiAjax(
        "POST",
        "/api/user/check_in",
        {},
        function (res) {
            user.can_check_in = false
        },
        function (err) {
            Tip.addTip("error", err.response?.data?.detail || "签到失败");
        }
    )
}


// 设置
function handleSetting() {
    jumpToPage("/settings");
}

// 退出登录
function handleLogout() {
    user.logout();
    jumpToPage("/forum");
}

function sendFriendRequest() {
    if (!showUserInfo || !showUserInfo.id) {
        Tip.addTip("error", "无法获取用户信息");
        return;
    }
    
    if (showUserInfo.id === user.id) {
        Tip.addTip("error", "不能添加自己为好友");
        return;
    }

    if (!showUserInfo.can_edit) {
        apiAjax(
            'POST',
            '/api/chat/request/create',
            {
                target_id: showUserInfo.id
            },
            function (res) {
                Tip.addTip("success", "好友请求已发送");
            },
            function (err) {
                Tip.addTip("error", err.response?.data?.detail || "发送好友请求失败");
            }
        )
    }
}



</script>

<style scoped>
    .bg{
        width: 100%;
        height: 100%;
        overflow-y: auto;
    }
    .posts-loading {
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 24px;
        gap: 8px;
    }
    .posts-loading .spinner-border {
        height: 32px;
        width: 32px;
        color: var(--primary-blue_1);
    }
    .loading-text-sm {
        color: var(--primary-grey_2);
        font-size: 14px;
    }
    .view-content{
        display: flex;
        flex-direction: row;
        padding: 8px;
        width: 100%;
        height: 100%;
        position: relative;
        animation: show-content 0.3s ease-in-out;
    }
    @media screen and (max-width: 768px) {
        .view-content{
            flex-direction: column;
            align-items: center;
            height: fit-content;
        }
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
    .user-info{
        width: 280px;
        height: 100%;
        background-color: #fff;
        box-shadow: 0 0 4px var(--primary-shadow);
        border-radius: 8px;
        display: flex;
        align-items: center;
        flex-direction: column;
        z-index: 50;
    }
    .avatar{
        width: 88px;
        height: 88px;
        border-radius: 50%;
        border: 2px solid var(--primary-grey_3);
        margin-top: 64px;
        cursor: pointer;
        position: relative;
        border-radius: 50%;
        overflow: hidden;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .avatar img{
        width: 100%;
        height: 100%;
    }
    .avatar::after{
        content: "更换头像";
        color: #fff;
        background-color: #000;
        opacity: 0;
        width: 100%;
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
        position: absolute;
        transition: 0.3s all ease;
    }
    .can_edit .avatar:hover::after{ 
        opacity: 0.5;
    }
    .username{
        margin-top: 16px;
        font-size: 20px;
    }
    .username-level {
        width: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 8px;
        margin-top: 16px;
    }
    .username-level h6 {
        font-weight: bold;
        margin: 0 16px 0 8px;
    }
    .level-img {
        width: 48px;
        margin-right: 8px;
    }
    .level-bar {
        width: calc(80% - 48px);
        display: flex;
        align-items: center;
        padding: 8px;
    }
    
    @media screen and (max-width: 768px) {
        .user-info{
            width: 100%;
            height: 500px;
            margin-top: 16px;
        }
        
        .level-bar {
            width: calc(60% - 48px);
        }
    }
    .slogan{
        font-size: 12px;
        color: var(--primary-grey_2);
        margin-top: 8px;
        field-sizing: content;
        text-align: center;
        outline: none;
        border: none;
        transition: 0.3s all ease;
        border-bottom: 1px solid;
        border-color: #fff;
        padding: 4px 0;
    }
    .slogan:focus{
        border-color: var(--primary-grey_1);
        color: var(--primary-grey_1);
    }
    .tags{
        width: 100%;
        display: flex;
        justify-content: center;
        flex-wrap: wrap;
        margin-top: 8px;
    }
    .tags div{
        margin: 0 4px;
        color: #fff;
        font-size: 12px;
        padding: 2px 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 8px;
    }
    .action-buttons{
        flex-direction: column;
        width: calc(100% - 32px);
        margin-top: 16px;
        gap: 12px;
        display: flex;
        align-items: center;
    }
    .checkin-btn{
        border: 2px solid var(--primary-blue_3);
        background-color: transparent;
        border-radius: 4px;
        color: var(--primary-blue_3);
        font-size: 14px;
        width: 80%;
        transition: 0.3s all ease;
        height: 32px;
        cursor: pointer;
    }
    .can-check-in:hover {
        background-color: var(--primary-blue_7);
        width: 120px;
        border-radius: 8px;
    }
    .checkin-btn:not(.can-check-in){
        cursor: not-allowed;
        opacity: 0.5;
    }
    .other-buttons{
        display: flex;
        gap: 12px;
        width: 100%;
        justify-content: center;
    }
    .action-btn{
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 4px;
        border: none;
        border-radius: 8px;
        font-size: 14px;
        cursor: pointer;
        transition: 0.3s all ease;
        gap: 8px;
        background-color: var(--primary-grey_3);
        color: #fff;
        aspect-ratio: 1;
        position: relative;
    }
    .action-btn::after{
        content: var(--content);
        position: absolute;
        bottom: -16px;
        font-size: 10px;
        color: var(--primary-grey_3);
        display: block;
        height: 12px;
        width: 48px;
    }
    .action-btn:hover{
        background-color: var(--primary-grey_4);
    }
    .action-btn .iconfont{
        font-size: 18px;
    }
    
    .action-btn.can_edit{
        display: flex;
    }
    .checkin-btn.can_edit{
        display: block;
    }
    .action-btn:not(.can_edit),
    .checkin-btn:not(.can_edit){
        display: none;
    }
</style>

<style scoped>
    .user-actions{
        width: calc(100% - 280px);
        margin-left: 8px;
        overflow-y: auto;
        z-index: 50;
    }
    .backgound-in-pc{
        width: 100%;
        max-height: 256px;
        height: auto;
        overflow: auto;
        border-radius: 8px;
        box-shadow: 0 0 5px var(--primary-shadow);
        cursor: pointer;
        transition: 0.5s all ease;
        position: relative;
        scrollbar-width: none;
        -ms-overflow-style: none;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 16px;
    }
    @media screen and (max-width: 768px) {
        .backgound-in-pc{
            display: none;
        }
    }
    .backgound-in-pc::-webkit-scrollbar {
        display: none;
        width: 0;
        height: 0;
    }
    .backgound-in-pc:hover{
        max-height: 900px;
        filter: blur(0);
        transition-delay: 0.5s;
    }
    .backgound-in-pc:not(:hover){
        transition-delay: 0.3s;
        filter: blur(3px);
    }
    .backgound-in-pc img{
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    .backgound-in-pe{
        display: none;
    }
    .backgound-in-pe img{
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    @media screen and (max-width: 768px) {
        .backgound-in-pe{
            display: block;
            width: 100%;
            z-index: 10;
            overflow: hidden;
            border-radius: 8px;
            box-shadow: 0 0 5px var(--primary-shadow);
        }
        .user-actions{
            margin-top: 16px;
            margin-left: 0;
            width: 100%;
        }
    }
</style>

<style scoped>
    .forum-info{
        width: 100%;
        padding: 8px;
    }
    .forum-info h4{
        font-size: 24px;
        font-weight: bold;
        color: var(--primary-grey_1);
        margin-bottom: 12px;
        display: flex;
        align-items: center;
    }
    .manage-btn {
        font-size: 14px;
        color: var(--primary-grey_3);
        margin-left: auto;
        cursor: pointer;
        padding: 4px 12px;
        border-radius: 4px;
        transition: 0.3s all ease;
    }
    .manage-btn:hover {
        color: var(--primary-grey_1);
        background-color: var(--primary-grey_6);
    }
    @media screen and (min-width: 769px) {
        .manage-btn {
            display: none;
        }
    }
    .forum-info .posts-container{
        width: 100%;
        background-color: transparent;
        box-shadow: none;
        border-radius: 0;
        min-height: 64px;
        margin-bottom: 24px;
        padding: 0;
        position: relative;
    }
    
    /* 空状态 */
    .empty-state {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 48px 16px;
        color: var(--primary-grey_3);
    }
    .empty-state .iconfont {
        font-size: 48px;
        margin-bottom: 16px;
        opacity: 0.5;
    }
    .empty-state p {
        font-size: 14px;
        margin: 0;
    }
    
    /* 帖子网格布局 */
    .posts-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
        gap: 16px;
        width: 100%;
    }
    
    /* 帖子卡片 */
    .post-item {
        border-radius: 8px;
        background-color: #fff;
        box-shadow: 0 0 8px var(--primary-shadow);
        display: flex;
        flex-direction: column;
        padding: 6px;
        overflow: hidden;
        cursor: pointer;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        height: 100%;
    }
    
    .post-item:hover {
        transform: translateY(-4px);
        box-shadow: 0 4px 12px var(--primary-shadow);
    }
    
    /* 图片容器 - 统一高度 */
    .post-image-wrapper {
        width: 100%;
        height: 200px;
        overflow: hidden;
        border-radius: 4px;
        margin-bottom: 8px;
        background-color: #f5f5f5;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    
    .cover {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
    }
    
    .title {
        width: 100%;
        font-size: 13px;
        margin: 0 0 12px 0;
        word-break: break-word;
        line-height: 1.4;
        min-height: 2.2em;
        overflow: hidden;
        display: -webkit-box;
        -webkit-box-orient: vertical;
        color: var(--primary-grey_1);
        flex-grow: 1;
    }
    
    .post-info {
        display: flex;
        align-items: center;
        height: 24px;
        margin-top: auto;
    }
    
    .author {
        display: flex;
        align-items: center;
        flex: 1;
    }
    
    .author-avatar {
        width: 24px;
        height: 24px;
        border-radius: 50%;
        border: 1px solid var(--primary-grey_4);
        background-color: #f5f5f5;
    }
    
    .author-name {
        font-size: 14px;
        margin-left: 8px;
        color: var(--primary-grey_2);
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }
    
    
    /* 响应式布局 */
    @media screen and (max-width: 768px) {
        .posts-grid {
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
            gap: 12px;
        }
        
        .post-image-wrapper {
            height: 150px;
        }
        
        .title {
            font-size: 12px;
        }
    }

</style>