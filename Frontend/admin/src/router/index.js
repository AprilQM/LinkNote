import User from '@/pages/user.vue'
import { createRouter, createWebHistory } from 'vue-router'
import Data from '@/pages/data.vue'
import Post from '@/pages/post.vue'
import Print from '@/pages/print.vue'
// 注意：不要把App.vue作为admin布局组件！建议新建AdminLayout（下面会说明）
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
      redirect: '/admin/user' // 重定向到/admin主路由
    },
    {
      path:'/admin',
      name:'admin',
      children:[
        // 嵌套子路由：path不要加/，最终路径是 /admin + 子path
        {
          name:'user',
          path:'user', // 修正：/user → user
          component:User
        },
        {
          name:'label',
          path:'label', // 修正：/report → report
          component:Label
        },
        {
          name:'data',
          path:'data', // 修正：/data → data
          component:Data
        },
        {
          name:'post',
          path:'post', // 修正：/post → post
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
          name:'print',
          path:'print', // 修正：/print → print
          component:Print
        },
        {
          name:'group',
          path:'group', // 修正：/notice → notice
          component:Group
        },
        {
          name:'page',
          path:'page', // 修正：/user_active → user_active
          component:Page
        },
        // 可选：访问/admin时默认跳转到user页面
        {
          path: '',
          redirect: 'user'
        }
      ]
    }
  ]
})

export default router