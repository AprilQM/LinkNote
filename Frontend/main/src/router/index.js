import { createRouter, createWebHistory } from "vue-router"

const Chat = () => import("@/pages/chat.vue")
const Forum = () => import("@/pages/forum.vue")
const Create = () => import("@/pages/create.vue")
const UserSpace = () => import("@/pages/user_space.vue")
const Cut = () => import("@/pages/cut.vue")
const Post = () => import("@/pages/post.vue")
const PostManage = () => import("@/pages/post_manage.vue")
const Edit = () => import("@/pages/edit.vue")
const Settings = () => import("@/pages/settings.vue")
const Document = () => import("@/pages/document.vue")
const Notice = () => import("@/pages/notice.vue")



import { useUser } from "@/stores/useUserStore"

import { useAuth } from "@/stores/useAuthStore"

import { removeLoadedIconFonts } from "@/utils/iconManager"
import { trackPageView, reportDuration, getVisitorId } from "@/composables/useAnalytics"

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: "/",
      redirect: "/forum",
      meta: {
        requiresAuth: false,
        requiresNoBan: false,
        requireAdmin: false
      }
    },
    {
      path: "/forum",
      name: "forum",
      component: Forum,
      meta: {
        requiresAuth: false,
        requiresNoBan: false,
        requireAdmin: false
      }
    },
    {
      path: "/chat",
      name: "chat",
      component: Chat,
      meta: {
        requiresAuth: true,
        requiresNoBan: true,
        requireAdmin: false
      }
    },
    {
      path: "/create",
      name: "create",
      component: Create,
      meta: {
        requiresAuth: true,
        requiresNoBan: true,
        requireAdmin: false
      }
    },
    {
      path: "/user_space",
      name: "user_space",
      component: UserSpace,
      meta: {
        requiresAuth: true,
        requiresNoBan: true,
        requireAdmin: false
      }
    },
    {
      path: "/user_space/:user_id",
      name: "user_space_with_id",
      component: UserSpace,
      props: true,
      meta: {
        requiresAuth: true,
        requiresNoBan: true,
        requireAdmin: false
      }
    },
    {
      path: "/cut",
      name: "cut",
      component: Cut,
      meta: {
        requiresAuth: true,
        requiresNoBan: true,
        requireAdmin: false
      }
    },
    {
      path: "/post/:post_id",
      name: "post",
      component: Post,
      props: true,
    },
    {
      path: "/post_manage",
      name: "post_manage",
      component: PostManage,
      meta: {
        requiresAuth: true,
        requiresNoBan: true,
        requireAdmin: false
      }
    },
    {
      path: "/edit/:post_id",
      name: "edit",
      component: Edit,
      props: true,
      meta: {
        requiresAuth: true,
        requiresNoBan: true,
        requireAdmin: false
      }
    },
    {
      path: "/settings",
      name: "settings",
      component: Settings,
      meta: {
        requiresAuth: true,
        requiresNoBan: true,
        requireAdmin: false
      }
    },
    {
      path: "/document",
      name: "document",
      component: Document
    },
    {
      path: "/notice",
      name: "notice",
      component: Notice,
      meta: {
        requiresAuth: true,
        requiresNoBan: false,
        requireAdmin: false
      }
    }
  ],
})

router.beforeEach((to, from, next) => {
  const user = useUser()

  // 清理上一个页面加载的图标字体
  removeLoadedIconFonts()

  // 处理 /user_space 路由，重定向到当前用户的用户空间
  if (to.path === '/user_space' && !to.params.user_id) {
    if (user.is_authenticated) {
      next(`/user_space/${user.id}`)
      return
    } else {
      const authStore = useAuth()
      authStore.showAuth()
      return
    }
  }

  // 1. 先检查是否需要登录
  if (to.meta.requiresAuth && !user.is_authenticated) {
    const authStore = useAuth()
    authStore.showAuth()
    return
  }

  // 2. 再检查是否被封禁
  if (to.meta.requiresNoBan && user.is_ban) {
    next("/forum")
    return
  }

  // 3. 最后检查是否需要管理员权限
  if (to.meta.requireAdmin && !user.is_admin) {
    next("/forum")
    return
  }

  next()
})



// ---- 页面埋点 ----

// 页面离开时上报停留时长
window.addEventListener('beforeunload', () => { reportDuration() })
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') reportDuration()
})

// 路由切换埋点
router.afterEach((to, from) => {
  // 离开旧页面时上报停留时长
  if (from && from.fullPath && from.fullPath !== '/') {
    reportDuration()
  }
  // 进入新页面时记录访问
  if (to && to.fullPath) {
    trackPageView(to.fullPath)
  }
})

// 启动时自动记录当前页面
setTimeout(() => {
  if (!document.querySelector('script[data-analytics-loaded]')) {
    const s = document.createElement('script')
    s.setAttribute('data-analytics-loaded', '1')
    trackPageView(window.location.pathname)
  }
}, 200)

export default router
