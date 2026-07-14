<template>
    <div class="cover-bg">
        <div class="background" :class="bgClass">
            <div class="loading-animation">
                <img src="@/assets/loading/l.svg" class="text letter-l">
                <img src="@/assets/loading/i.svg" class="text letter-i">
                <img src="@/assets/loading/n.svg" class="text letter-link-n">
                <img src="@/assets/loading/k.svg" class="text letter-k">
                <img src="@/assets/loading/n.svg" class="text letter-note-n">
                <img src="@/assets/loading/o.svg" class="text letter-o">
                <img src="@/assets/loading/t.svg" class="text letter-t">
                <img src="@/assets/loading/e.svg" class="text letter-e">
                <img src="@/assets/loading/blue_dot.svg" class="dot dot-blue">
                <img src="@/assets/loading/orange_dot.svg" class="dot dot-orange">
                <img src="@/assets/loading/white_dot.svg" class="dot dot-white">
            </div>
            <span class="loading-text">{{ text }}{{ ellipsis }}</span>
        </div>
    </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';

const bgClass = ref('no-loading');

defineProps({
    text: String
});

const ellipsis = ref('...');

setInterval(() => {
    if (ellipsis.value.length >= 3) {
        ellipsis.value = '';
    } else {
        ellipsis.value += '.';
    }
}, 300);

onMounted(() => {
    setTimeout(() => {
        bgClass.value = 'loading';
    }, 100);
});
</script>

<style scoped>
.cover-bg {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.background {
    width: 384px;
    background-color: #fff;
    height: 224px;
    border-radius: 16px;
    box-shadow: 0 0 4px var(--primary-shadow);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    position: relative;
    transition: 0.3s all ease;
}

.loading-animation {
    display: flex;
    align-items: flex-end;
    justify-content: center;
    position: relative;
    height: 64px;
    transform: translateY(-16px);
    opacity: 0.65;
}

.no-loading {
    opacity: 0;
    transform: scale(0);
}

.loading {
    opacity: 1;
    transform: scale(1);
}

.loading .loading-animation .text {
    animation-name: jump;
    animation-duration: 2s;
    animation-iteration-count: infinite;
}

.loading .loading-animation .dot {
    animation-name: dot_jump;
    animation-duration: 2s;
    animation-iteration-count: infinite;
}

.loading-text {
    position: absolute;
    bottom: 8px;
    color: var(--primary-grey_2);
}

/* 字母动画延迟 */
.letter-l {
    height: 51px;
    margin-right: 6px;
    animation-delay: 0s;
}
.letter-i {
    height: 35px;
    margin-right: 10px;
    animation-delay: 0.05s;
}
.letter-link-n {
    height: 37px;
    margin-right: 10px;
    animation-delay: 0.1s;
}
.letter-k {
    height: 51px;
    margin-right: 30px;
    animation-delay: 0.15s;
}
.letter-note-n {
    height: 41px;
    margin-right: 5px;
    animation-delay: 0.2s;
}
.letter-o {
    height: 43px;
    margin-right: 2px;
    animation-delay: 0.25s;
}
.letter-t {
    height: 51px;
    margin-right: 5px;
    animation-delay: 0.3s;
}
.letter-e {
    height: 42px;
    animation-delay: 0.35s;
}

/* 圆点定位与动画 */
.dot-orange {
    height: 14px;
    position: absolute;
    bottom: 40px;
    left: 18px;
    animation-delay: 0.05s;
}
.dot-white {
    height: 10px;
    position: absolute;
    bottom: 40px;
    left: 120px;
    animation-delay: 0.15s;
}
.dot-blue {
    height: 13px;
    position: absolute;
    bottom: 0;
    left: 320px;
    animation-delay: 0.4s;
}

@keyframes jump {
    0% { transform: translateY(0); }
    5% { transform: translateY(-16px); }
    10% { transform: translateY(0); }
    100% { transform: translateY(0); }
}

@keyframes dot_jump {
    0% { transform: translateY(0); }
    5% { transform: translateY(-24px); }
    6% { transform: translateY(-24px); }
    10% { transform: translateY(0); }
    15% { transform: translateY(-4px); }
    20% { transform: translateY(0); }
    100% { transform: translateY(0); }
}
</style>