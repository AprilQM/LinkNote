<template>
    <div class="loading" v-if="isLoading && isShow">
        <img src="@/assets/loading/loading.svg" class="circle"></img>
    </div>
    <div class="content" v-if="!isLoading">
         <div class="flex-content">
            <div class="header">
            <h1>{{ manage==0 ? '已审核帖子管理' : '待审核帖子管理' }}</h1>
            <div class="post-button" @click="tomode">{{ manage==0 ? '待审核' : '已审核' }}</div>
            </div>
            <div class="mainpost-content">
            <RouterView></RouterView>
            </div>
        </div>
    </div>
</template>

<script setup>
import Loading from '@/components/loading.vue';
import { onMounted, ref } from 'vue';
import { RouterView } from 'vue-router';
import { useRoute } from 'vue-router';
import { useRouter } from 'vue-router';
const isLoading = ref(true)
const isShow = ref(true)
const route = useRoute();       // 可能后续需要使用，保留
const router = useRouter();
onMounted(() => {
  // 设置定时器：3秒后隐藏（销毁）加载组件
  const timer = setTimeout(() => {
    isLoading.value = false; // 置为false，组件会被销毁
    clearTimeout(timer); // 清除定时器（避免内存泄漏）
  }, 500); // 这里的3000是毫秒，可根据需求调整（比如2000=2秒）
   router.push({ name: 'posting' });
});
const manage= ref(1)
function tomode(){
    if (manage.value==0){

        manage.value=1-manage.value
        router.push({ name: 'posting' });
    }else{
        manage.value=1-manage.value
        router.push({ name: 'posted' });
    }

}
</script>

<style scoped>
    .loading{
        width: 100%;
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .circle{
        width: 50px;
        height: 50px;
    }
    .content{
        display: flex;
        width: 100%;
        justify-content: center;
    }
    .flex-content{
        width: 1700px;
        height: 100%;
        
    }
    .header{
        padding: 10px 50px 10px 10px;
        width: 100%;
        box-sizing: border-box;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 21px;
        overflow: hidden;
    }
    .post-button{
        padding: 10px 20px;
        background-color: var(--primary-blue_2);
        color: white;
        border: none;
        border-radius: 5px;
        cursor: pointer;
        font-size: 16px;
        transition: 0.2s;
        cursor: default;
        user-select: none; /* 禁止选中文字 */
        outline: none; 
        
    }
    .post-button:hover{
         background-color: var(--primary-blue_3);
    }
    .mainpost-content{
        width: 100%;
        height: 100%;
        padding: 0px 13px;
        overflow: hidden;
    }

</style>
