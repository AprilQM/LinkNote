<template>
    <div class="tip-container" :class="[tip.isShow ? 'show' : 'hide']">
        <span 
            :class="`iconfont icon-${tip.state}-filling ${tip.state}`" 
            class="tip-icon"
        ></span>
        <span class="tip-text">{{ tip.text }}</span>
    </div>
</template>

<script setup>
import "@/assets/icon/tip/iconfont.css";
import { useTip } from "@/stores/useTipStore";

const tip = useTip();
</script>

<style scoped>
.show {
    transform: translateX(0);
    opacity: 1;
}
.hide {
    transform: translateX(120%);
    opacity: 0.7;
}

.tip-container {
    min-width: 88px;
    height: 48px;
    width: fit-content;
    position: fixed;
    top: 88px;
    right: 8px;
    transition: 0.5s all ease;
    background-color: #fff;
    border-radius: 3px;
    box-shadow: 0 0 4px var(--primary-shadow);
    display: flex;
    align-items: center;
    padding: 0 16px 0 8px;
    z-index: 1100;
}

.tip-icon {
    width: 48px;
    height: 48px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
}

.tip-text {
    font-size: 17px;
    padding: 0 8px;
}

.success {
    color: #32c467;
}
.error {
    color: #dc3545;
}
</style>