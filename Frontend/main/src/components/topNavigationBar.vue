<template>
    <div class="header-bg">
        <div class="logo-box">
        <img src="@/assets/image/logo/image.svg" class="logo-img">
        <img src="@/assets/image/logo/text.svg" class="logo-text">
        </div>
        <div class="search-box">
        <div class="search">
            <input type="text" placeholder="搜索" v-model="searchQuery" @keydown.enter="search()">
            <button class="iconfont icon-search" @click="search()"></button>
        </div>
        </div>
        <div class="user-info-box" :class="{'can-show-info': user.is_authenticated}">
        <div 
            class="avatar" 
            @click="jumpToPage('/user_space')" 
            :class="isUserSpace"
        >
            <img :src="user.avatar" :alt="user.username">
        </div>
        <div class="user-info">
            <div class="user-info-bg">
            <div class="username-level">
                <h6>{{ user.username }}</h6>
                <div class="level-img">
                    <LevelSVG :experience="user.experience"/>
                </div>
            </div>
            <div class="level-bar">
                <LevelBar :experience="user.experience"/>
            </div>
            <button :class="['check-in-btn', {
                'can-check-in': user.can_check_in
            }]" @click="checkIn">{{ user.can_check_in ? "签 到" : "已签到" }}</button>
            <hr>
            <div class="can-hover" @click="jumpToPage('/create')">发布帖子</div>
            <div class="can-hover" @click="jumpToPage('/post_manage')">帖子管理</div>
            <hr>
            <div class="can-hover" @click="jumpToPage('/user_space')">个人主页</div>
            <div class="can-hover" @click="jumpToPage('/settings')">前往设置</div>
            <a v-if="user.is_admin" class="can-hover" href="/admin/user" target="_blank" :style="{
                color: 'black',
                textDecoration: 'none'
            }">后台管理</a>
            <hr>
            <div class="can-hover">
                <button class="logout-btn" @click="logout">退出登录</button>
            </div>
            </div>
        </div>
        </div>
    </div>
</template>

<script setup>
import { useUrlUtil } from "@/utils/urlUtil.js"
import { useUserUtil } from "@/utils/userUtil.js"
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUser } from "@/stores/useUserStore"
import LevelSVG from "@/components/level/levelSVG.vue"
import LevelBar from "@/components/level/levelBar.vue"
import { useTip } from "@/stores/useTipStore"
import { useSearch } from "@/stores/useSearchStore"


const route = useRoute()
const router = useRouter()
const { jumpToPage, apiAjax } = useUrlUtil(route, router)
const { updateUser } = useUserUtil(route, router)
const user = useUser()
const Tip = useTip()
const Search = useSearch()

const searchQuery = ref("")

const isUserSpace = computed(
    () => route.path.startsWith("/user_space") ? "active" : "not-active"
)

function logout() {
    jumpToPage("/forum")
    user.logout()
}


function checkIn() { 
    if (!user.can_check_in) {
        return
    }
    apiAjax(
        "POST",
        "/api/user/check_in",
        {},
        function (res) {
            updateUser()
        },
        function (err) {
            Tip.addTip("error", err.response?.data?.detail)
        }
    )
}

function search() {
    Search.query = searchQuery.value
    jumpToPage("/forum")
}

watch(() => route.path, (val) => { 
    if (val !== "/forum") {
        searchQuery.value = ""
    }
})

</script>

<style scoped>
.header-bg {
    width: 100vw;
    height: 64px;
    position: fixed;
    top: 0;
    left: 0;
    background-color: #fff;
    display: flex;
    z-index: 200;
}
.logo-box {
    width: 256px;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0 40px;
}
.logo-img {
    width: 48px;
    margin-right: 12px;
}
.logo-text {
    width: 116px;
}
.search-box {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
}
.search {
    max-width: 480px;
    width: 100%;
    height: 48px;
    background-color: var(--primary-grey_6);
    border-radius: 24px;
    display: flex;
    align-items: center;
    padding: 0 8px 0 18px;
    transition: 0.3s all ease;
}
.search:hover {
    background-color: var(--primary-grey_5);
}
.search input {
    flex: 1;
    height: 40px;
    background-color: transparent;
    outline: none;
    border: none;
}
.search button {
    width: 48px;
    height: 48px;
    font-size: 24px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_1);
}

/* 用户信息 */
.user-info-box {
    width: 256px;
    padding: 0 16px;
    cursor: pointer;
    position: relative;
}
.avatar {
    border-radius: 50%;
    width: 56px;
    height: 56px;
    position: absolute;
    right: 24px;
    top: 4px;
    transition: 0.3s ease all;
    z-index: 110;
    background-color: #fff;
    /* 避免图片加载前的布局偏移 */
    object-fit: cover;
    overflow: hidden;
}
.avatar img{
    width: 100%;
    height: 100%;
}
.user-info {
    position: fixed;
    top: 72px;
    right: 8px;
    min-width: 240px;
    min-height: 128px;
    background-color: #fff;
    z-index: 100;
    box-shadow: 0 0 8px var(--primary-shadow);
    border-radius: 8px;
    opacity: 0;
    visibility: hidden;
    transition: 0.3s ease all;
    transform: translateY(-8px) scale(0.95);
}
.can-show-info:hover .user-info {
    opacity: 1;
    visibility: visible;
    transform: translateY(0);
}
.can-show-info:hover .avatar {
    transform: scale(1.5);
    top: 32px;
    right: 96px;
}
.user-info-bg {
    width: 100%;
    height: calc(100% - 48px);
    margin-top: 48px;
    position: relative;
    display: flex;
    align-items: center;
    flex-direction: column;
    padding: 0;
}
.can-hover {
    background-color: transparent;
    width: 100%;
    height: 40px;
    transition: 0.3s ease all;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
}
.can-hover:hover {
    background-color: var(--primary-blue_7);
}
.logout-btn {
    background-color: transparent;
    border: none;
    color: var(--bs-red);
    width: 100%;
    text-align: center;
    font-size: 14px;
    height: 100%;
}
.user-info-bg hr {
    width: 100%;
    height: 2px;
    background-color: var(--primary-blue_6);
    margin: 8px 4px;
    border: none;
}
.user-info-bg h6 {
    font-size: 17px;
    margin-bottom: 16px;
}
.active {
    border: 2px solid var(--primary-blue_3);
}
.not-active {
    border: 2px solid var(--primary-grey_4);
}
@media screen and (max-width: 768px) {
    .header-bg {
        display: none;
    }
}
.username-level {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 8px;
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
    width: calc(100% - 48px);
    display: flex;
    align-items: center;
    padding: 8px;
}
.check-in-btn {
    margin-bottom: 8px;
    border: 2px solid var(--primary-blue_3);
    background-color: transparent;
    border-radius: 4px;
    color: var(--primary-blue_3);
    font-size: 14px;
    margin-top: 4px;
    width: 80%;
    transition: 0.3s all ease;
    height: 32px;
}
.can-check-in:hover {
    background-color: var(--primary-blue_7);
    width: 96px;
    border-radius: 8px;
}
.check-in-btn:not(.can-check-in){
    cursor: not-allowed;
    opacity: 0.5;
}
</style>