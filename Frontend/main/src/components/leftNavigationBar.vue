<template>
    <div 
        class="sidebar" 
        :class="{ 'unfold': isUnfold, 'fold': !isUnfold }"
    >
        <div class="nav-buttons">
            <div 
                :class="['btn-item', isForum]" 
                @click="jumpToForum()" 
                style="margin-top: 16px;"
            >
                <span class="iconfont icon-ts-tubiao_net"></span>
                <button>论坛</button>
            </div>
            <div 
                :class="['btn-item', isCreate]" 
                @click="jumpToPage('/create')"
            >
                <span class="iconfont icon-icon_edm_create"></span>
                <button>发布</button>
            </div>
            <div 
                :class="['btn-item', isChat]" 
                @click="jumpToPage('/chat')"
            >
                <span class="iconfont icon-chat"></span>
                <i v-if="get_message_count() > 0" class="message-count">{{ get_message_count() }}</i>
                <button>消息</button>
            </div>
            <div 
                class="active-bg" 
                :style="{ top: activeBgTop, opacity: activeBgOpacity }" 
                v-show="activeBgTop"
            ></div>
        </div>
        <button @click="isUnfold = !isUnfold" class="toggle-btn">
            <div class="iconfont icon-arrow"></div>
        </button>
        <span class="web-author">© 星阁</span>
    </div>
    <div class="top-shadow" :class="{ 'unfold': isUnfold, 'fold': !isUnfold }"></div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUrlUtil } from "@/utils/urlUtil.js"
import { useSearch } from "@/stores/useSearchStore"
import { useUser } from "@/stores/useUserStore"
// 图标
import { loadIconFont } from "@/utils/iconManager"
import "@/assets/icon/navigation/iconfont.css"
loadIconFont('navigation', '/src/assets/icon/navigation/iconfont.css', true) // 持久化加载

const route = useRoute()
const router = useRouter()
const search = useSearch()
const user = useUser()
const { jumpToPage } = useUrlUtil(route, router)

const isUnfold = ref(true)
const urlIndex = ["/forum", "/create", "/chat"]

const activeBgTop = computed(() => {
    for (let i in urlIndex) {
        if (route.path.startsWith(urlIndex[i])) {
            return i * 72 + "px";
        }
    }
    return "288px";
})

const activeBgOpacity = computed(() => {
    return activeBgTop.value === "288px" ? "0" : "1";
})

const isForum = computed(() => route.path.startsWith("/forum") ? "active" : "not-active")
const isCreate = computed(() => route.path.startsWith("/create") ? "active" : "not-active")
const isChat = computed(() => route.path.startsWith("/chat") ? "active" : "not-active")


function jumpToForum() {
    search.query = ""
    jumpToPage("/forum")
}

function get_message_count() {
    const totalCount = (user.message_count?.notification || 0) + (user.message_count?.chat || 0)
    if (totalCount > 99) {
        return "99+"
    }
    return totalCount
}

</script>

<style scoped>
.unfold {
    width: 256px;
}
.fold {
    width: 80px;
}

.sidebar {
    background-color: #fff;
    transition: 0.3s all ease;
    padding: 8px;
    position: relative;
}

.toggle-btn {
    background-color: #fff;
    border: none;
    position: absolute;
    bottom: 64px;
    right: 0;
    width: 32px;
    height: 48px;
    padding: 0;
    display: flex;
    align-items: center;
    justify-content: center;
}

.toggle-btn div {
    font-size: 18px;
    font-weight: bold;
    transition: 0.3s ease all;
    color: var(--primary-grey_1);
}

.unfold .toggle-btn div {
    transform: translateX(-4px) rotate(-180deg);
}
.fold .toggle-btn div {
    transform: translateX(-4px) rotate(0);
}

.nav-buttons {
    width: 100%;
    height: fit-content;
    position: relative;
}

.nav-buttons .btn-item {
    display: flex;
    height: 64px;
    cursor: pointer;
    margin-bottom: 8px;
    border-radius: 16px;
    transition: 0.3s all ease;
    z-index: 20;
    position: relative;
    background-color: transparent;
}

.btn-item span {
    width: 48px;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    transition: 0.3s all ease;
}

.btn-item button {
    flex: 1;
    border: none;
    background-color: transparent;
    white-space: nowrap;
    transition: 0.3s all ease;
    display: flex;
    align-items: center;
    justify-content: center;
}

.btn-item:hover span {
    transform: scale(1.2);
}

.btn-item button::after {
    content: "";
    width: 0;
    position: absolute;
    height: 2px;
    background-color: var(--primary-blue_2);
    bottom: 14px;
    transition: 0.3s ease all;
    border-radius: 1px;
}

.not-active:hover button::after {
    width: 40px;
}

.fold .nav-buttons span {
    margin-left: 20px;
}
.unfold .nav-buttons span {
    margin-left: 32px;
}

.fold .nav-buttons button {
    visibility: hidden;
    opacity: 0;
}
.unfold .nav-buttons button {
    visibility: visible;
    opacity: 1;
}

.active-bg {
    background-color: var(--primary-active);
    position: absolute;
    z-index: 10;
    width: 100%;
    height: 64px;
    left: 0;
    border-radius: 16px;
    transition: 0.3s all ease;
}

.web-author {
    position: absolute;
    bottom: 16px;
    left: 0;
    width: 100%;
    height: 16px;
    text-align: center;
    color: var(--primary-grey_1);
    font-size: 14px;
    white-space: nowrap;
    transition: 0.3s all ease;
}

.top-shadow{
    position: fixed;
    top: 63px;
    right: 0;
    height: 1px;
    box-shadow: 0 1px 2px var(--primary-shadow);
    z-index: 1000;
}
.top-shadow:not(.fold){
    width: calc(100% - 256px - 8px);
}
.top-shadow:not(.unfold){
    width: calc(100% - 80px - 8px);
}
@media (max-width: 768px) {
    .sidebar {
        display: none;
    }
    .top-shadow{
        display: none;
    }
}
.btn-item .message-count{
    position: absolute;
    width: fit-content;
    padding: 3px 3px;
    border-radius: 8px;
    min-width: 16px;
    height: 16px;
    font-size: 11px;
    color: #fff;
    background-color: var(--primary-blue_2);
    right: 16px;
    top: 24px;
    font-style: normal;
    display: flex;
    align-items: center;
    justify-content: center;
}
</style>