<template>
    <div class="nav-container">
        <div 
            class="top-line" 
            :style="{ left: topLineLeft + 'px' }"
        ></div>
        <div :class="['nav-btn', isForum]" @click="jumpToForum()">
            <span class="icon iconfont icon-ts-tubiao_net"></span>
            <span class="text">论坛</span>
        </div>
        <div :class="['nav-btn', isCreate]" @click="jumpToPage('/create')">
            <span class="icon iconfont icon-icon_edm_create"></span>
            <span class="text">发布</span>
        </div>
        <div :class="['nav-btn', isChat]" @click="jumpToPage('/chat')">
            <span class="icon iconfont icon-chat"></span>
            <span class="text">消息</span>
        </div>
        <div :class="['nav-btn', isUserSpace]" @click="jumpToPage('/user_space')">
            <span class="icon iconfont icon-User"></span>
            <span class="text">用户</span>
        </div>
    </div>
</template>

<script setup>
// 图标
import { loadIconFont } from "@/utils/iconManager"
import "@/assets/icon/navigation/iconfont.css"
loadIconFont('navigation', '/src/assets/icon/navigation/iconfont.css', true) // 持久化加载
import { useUrlUtil } from "@/utils/urlUtil.js"
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useSearch } from "@/stores/useSearchStore"


const route = useRoute()
const router = useRouter()
const search = useSearch()
const { jumpToPage } = useUrlUtil(route, router)

const isForum = computed(() => route.path.startsWith("/forum") ? "active" : "not-active")
const isCreate = computed(() => route.path.startsWith("/create") ? "active" : "not-active")
const isChat = computed(() => route.path.startsWith("/chat") ? "active" : "not-active")
const isUserSpace = computed(() => route.path.startsWith("/user_space") ? "active" : "not-active")

const topLineLeft = computed(() => {
    const windowWidth = window.innerWidth
    const interval = (windowWidth - 64 * 4) / 4
    const halfInterval = interval / 2
    const urlIndex = ["/forum", "/create", "/chat", "/user_space"]

    for (let i = 0; i < urlIndex.length; i++) {
        if (route.path.startsWith(urlIndex[i])) {
            return halfInterval + (i * (interval + 64))
        }
    }
    return -64
})

function jumpToForum() {
    search.query = ""
    jumpToPage("/forum")
}
</script>

<style scoped>
.nav-container {
    width: 100%;
    height: 100%;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: space-around;
    box-shadow: 0 0 2px var(--primary-shadow);
    background-color: #fff;
}

.nav-btn {
    width: 64px;
    height: 64px;
    display: flex;
    flex-direction: column;
    align-items: center;
    border: none;
}

.icon {
    font-size: 22px;
    height: 32px;
    transition: 0.3s all ease;
}

.text {
    font-size: 10px;
    display: flex;
    align-items: center;
    flex-direction: column;
    margin-top: 4px;
}

.active .icon {
    transform: scale(1.2);
    color: var(--primary-blue_2);
}

.top-line {
    width: 64px;
    height: 2px;
    background-color: var(--primary-blue_2);
    position: absolute;
    top: 0;
    transition: 0.3s all ease;
}

.top-line::after {
    content: "";
    display: block;
    width: 64px;
    height: 24px;
    background-image: linear-gradient(to bottom, #348bef10, #348bef00);
}
</style>