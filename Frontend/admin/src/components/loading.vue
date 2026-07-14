<template>
    <div id="background" :class="bgClass">
        <div id="loading-animation">
            <img src="@/assets/loading/l.svg" id="l" class="text">
            <img src="@/assets/loading/i.svg" id="i" class="text">
            <img src="@/assets/loading/n.svg" id="link-n" class="text">
            <img src="@/assets/loading/k.svg" id="k" class="text">
            <img src="@/assets/loading/n.svg" id="note-n" class="text">
            <img src="@/assets/loading/o.svg" id="o" class="text">
            <img src="@/assets/loading/t.svg" id="t" class="text">
            <img src="@/assets/loading/e.svg" id="e" class="text">
            <img src="@/assets/loading/blue_dot.svg" id="blue-dot" class="dot">
            <img src="@/assets/loading/orange_dot.svg" id="orange-dot" class="dot">
            <img src="@/assets/loading/white_dot.svg" id="white-dot" class="dot">
        </div>
        <span id="text">{{ text }}</span>
    </div>
</template>

<script setup>
import { defineProps, onMounted, ref } from 'vue';

const bgClass = ref('no-loading')

defineProps({
    text: String
});

onMounted(() => {
    setTimeout(() => {
        bgClass.value = 'loading'
    }, 100);
});

</script>

<style scoped>
    #background{
        width: 416px;
        background-color: hsl(0, 0%, 100%);
        height: 240px;
        border-radius: 16px;
        box-shadow: 0 0 4px var(--primary-shadow);
        display: flex;  
        align-items: center;
        justify-content: center;
        flex-direction: column;
        position: relative;
        transition: 0.3s all ease;
    }
    #loading-animation{
        display: flex;
        align-items: flex-end;
        justify-content: center;
        position: relative;
        height: 64px;
        transform: translateY(-16px);
        opacity: 0.7;
    }
    .no-loading{
        opacity: 0;
        transform: scale(0);
    }
    .loading{
        opacity: 1;
        transform: scale(1);
    }
    .loading #loading-animation .text{
        animation-name: jump;
        animation-duration: 2s;
        animation-iteration-count: infinite;
    }
    .loading #loading-animation .dot{
        animation-name: dot_jump;
        animation-duration: 2s;
        animation-iteration-count: infinite;
    }
    #text{
        position: absolute;
        bottom: 8px;
    }
    #l{
        height: 51px;
        margin-right: 6px;
        animation-delay: 0;
    }
    #i{
        height: 35px;
        margin-right: 10px;
        animation-delay: 0.05s;
    }
    #link-n{
        height: 37px;
        margin-right: 10px;
        animation-delay: 0.1s;
    }
    #k{
        height: 51px;
        margin-right: 30px;
        animation-delay: 0.15s;
    }
    #note-n{
        height: 41px;
        margin-right: 5px;
        animation-delay: 0.2s;
    }
    #o{
        height: 43px;
        margin-right: 2px;
        animation-delay: 0.25s;
    }
    #t{
        height: 51px;
        margin-right: 5px;
        animation-delay: 0.3s;
    }
    #e{
        height: 42px;
        animation-delay: 0.35s;
    }
    @keyframes jump {
        0%{
            transform: translateY(0);
        }
        5%{
            transform: translateY(-16px);
        }
        10%{
            transform: translateY(0);
        }
        100%{
            transform: translateY(0);
        }
    }
    #orange-dot{
        height: 14px;
        position: absolute;
        bottom: 40px;
        left: 18px;
        animation-delay: 0.05s;
    }
    #white-dot{
        height: 10px;
        position: absolute;
        bottom: 40px;
        left: 120px;
        animation-delay: 0.15s;
    }
    #blue-dot{
        height: 13px;
        position: absolute;
        bottom: 0;
        left: 320px;
        animation-delay: 0.4s;
    }
    @keyframes dot_jump {
        0%{
            transform: translateY(0);
        }
        5%{
            transform: translateY(-16px);
        }
        10%{
            transform: translateY(0);
        }
        15%{
            transform: translateY(-4px);
        }
        20%{
            transform: translateY(0);
        }
        100%{
            transform: translateY(0);
        }
    }
</style>