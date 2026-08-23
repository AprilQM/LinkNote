<template>
    <div class="loading" v-if="isLoading && isShow">
        <img src="@/assets/loading/loading.svg" class="circle"></img>
    </div>
    <div class="content" v-if="!isLoading" >
        <div class="post" v-for="item in posting_list[page]" v-if="Object.keys(posting_list).length!=0" @click="openPostPreview(item.postId)">
            <img class="post-image" :src="getFullImageUrl(item.content.cover)" @error="(e) => e.target.src = '/src/assets/image/test2.webp'" />
            <div class="post-info">
                <h3 class="title">{{ item.content.title }}</h3>
                <p class="post-time">{{ formatTimestampWithDayjs(item.time) }}</p>
            </div>
            <div class="info">
                <div class="user-info">
                    <img class="user-image" :src="getFullImageUrl(item.author.avatar)" @error="(e) => e.target.src = defaultAvatar"/>
                    <p class="user-name">{{ item.author.username }}</p>
                </div>
                <div class="check">
                    <div class="no-button" @click.stop="openReasonModal(item.postId, page)">不通过</div>
                    <div class="yes-button" @click.stop="YesPost(item.postId, page)">通过</div>
                </div>
            </div> 
        </div>
        <div class="kong" v-else>
            <p>当前暂无帖子需要审核</p>
        </div>
    </div>
    <div class="next-page-box" v-if="!isLoading">
        <div class="to-next">
            <img class="logo" src="/src/assets/image/logo/last_page.svg" @click="to_last"></img>
            <p>第 {{ page }} 页</p>
            <img class="logo" src="/src/assets/image/logo/next_page.svg" @click="to_next"></img>
        </div>
    </div>

    <!-- 原因选择模态框 -->
    <div v-if="showReasonModal" class="modal-overlay" @click="closeModal">
        <div class="modal-content" @click.stop>
            <h3>驳回帖子原因</h3>
            <div class="reason-options">
                <label v-for="(reason, index) in reasonOptions" :key="index" class="reason-option">
                    <input type="radio" :value="reason" v-model="selectedReason">
                    <span>{{ reason }}</span>
                </label>
                <label class="reason-option">
                    <input type="radio" value="其他" v-model="selectedReason">
                    <span>其他</span>
                    <input 
                        v-if="selectedReason === '其他'" 
                        type="text" 
                        v-model="otherReason" 
                        placeholder="请输入具体原因"
                        class="other-reason-input"
                        @click.stop
                    >
                </label>
            </div>
            <div class="modal-actions">
                <button class="modal-btn cancel" @click="closeModal">取消</button>
                <button class="modal-btn confirm" @click="confirmNoPost">确定</button>
            </div>
        </div>
    </div>
</template>

<script setup>
import defaultAvatar from '/src/assets/image/user.svg'
import Loading from '@/components/loading.vue';
import { onMounted, ref } from 'vue';
import dayjs from 'dayjs'; // 引入dayjs
import api, { BASE_URL } from '@/utils/api';
import { useUrlUtil } from '@/utils/urlUtil';

const isLoading = ref(true)
const isShow = ref(true)
const page=ref(1)
const next_page=ref(2)
const is=ref(true)
const posting_list=ref({})
// 新增：仅添加这两个状态用于拦截重复请求
const isRequesting = ref(false);
const isNoMoreData = ref(false);

// 原因选择模态框相关状态
const showReasonModal = ref(false);
const selectedReason = ref('');
const otherReason = ref('');
const currentPostId = ref(null);
const currentPage = ref(null);
const reasonOptions = ref(["内容违规", "低俗内容", "帖子侵权", "广告营销"]);

onMounted(() => {
  // 设置定时器：3秒后隐藏（销毁）加载组件
  get_post_list(page.value)
  const timer = setTimeout(() => {
    isLoading.value = false; // 置为false，组件会被销毁
    clearTimeout(timer); // 清除定时器（避免内存泄漏）
  }, 500); // 这里的3000是毫秒，可根据需求调整（比如2000=2秒）
});

const getFullImageUrl = (path) => {
    if (!path) return '/src/assets/image/test2.webp';
    if (path.startsWith('http://') || path.startsWith('https://')) {
        return path;
    }
    const baseUrl = BASE_URL; // 去掉末尾的/
    // 拼接时自动处理路径开头的/
    return baseUrl + (path.startsWith('/') ? path : '/' + path);
};

function get_post_list(pagee) {
  // 新增：请求锁，防止重复请求
  if (isRequesting.value) return Promise.resolve(false);
  isRequesting.value = true;

  // 核心：返回整个 Promise 链，让函数能返回 true/false
  return api.get('/post/manage/audit_list', { 
    status: 0,
    skip: 10*(pagee-1),
    limit:10
  })
  .then(res => {
    // 安全提取 posts 数组，避免 undefined 报错
    const posts = res?.posts || [];
    
    if (posts.length > 0) {
      posting_list.value[pagee] = posts;
      isNoMoreData.value = false; // 有数据重置标记
      return true; // 有数据，返回 true
    } else {
      isNoMoreData.value = true; // 无数据标记，不再请求
      return false; // 无数据，返回 false
    }
  })
  .catch(err => {
    console.error('获取失败:', err);
    isNoMoreData.value = true; // 请求失败也标记
    return false; // 请求失败，返回 false
  })
  .finally(() => {
    // 新增：释放请求锁
    isRequesting.value = false;
  });
}

