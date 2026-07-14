<template>
  <div class="app-root">
    <TopNavigationBar />
    <div class="no-top-nav">
      <LeftNavigationBar />
      <div class="content">
        <!-- 使用 jumpStore 的 reloadKey -->
        <RouterView :key="route.fullPath + jumpStore.reloadKey" />
      </div>
    </div>
    <div class="bottom-nav">
      <BottomNavigationBar />
    </div>
    <Notice />
    <Tip />
    <Auth />
  </div>
</template>

<script setup>
import TopNavigationBar from '@/components/topNavigationBar.vue';
import LeftNavigationBar from '@/components/leftNavigationBar.vue';
import BottomNavigationBar from '@/components/bottomNavigationBar.vue';
import Tip from '@/components/tip.vue';
import Notice from '@/components/notice.vue';
import Auth from '@/components/auth.vue';
import { RouterView } from 'vue-router';
import { onMounted } from 'vue';
import { useUserUtil } from '@/utils/userUtil.js';
import { useRoute, useRouter } from 'vue-router'
import { useUser } from '@/stores/useUserStore'
import { useJump } from '@/stores/useJumpStore'

const route = useRoute()
const router = useRouter()
const User = useUser()
const jumpStore = useJump()  // 使用 jump store

const { updateUser } = useUserUtil(route, router)

// 定时更新个人信息(5分钟更新一次)
updateUser()
onMounted(() => {
    setInterval(() => {
        if (User.is_authenticated) {
            updateUser()
        }
    }, 1000 * 60 * 5)
})
</script>

<style scoped>
.app-root {
  /* 根容器，确保布局正常 */
  min-height: 100vh;
}

.no-top-nav {
  position: fixed;
  top: 64px;
  width: 100vw;
  height: calc(100vh - 64px);
  display: flex;
}

.content {
  flex: 1;
  box-shadow: 1px 1px 2px inset var(--primary-shadow);
  background-color: #f2f2f8;
  border-radius: 8px 0 0 0;
  position: relative;
  overflow: hidden;
}

.bottom-nav {
  display: none;
  height: 64px;
  width: 100vw;
  position: fixed;
  bottom: 0;
  box-shadow: 0 0 1px var(--primary-shadow);
}

@media screen and (max-width: 768px) {
  .no-top-nav {
    top: 0;
    height: 100vh;
  }

  .bottom-nav {
    display: flex;
  }

  .content {
    width: 100%;
    border-radius: 8px 8px 0 0;
    height: calc(100% - 64px);
  }
}
</style>