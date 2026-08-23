<template>
    <div class="loading" v-if="isLoading && isShow">
        <img src="@/assets/loading/loading.svg" class="circle"></img>
    </div>
    <div class="content" v-if="!isLoading">
        
    </div>
</template>

<script setup>
import Loading from '@/components/loading.vue';
import { onMounted, ref } from 'vue';
const isLoading = ref(true)
const isShow = ref(true)
onMounted(() => {
  // 设置定时器：3秒后隐藏（销毁）加载组件
  const timer = setTimeout(() => {
    isLoading.value = false; // 置为false，组件会被销毁
    clearTimeout(timer); // 清除定时器（避免内存泄漏）
  }, 3000); // 这里的3000是毫秒，可根据需求调整（比如2000=2秒）
});

</script>

<style scoped>
    .loading{
        width: 100%;
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .content{
        width: 100%;
        height: 100%;
        padding: 0 24px;
        box-sizing: border-box;
    }
    .circle{
        width: 50px;
        height: 50px;
    }
</style>