const formatTimestampWithDayjs = (timestamp) => {
  // dayjs 支持秒级时间戳（传入时乘以1000转毫秒），直接格式化
  return dayjs(timestamp * 1000).format('YYYY-MM-DD HH:mm:ss');
};

function to_next(){
    // 新增：拦截无效请求（正在请求/无更多数据）
    if (isRequesting.value || isNoMoreData.value) return;

    if(page.value<Object.keys(posting_list.value).length){
        page.value+=1
        next_page.value=page.value+1
        window.scrollTo({ top: 0, behavior: 'smooth' });
        return;
    }else if(!is){
        return;
    }
    get_post_list(page.value+1)
        .then((result)=>{
            if(result){
                page.value+=1
                // 移除：删掉重复发起请求的代码
                window.scrollTo({ top: 0, behavior: 'smooth' });
                is.value=true;
                return;
            }else{
                is.value=false;
            }
        })
}

function to_last(){
    if(page.value>1){
        page.value-=1
        window.scrollTo({ top: 0, behavior: 'smooth' });
        // 新增：翻上一页重置无更多标记
        isNoMoreData.value = false;
    }
}

function openReasonModal(postId, pageNum) {
  currentPostId.value = postId;
  currentPage.value = pageNum;
  selectedReason.value = '';
  otherReason.value = '';
  showReasonModal.value = true;
}

function closeModal() {
  showReasonModal.value = false;
  selectedReason.value = '';
  otherReason.value = '';
}

