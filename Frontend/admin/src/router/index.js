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
  history: createWebHistory('/admin/'),
  routes: [
    {
      path: '/',
      redirect: '/user' // 访问/admin时默认跳转到user页面
    },
    {
      path:'/user',
      name:'user',
      component:User
    },
    {
      path:'/label',
      name:'label',
      component:Label
    },
    {
      path:'/data',
      name:'data',
      component:Data
    },
    {
      path:'/post',
      name:'post',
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
      path:'/print',
      name:'print',
      component:Print
    },
    {
      path:'/group',
      name:'group',
      component:Group
    },
    {
      path:'/page',
      name:'page',
      component:Page
    }
  ]
})

export default router