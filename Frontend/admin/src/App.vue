<template>
    <div class="outside-box">
      <div class="leftnavibox">
        <LeftNavigationBar/>
      </div>
      <div class="main-content">
        <RouterView/>
      </div>
  </div>
</template>

<script setup>
import LeftNavigationBar from './components/leftNavigationBar.vue';

import { RouterView } from 'vue-router';

  
</script>

<style>
/* 基本重置 */
html, body, #app {
  margin: 0;
  padding: 0;
  width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
}

* {
  box-sizing: border-box;
}

/* 只在主内容区域防止水平滚动 */
.main-content {
  overflow-x: hidden !important;
}

/* 确保导航栏及其内容完全可见 */
.leftnavibox,
.leftnavibox *,
.left-navigation,
.left-navigation * {
  
  overflow-y: visible !important;
}

/* 确保logo图片显示 */
.icon,
.icon *,
.icon-image,
.icon-text {
  visibility: visible !important;
  opacity: 1 !important;
}
</style>

<style scoped>
  .outside-box{
    display: flex;
    min-height: 100vh;
    width: 100%;
    max-width: 100%;
    position: relative;
  }
  .leftnavibox{
    position: fixed; /* 固定定位，不随滚动移动 */
    left: 0;
    top: 0;
    width: 200px; /* 导航栏固定宽度 */
    height: 100vh;
    z-index: 999; /* 确保导航栏在最上层 */
  }
  .main-content{
    flex: 1; /* 核心！自动占满导航栏右侧的所有剩余空间 */
    margin-left: 200px; /* 避开固定导航栏，值等于导航栏宽度 */
    padding: 20px;
    overflow: auto; /* 内容超出时滚动，不与导航栏冲突 */
    width: calc(100% - 200px);
    max-width: calc(100% - 200px);
    box-sizing: border-box;
  }

</style>