async function confirmNoPost() {
  if (!selectedReason.value) {
    alert('请选择不通过原因');
    return;
  }

  let reasonText = selectedReason.value;
  if (selectedReason.value === '其他') {
    if (!otherReason.value.trim()) {
      alert('请输入具体原因');
      return;
    }
    reasonText = otherReason.value.trim();
  }

  try {
    // 发送网络请求更新状态为1（审核未通过），并附带原因
    await api.put('/post/manage/status', {
      post_id: currentPostId.value,
      status: 1,
      reason: reasonText
    });
    
    // 获取当前页的帖子数组
    const currentPagePosts = posting_list.value[currentPage.value];
    if (!currentPagePosts) return; // 页面不存在则直接返回

    // 找到目标帖子的索引
    const postIndex = currentPagePosts.findIndex(item => item.postId === currentPostId.value);
    if (postIndex !== -1) {
      // 从当前页数组中删除该帖子（保持响应式）
      currentPagePosts.splice(postIndex, 1);
      
      // 边界处理：如果当前页删空了，自动跳转到上一页
      if (currentPagePosts.length === 0 && currentPage.value > 1) {
        page.value = currentPage.value - 1;
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    }
    reallocatePosts();
    closeModal();
  } catch (error) {
    console.error('打回帖子失败:', error);
    alert('打回帖子失败，请稍后重试');
  }
}

async function YesPost(targetPostId, currentPage) {
  try {
    // 发送网络请求更新状态为3（审核通过），并附带原因
    await api.put('/post/manage/status', {
      post_id: targetPostId,
      status: 3,
      reason: '审核通过'
    });
    
    // 获取当前页的帖子数组
    const currentPagePosts = posting_list.value[currentPage];
    if (!currentPagePosts) return; // 页面不存在则直接返回

    // 找到目标帖子的索引
    const postIndex = currentPagePosts.findIndex(item => item.postId === targetPostId);
    
    if (postIndex !== -1) {
      // 从当前页数组中删除该帖子（保持响应式）
      currentPagePosts.splice(postIndex, 1);
      
      // 边界处理：如果当前页删空了，自动跳转到上一页
      if (currentPagePosts.length === 0 && currentPage > 1) {
        page.value = currentPage - 1;
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    }
    reallocatePosts();
  } catch (error) {
    console.error('通过帖子失败:', error);
    alert('通过帖子失败，请稍后重试');
  }
}

function openPostPreview(postId) {
  // 跳转到帖子预览页面
  window.open(`http://139.224.222.205/post/${postId}`, '_blank');
}

function reallocatePosts() {
  // 1. 把所有帖子合并成一个数组
  const allPosts = Object.values(posting_list.value).flat();
  // 2. 清空原字典
  posting_list.value = {};
  // 3. 重新分页（每页10条）
  allPosts.forEach((post, index) => {
    const newPage = Math.floor(index / 10) + 1;
    if (!posting_list.value[newPage]) {
      posting_list.value[newPage] = [];
    }
    posting_list.value[newPage].push(post);
  });
}
</script>

<style scoped>
/* 1. 初始化全局样式，消除默认边距和滚动条 */
:deep(html), :deep(body) {
  height: 100%;
  margin: 0;
  padding: 0;
  overflow-x: hidden; /* 禁止水平滚动 */
}

/* 新增外层容器：包裹所有内容，控制整体高度 */
.page-container {
  min-height: 100vh; /* 撑满视口高度 */
  display: flex;
  flex-direction: column; /* 垂直排列内容和分页栏 */
  justify-content: space-between; /* 内容在上，分页栏在下 */
  padding-bottom: 20px; /* 给分页栏留底部间距 */
  box-sizing: border-box;
}

/* 加载动画容器：居中且不溢出 */
.loading{
  width: 100%;
  height: 100vh; /* 撑满视口 */
  display: flex;
  align-items: center;
  justify-content: center;
}
.circle{
  width: 50px;
  height: 50px;
}

/* 内容容器：自适应高度，不溢出 */
.content{
  flex: 1; /* 自动填充剩余高度，不挤压分页栏 */
  width: 100%;
    padding: 0 24px;
  display: grid;
  grid-template-columns: repeat(auto-fit,minmax(300px,300px));
  grid-template-rows: 330px;
  gap:20px;
  cursor: default;
  user-select: none;
  outline: none;
  padding: 20px;
  box-sizing: border-box;
  margin: 0 auto;
  align-content: flex-start; /* 网格内容置顶，避免居中导致溢出 */
}

/* 空白提示：精准居中，不超出视口 */
.kong{
  grid-column: 1 / -1; /* 占满所有列 */
  display: flex;
  justify-content: center; 
  align-items: center;
  width: 100%;
  height: 100%; /* 继承content的高度，不单独设vh */
  font-size: 18px;
  color: #666;
  margin: 0; /* 消除默认边距 */
}

/* 帖子卡片样式（原有不变） */
.post{
  width: 300px;
  height: 330px;
  box-shadow: 0 2px 20px rgba(0, 0, 0, 0.08);
  border-radius: 5px;
  transition: 0.3s;
  cursor: default;
  user-select: none;
  outline: none; 
}
.post:hover{
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
  cursor: default;
  user-select: none;
  outline: none; 
}
.user-image{
  width:30px;
  height:30px;
  border-radius: 50%;
  object-fit: cover;
  object-position: center;
  border: 1px solid #ccc;
  cursor: default;
  user-select: none;
  outline: none; 
}
.post-image{
  width:92%;
  height:60%;
  border-radius: 5px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  margin: 3% 4%; 
  cursor: default;
  user-select: none;
  outline: none; 
}
.post-info{
  height: 75px;
  margin: -16px 14px;
  line-height: 0.86; 
  cursor: default;
  user-select: none;
  outline: none; 
}
.user-info{
  display: flex;
  align-items: center;
  cursor: default;
  user-select: none;
  outline: none; 
  margin: -5px 14px;
  flex: 1;
  min-width: 0; /* 允许收缩 */
}

.user-name{
  color: gray;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 100px; /* 限制最大宽度，防止溢出 */
  margin-left: 8px;
}
.info{
  display: flex;
  justify-content: space-between;
}
.check{
  display: flex;
  justify-content: space-between;
  width: 35%;
  margin: 7px 20px;
  flex-shrink: 0; /* 防止按钮被挤压 */
}
.no-button {
  padding: 7px 7px;
  background-color: #dc3545;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  flex-shrink: 0;
  transition: background-color 0.2s;
}
.no-button:hover{
  background-color: #c82333;
}
.yes-button {
  padding: 7px 12px;
  background-color: #4CAF50;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  flex-shrink: 0;
  transition: background-color 0.2s;
}
.yes-button:hover{
  background-color: #45a049;
}
/* .user-name moved above */

/* 分页栏：固定在底部上方，不溢出 */
.next-page-box{
  width: 100%;
  padding: 10px 20px;
  box-sizing: border-box;
  margin: 0 auto; /* 水平居中 */


}
.to-next{
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: default;
  user-select: none;
  outline: none; 
}
.logo{
  width: 30px;
  cursor: pointer; /* 提示可点击 */
  user-select: none;
  outline: none; 
}

/* 模态框样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background-color: white;
  border-radius: 8px;
  padding: 24px;
  width: 400px;
  max-width: 90%;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.modal-content h3 {
  margin-top: 0;
  margin-bottom: 20px;
  color: #333;
  font-size: 18px;
  text-align: center;
}

.reason-options {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.reason-option {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 8px;
  border-radius: 4px;
  transition: background-color 0.2s;
}

.reason-option:hover {
  background-color: #f5f5f5;
}

.reason-option input[type="radio"] {
  margin-right: 10px;
}

.reason-option span {
  font-size: 14px;
  color: #333;
}

.other-reason-input {
  margin-left: 10px;
  padding: 6px 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  flex: 1;
}

.other-reason-input:focus {
  outline: none;
  border-color: #4CAF50;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.modal-btn {
  padding: 8px 20px;
  border: none;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.modal-btn.cancel {
  background-color: #f5f5f5;
  color: #666;
}

.modal-btn.cancel:hover {
  background-color: #e8e8e8;
}

.modal-btn.confirm {
  background-color: #dc3545;
  color: white;
}

.modal-btn.confirm:hover {
  background-color: #c82333;
}
</style>




