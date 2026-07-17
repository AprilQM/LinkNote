import User from '@/pages/user.vue'
import { createRouter, createWebHistory } from 'vue-router'
import Data from '@/pages/data.vue'
import Post from '@/pages/post.vue'
// 娉ㄦ剰锛氫笉瑕佹妸App.vue浣滀负admin甯冨眬缁勪欢锛佸缓璁柊寤篈dminLayout锛堜笅闈細璇存槑锛?
import AdminLayout from '@/layouts/AdminLayout.vue' 
import Label from '@/pages/label.vue'
import Group from '@/pages/group.vue'
import Page from '@/pages/page.vue'
import posted from '@/pages/posted.vue'
import posting from '@/pages/posting.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: '/admin/user' // 閲嶅畾鍚戝埌/admin涓昏矾鐢?
    },
    {
      path:'/admin',
      name:'admin',
      children:[
        // 宓屽瀛愯矾鐢憋細path涓嶈鍔?锛屾渶缁堣矾寰勬槸 /admin + 瀛恜ath
        {
          name:'user',
          path:'user', // 淇锛?user 鈫?user
          component:User
        },
        {
          name:'label',
          path:'label', // 淇锛?report 鈫?report
          component:Label
        },
        {
          name:'data',
          path:'data', // 淇锛?data 鈫?data
          component:Data
        },
        {
          name:'post',
          path:'post', // 淇锛?post 鈫?post
          component:Post,
          children:[
            {
              name:'posted',
              path:'posted',
              component:posted
            },
            {
              name:'posting',
              path:'posting',
              component:posting
            }
          ]
        },
        {
          name:'group',
          path:'group', // 淇锛?notice 鈫?notice
          component:Group
        },
        {
          name:'page',
          path:'page', // 淇锛?user_active 鈫?user_active
          component:Page
        },
        // 鍙€夛細璁块棶/admin鏃堕粯璁よ烦杞埌user椤甸潰
        {
          path: '',
          redirect: 'user'
        }
      ]
    }
  ]
})

export default router
