<template>
  <div class="left-navigation">
      <div class="icon">
        <img src="../assets/image/logo/image.svg" class="icon-image" />
        <img src="../assets/image/logo/text.svg" class="icon-text" />
      </div>
      <div class="btn" :style="top1"></div>
      <RouterLink :to="{name:'user'}" class="navigate" :class="{ active: number === 0 }" @click="button0()">
        <p class="text">用户管理</p>
      </RouterLink>
      <RouterLink :to="{name:'group'}" class="navigate" :class="{ active: number === 1 }" @click="button1()">
        <p class="text">组管理</p>
      </RouterLink>
      <RouterLink :to="{name:'label'}" class="navigate" :class="{ active: number === 2 }" @click="button2()">
        <p class="text">标签管理</p>
      </RouterLink>
      <RouterLink :to="{name:'page'}" class="navigate" :class="{ active: number === 3 }" @click="button3()">
        <p class="text">文件管理</p>
      </RouterLink>
      <RouterLink :to="{name:'data'}" class="navigate" :class="{ active: number === 3 }" @click="button4()">
        <p class="text">网站&用户统计</p>
      </RouterLink>
      <RouterLink :to="{name:'post'}" class="navigate" :class="{ active: number === 4 }" @click="button5()">
        <p class="text">帖子管理</p>
      </RouterLink>
      </div>
</template>

<script setup>
  import { ref, computed } from 'vue'
  import { useRoute } from 'vue-router'
  const number = ref(0)
  const position = computed(() => 95+number.value*80)
  const top1 = computed(() => ({'--top-number': position.value+'px'}))
  function button0(){ number.value=0 }
  function button1(){ number.value=1 }
  function button2(){ number.value=2 }
  function button3(){ number.value=3 }
  function button4(){ number.value=4 }
  function button5(){ number.value=5 }
  </script>

<style scoped>
  .left-navigation{
    box-shadow: 0px 0px 5px 0px var(--primary-grey_3);
    background-color: white;
    width: 200px;
    height: 100%;
    position:fixed;
    left: 0px;
    overflow: auto; 
  }
  .btn{
    width: 100%;
    height: 80px;
    position: absolute;  
    display: flex;
    justify-content: center;
    align-items: center;
    transition: 0.2s;
    background-color: var(--primary-blue_5);
    top:var(--top-number);
    cursor: default;
    user-select: none;
    outline: none; 
  }
  .text{
    font-size: 20px;
    display: flex;
    align-items: center; 
  }
  .inactive-user{ background-color: white; }
  .navigate{
    position: relative;
    margin: 0px 0;
    cursor: default;
    user-select: none;
    outline: none;
    pointer-events: auto; 
    height: 80px;
    display: flex;
    justify-content: center;
    align-items: center;
    text-align: center;     
    text-decoration: none;
    color: black;
  }
  .icon{
    width: 100%;
    position: relative;
    display: flex;
    align-items: center;
    padding: 8px;
  }
  .icon-image { width: 50px; height: 50px; left: 10px; }
  .icon-text{
    width: 110px;
    height: 80px;
    margin-left: 8px;
    top:-32px;
    left: 75px;
  }
  .navigate:not(.active):hover .text {
    border-bottom: 2px solid var(--primary-blue_3);
    padding-bottom: 0px;
    transition: 0.1s;
  }
</style>
