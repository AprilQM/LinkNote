<template>
    <div class="loading" v-if="isLoading && isShow">
       <img src="@/assets/loading/loading.svg" class="circle"></img>
    </div>
    <div class="content" v-if="!isLoading">
      <h1>用户组管理</h1>
      <table class="user-table">
        <thead>
          <tr>
            <th>用户名</th>
            <th>用户等级</th>
            <th>注册方式</th>
            <th>注册时间</th>
            <th>操作</th>
          </tr>
        </thead>

        <tbody class="user-info">
          <tr v-for="(user, index) in user_list[page]" :key="user.user_id || index">
            
            <!-- 修改点：内部增加 .cell-content 包裹层 -->
            <td class="user-base"> 
              <div class="cell-content">
                <img :src="getFullImageUrl(user.avatar)" alt="avatar"/>
                <p>{{ user.username }}</p> 
              </div>
            </td>
            
            <td class="experience">
              <div class="cell-content">
                <p>{{ compute_user_level(user.experience) }}</p>
              </div>
            </td>
            
            <td class="register-type">
              <div class="cell-content">
                <p>{{ user.register_type==null?'无':user.register_type }}</p>
              </div>
            </td>
            
            <td class="create-at">
              <div class="cell-content">
                <p>{{ formatTime(user.created_at) }}</p>
              </div>
            </td>
            
            <td class="tool">
              <div class="cell-content">
                <div class="change" @click="editUser(user.user_id)">
                  <img src="@/assets/icon/bianji.svg" alt="edit">
                  <p>编辑</p>
                </div>
              </div>
            </td>
            
          </tr>
        </tbody>
      </table>
        <div class="next-page-box" v-if="!isLoading">
          <div class="to-next">
              <img class="logo" src="/src/assets/image/logo/last_page.svg" @click="to_last"></img>
              <p>第 {{ page }} 页</p>
              <img class="logo" src="/src/assets/image/logo/next_page.svg" @click="to_next"></img>
          </div>
        </div>
    <div v-if="!isLoading && isMode" class="window-overlay" @click="close_mode">
          <div class="window-main" @click.stop @mousedown="handleWindowMouseDown">
            <button class="close-btn" @click.stop="close_mode">×</button>
            <div class="user-detail-container">
              <div class="user-profile-side">
                <div class="avatar-container">
                  <img :src="getFullImageUrl(user_info.avatar)" alt="avatar" class="detail-avatar"/>
                  <div class="user-name">{{ user_info.username }}</div>
                  <div class="user-slogan">{{ user_info.slogan }}</div>
                </div>
                <div class="level-display">
                  <!-- <div class="level-title">用户等级</div> -->
                  <div class="level-content">
                    <LevelSVG :experience="user_info.experience"/>
                  </div>
                  <div class="experience-edit">
                    <template v-if="editingExperience">
                      <div class="edit-controls">
                        <input
                          type="number"
                          v-model="experienceInput"
                          class="exp-input"
                          min="0"
                          autofocus
                        />
                        <div class="edit-buttons">
                          <button class="save-btn" @click="saveExperience(user_info.id)">保存</button>
                          <button class="cancel-btn" @click="cancelEditExperience">取消</button>
                        </div>
                      </div>
                    </template>
                    <button v-else class="edit-exp-btn" @click="startEditExperience">
                      修改经验值
                    </button>
                  </div>
                  <div class="avatar-bg-buttons">
                    <button class="default-avatar-btn" @click="resetToDefaultAvatar">
                      更改为默认头像
                    </button>
                    <button class="default-bg-btn" @click="resetToDefaultBackground">
                      更改为默认背景
                    </button>
                    <button class="reset-password-btn" @click="resetUserPassword">
                      重置用户密码
                    </button>
                  </div>
                  <div class="level-info-text">
                    {{ levelInfoText }}
                  </div>
                </div>
              </div>
              <div class="user-info-side">
                <div class="info-section">
                  <h3>基本信息</h3>
                  <div class="info-row">
                    <span class="info-label">用户ID：</span>
                    <span class="info-value" id="text-auto">{{ user_info.id }}</span>
                  </div>
                  <div class="info-row">
                    <span class="info-label">用户名：</span>
                    <template v-if="editingField === 'username'">
                      <input
                        type="text"
                        v-model="editValue"
                        @keyup.enter="finishUsernameEdit(user_info.id)"
                        @blur="cancelEdit"
                        class="edit-input"
                        autofocus
                      />
                    </template>
                    <span v-else class="info-value editable" @dblclick="startEditUsername(user_info.username || '')">
                      {{ user_info.username || '暂无' }}
                    </span>
                  </div>
                  <div class="info-row">
                    <span class="info-label">个性签名：</span>
                    <template v-if="editingField === 'slogan'">
                      <input
                        type="text"
                        v-model="editValue"
                        @keyup.enter="finishSloganEdit(user_info.id)"
                        @blur="cancelEdit"
                        class="edit-input"
                        autofocus
                      />
                    </template>
                    <span v-else class="info-value editable" @dblclick="startEditSlogan(user_info.slogan || '')">
                      {{ user_info.slogan || '暂无' }}
                    </span>
                  </div>
                </div>
                
                <div class="info-section">
                  <h3>账户信息</h3>
                  <div class="info-row">
                    <span class="info-label">注册方式：</span>
                    <span class="info-value">{{ user_info.register_type || '无' }}</span>
                  </div>
                  <div class="info-row">
                    <span class="info-label">注册凭证：</span>
                    <span class="info-value">{{ user_info.register_value || '无' }}</span>
                  </div>
                </div>
                
                <div class="info-section">
                  <h3>状态信息</h3>
                  <div class="info-row">
                    <span class="info-label">用户身份：</span>
                    <span class="info-value status-badge" :class="user_info.is_admin ? 'admin' : 'user'">
                      {{ user_info.is_admin ? '管理员' : '普通用户' }}
                    </span>
                  </div>
                  <div class="info-row">
                    <span class="info-label">用户状态：</span>
                    <span class="info-value status-badge" :class="user_info.is_ban ? 'banned' : 'normal'">
                      {{ user_info.is_ban ? '封禁中' : '正常' }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
    </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import api, { BASE_URL } from '@/utils/api';
import dayjs from 'dayjs';
import levelBar from '@/components/levelBar.vue';
import LevelSVG from '@/components/levelSVG.vue';
import { useUser } from '@/stores/useUserStore';
// import { useUser } from '@/stores/useUserStore';
const isLoading = ref(true);
const isShow = ref(true);
const page = ref(1);
const next_page = ref(1);
const isFetching = ref(false);
const hasMore = ref(true);
const limit = 20; // 每页条数
const isMode = ref(false);
const user_info = ref();
const useStore =useUser();
function compute_user_level(experience) {
  const thresholds = [0, 20, 150, 250, 400, 600, 850, 1150];
  let level = 1;
  for (let i = 1; i < thresholds.length; i++) {
    if (experience >= thresholds[i]) {
      level = i + 1;
    } else {
      break;
    }
  }
  return level;
}
// 获取用户列表的函数
const fetchUserList = async (pageNum) => {
  if (isFetching.value) return false;
  
  // 如果已经缓存了该页数据，直接返回true
  if (user_list.value[pageNum]) {
    console.log(`第 ${pageNum} 页数据已缓存，跳过请求`);
    return true;
  }
  
  const skip = (pageNum - 1) * limit;
  
  isFetching.value = true;
  
  try {
    // 确保参数是数字类型
    const skipNum = Number(skip);
    const limitNum = Number(limit);
    
    console.log(`正在请求第 ${pageNum} 页数据，skip: ${skipNum}, limit: ${limitNum}`);
    
    // 构建完整的请求URL用于调试
    const params = new URLSearchParams();
    params.append('skip', skipNum.toString());
    params.append('limit', limitNum.toString());
    const fullUrl = `/api/user/user_list?${params.toString()}`;
    console.log(`完整请求URL: ${fullUrl}`);
    
    // 使用api.js提供的axios实例发送请求
    const response = await api.get(`/user/user_list?skip=${skipNum}&limit=${limitNum}`, {
      // 禁用缓存
      headers: {
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
        'Expires': '0'
      }
    });
    
    console.log(`第 ${pageNum} 页响应数据:`, response);
    
    // api.js的响应拦截器已经处理了响应数据，response 可能是处理后的数据
    let users = [];
    
    // 情况1: 响应本身就是数组
    if (Array.isArray(response)) {
      console.log(`情况1: 响应是数组，长度: ${response.length}`);
      users = response;
    }
    // 情况2: 响应是对象，且包含users属性
    else if (response && response.users && Array.isArray(response.users)) {
      console.log(`情况2: 响应包含users数组，长度: ${response.users.length}`);
      users = response.users;
    }
    // 情况3: 响应是对象，包含data属性，且data是数组
    else if (response && response.data && Array.isArray(response.data)) {
      console.log(`情况3: 响应包含data数组，长度: ${response.data.length}`);
      users = response.data;
    }
    // 情况4: 响应是对象，包含data属性，且data是对象，其中包含users数组
    else if (response && response.data && response.data.users && Array.isArray(response.data.users)) {
      console.log(`情况4: 响应包含data.users数组，长度: ${response.data.users.length}`);
      users = response.data.users;
    }
    // 情况5: 响应是对象，包含data属性，但data是对象，尝试查找其中的数组字段
    else if (response && response.data && typeof response.data === 'object') {
      console.log('情况5: 响应包含data对象，尝试查找数组字段');
      // 遍历data对象的所有属性，寻找数组
      for (const key in response.data) {
        if (Array.isArray(response.data[key])) {
          users = response.data[key];
          console.log(`从data.${key}中提取到数组，长度: ${users.length}`);
          break;
        }
      }
      // 如果仍然没有找到，检查data本身是否可能是users数组（但data是对象，不是数组）
    }
    // 情况6: 未知格式，直接打印响应
    else {
      console.log('未知响应格式:', response);
      // 尝试直接提取任何数组类型的属性
      if (response && typeof response === 'object') {
        for (const key in response) {
          if (Array.isArray(response[key])) {
            users = response[key];
            console.log(`从${key}中提取到数组，长度: ${users.length}`);
            break;
          }
        }
      }
    }
    
    console.log(`提取到的用户数据长度: ${users.length}`);
    
    // 安全验证：如果users为空数组，尝试从原始响应中查找
    if (users.length === 0 && response && typeof response === 'object') {
      console.log('users为空，尝试深度搜索响应中的数组');
      const findArray = (obj, depth = 0) => {
        if (depth > 3) return null; // 防止无限递归
        for (const key in obj) {
          if (Array.isArray(obj[key])) {
            return obj[key];
          }
          if (typeof obj[key] === 'object' && obj[key] !== null) {
            const found = findArray(obj[key], depth + 1);
            if (found) return found;
          }
        }
        return null;
      };
      const foundArray = findArray(response);
      if (foundArray) {
        users = foundArray;
        console.log(`深度搜索找到数组，长度: ${users.length}`);
      }
    }
    
    if (users && users.length > 0) {
      // 将数据存入user_list字典
      user_list.value[pageNum] = users;
      console.log(`第 ${pageNum} 页数据已缓存，共 ${users.length} 条记录`);
      
      // 判断是否还有更多数据
      if (users.length < limit) {
        hasMore.value = false;
        console.log(`第 ${pageNum} 页数据不足 ${limit} 条，标记为无更多数据`);
      } else {
        hasMore.value = true;
        console.log(`第 ${pageNum} 页数据满 ${limit} 条，可能还有更多数据`);
      }
      return true;
    } else {
      hasMore.value = false;
      console.log(`第 ${pageNum} 页无数据或数据为空`);
      return false;
    }
  } catch (error) {
    console.error(`获取第 ${pageNum} 页数据失败:`, error);
    // 错误处理，可以在这里显示用户友好的消息
    return false;
  } finally {
    isFetching.value = false;
  }
};

// 初始化时获取第一页数据
onMounted(async () => {
  await fetchUserList(1);
  useStore.restoreFromStorage();
  const timer = setTimeout(() => {
    isLoading.value = false;
    clearTimeout(timer);
  }, 5);
});

const formatTime = (timestamp) => {
  return dayjs(timestamp * 1000).format('YYYY-MM-DD HH:mm:ss');
};

const getFullImageUrl = (path) => {
    if (!path) return '/src/assets/image/test2.webp';
    if (path.startsWith('http://') || path.startsWith('https://')) {
        return path;
    }
    const baseUrl = BASE_URL;
    return baseUrl + (path.startsWith('/') ? path : '/' + path);
};

async function to_next() {
  // 如果正在获取数据，直接返回
  if (isFetching.value) {
    return;
  }
  
  const nextPage = page.value + 1;
  
  // 先检查是否还有更多数据
  if (!hasMore.value && !user_list.value[nextPage]) {
    return;
  }
  
  // 获取下一页数据
  const success = await fetchUserList(nextPage);
  
  if (success) {
    // 翻页成功
    page.value = nextPage;
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
}

function to_last() {
  if (page.value > 1) {
    page.value -= 1;
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
}

// 编辑用户
async function editUser(userId) {
  const response = await api.get(`/user/${userId}`)
  user_info.value = response
  console.log(user_info)
  isMode.value=true
  document.body.style.overflow = 'hidden';
    // 可选：保存滚动位置，防止滚动条消失时页面跳动
    document.body.style.position = 'fixed';
    document.body.style.top = `-${window.scrollY}px`;
    document.body.style.width = '100%';
}
function close_mode(){
  isMode.value=false
  user_info.value=null
  const scrollY = document.body.style.top;
  document.body.style.overflow = '';
  document.body.style.position = '';
  document.body.style.top = '';
  document.body.style.width = '';
  // 恢复滚动位置
  if (scrollY) {
    window.scrollTo(0, parseInt(scrollY || '0') * -1);
  }
}

const user_list = ref({});

// 编辑相关状态
const editingField = ref(null);
const editValue = ref('');

// 开始编辑用户名
function startEditUsername(value) {
  editingField.value = 'username';
  editValue.value = value;
}

// 完成用户名编辑（回车触发）
async function finishUsernameEdit(id) {
  if(user_info.value.is_system==true){
    alert("系统账号信息无法修改");
    return;
  }
  if (editingField.value === 'username' && user_info.value) {
    // 更新本地数据
    user_info.value.username = editValue.value;
    // 更新外部用户列表中的用户名
    for (const pageNum in user_list.value) {
      const users = user_list.value[pageNum];
      if (users) {
        const index = users.findIndex(user => user.user_id === id);
        if (index !== -1) {
          users[index].username = editValue.value;
          break; // 找到并更新后退出循环
        }
      }
    }
    // 这里留空，后续可以添加API请求
    await api.put("/user/update_by_admin/basic", { "user_id":id,"username": editValue.value })
    // 可以在这里调用API：await api.put(`/user/${user_info.value.id}`, { username: editValue.value })
    console.log('用户名修改为:', editValue.value);
  }
  editingField.value = null;
  editValue.value = '';
}

// 开始编辑个性签名
function startEditSlogan(value) {
  editingField.value = 'slogan';
  editValue.value = value;
}

// 完成个性签名编辑（回车触发）
async function finishSloganEdit(id) {
  if(user_info.value.is_system==true){
    alert("系统账号信息无法修改");
    return;
  }
  if (editingField.value === 'slogan' && user_info.value) {
    // 更新本地数据
    user_info.value.slogan = editValue.value;
    // 这里留空，后续可以添加API请求
    await api.put("/user/update_by_admin/basic", { "user_id":id,"slogan": editValue.value })
    // 可以在这里调用API：await api.put(`/user/${user_info.value.id}`, { slogan: editValue.value })
    console.log('个性签名修改为:', editValue.value);
  }
  editingField.value = null;
  editValue.value = '';
}

// 取消编辑
function cancelEdit() {
  editingField.value = null;
  editValue.value = '';
}

// 处理窗口内鼠标按下事件，用于点击外部取消编辑
function handleWindowMouseDown(event) {
  if (!editingField.value) return;
  
  // 检查点击目标是否在编辑输入框内
  const isEditInput = event.target.closest('.edit-input');
  if (!isEditInput) {
    // 点击了输入框外部，取消编辑
    cancelEdit();
  }
}

// 计算用户等级
const userLevel = computed(() => {
  if (!user_info.value || user_info.value.experience === undefined) return 1;
  return compute_user_level(user_info.value.experience);
});

// 经验值编辑相关状态
const editingExperience = ref(false);
const experienceInput = ref('');

// 开始编辑经验值
function startEditExperience() {
  editingExperience.value = true;
  experienceInput.value = user_info.value?.experience?.toString() || '0';
}

// 保存经验值修改
async function saveExperience(id) {
  if (!user_info.value) return;
  if(user_info.value.is_system==true){
    alert("系统账号信息无法修改！")
    return;
  }
  const newExperience = parseInt(experienceInput.value) || 0;
  // 这里留空，后续可以添加API请求
  await api.put("/user/update_by_admin/basic", { "user_id":id,"experience": newExperience })
  // 例如：await api.put(`/user/${user_info.value.id}`, { experience: newExperience })
  
  // 更新本地数据
  user_info.value.experience = newExperience;
  
  // 更新外部用户列表中的经验值
  for (const pageNum in user_list.value) {
    const users = user_list.value[pageNum];
    if (users) {
      const index = users.findIndex(user => user.user_id === id);
      if (index !== -1) {
        users[index].experience = newExperience;
        break; // 找到并更新后退出循环
      }
    }
  }
  
  editingExperience.value = false;
}

// 取消编辑经验值
function cancelEditExperience() {
  editingExperience.value = false;
  experienceInput.value = '';
}

// 更改为默认头像
async function resetToDefaultAvatar() {
  if (!user_info.value || user_info.value.is_system === true) {
    alert("系统账号信息无法修改！");
    return;
  }
  if (!confirm("确定要将用户头像重置为默认头像吗？此操作不可撤销。")) {
    return;
  }
  const userId = user_info.value.id;
  // 这里可以调用API将头像重置为默认
  await api.put("/user/update_by_admin/reset", { "user_id": userId, "reset_avatar": true })
  console.log('重置用户头像为默认', userId);
  alert("头像已重置为默认！");
}

// 更改为默认背景
async function resetToDefaultBackground() {
  
  if (!user_info.value || user_info.value.is_system === true) {
    alert("系统账号信息无法修改！");
    return;
  }
  if (!confirm("确定要将用户背景重置为默认背景吗？此操作不可撤销。")) {
    return;
  }
  const userId = user_info.value.id;
  // 这里可以调用API将背景重置为默认
  await api.put("/user/update_by_admin/reset", { "user_id": userId, "reset_background": true })
  console.log('重置用户背景为默认', userId);
  alert("背景已重置为默认！");
  // 更新本地数据
  // user_info.value.background = null; // 如果有背景字段的话
}

// 重置用户密码
async function resetUserPassword() {
  
  const my_info = useStore.is_admin
  console.log(my_info)
  if(!my_info){
    alert("没有操作权限！")
    return;
  }
  if (!user_info.value || user_info.value.is_system === true) {
    alert("系统账号信息无法修改！");
    return;
  }
  if (!confirm("确定要重置用户密码吗？重置后密码将恢复为默认密码（111111），此操作不可撤销。")) {
    return;
  }
  const userId = user_info.value.id;
  // 这里可以调用API重置密码
  await api.put("/user/update_by_admin/reset", { "user_id": userId, "reset_password": true })
  console.log('重置用户密码', userId);
  alert("用户密码已重置为默认密码（111111）！");
}

// 等级信息文本计算属性
const levelInfoText = computed(() => {
  if (!user_info.value || user_info.value.experience === undefined) return '';
  const experience = user_info.value.experience;
  const thresholds = [0, 20, 150, 250, 400, 600, 850, 1150];
  let currentLevel = compute_user_level(experience);
  let nextLevelExp = thresholds[currentLevel] || thresholds[thresholds.length - 1];
  let needExp = nextLevelExp - experience;
  
  if (currentLevel >= thresholds.length) {
    return `当前等级: ${currentLevel} (已满级)`;
  } else {
    // 构建详细的等级信息
    let info = `当前等级: ${currentLevel}，经验: ${experience}`;
    info += `\n还需 ${needExp} 经验升级到 ${currentLevel + 1} 级`;
    info += `\n等级信息: 1级(0), 2级(20), 3级(150), 4级(250), 5级(400), 6级(600), 7级(850), 8级(1150)`;
    return info;
  }
});

</script>

<style scoped>
    .loading {
        width: 100%;
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .content{
        width: 100%;
        height: 100%;
        padding: 0 48px;
        box-sizing: border-box;
    }

    .circle {
        width: 50px;
        height: 50px;
    }

    .user-table {
        table-layout: fixed;
        width: 100%;
        border-collapse: collapse;
    }

    .user-table thead {
        font-size: 20px;
        border-bottom: 1px solid #ddd;
    }

    .user-table thead th {
        vertical-align: middle;
        padding: 8px 0;
        text-align: center;
    }

    .user-table tbody tr {
        border-bottom: 1px solid #ddd;
    }

    /* --- 核心修改开始 --- */

    /* 1. td 保持默认的 table-cell 布局，确保行结构正常 */
    .user-info tr td {
        vertical-align: middle; /* 垂直居中（针对非 flex 内容） */
        padding: 0;             /* 清除 td 的 padding，交给内部 div 控制 */
        height: auto;
        box-sizing: border-box;
    }

    /* 2. 新增 .cell-content 类，由它来承担 Flex 布局任务 */
    .cell-content {
        display: flex;
        align-items: center;    /* 关键：内部元素垂直居中 */
        width: 100%;
        height: 100%;           /* 填满 td 的高度 */
        box-sizing: border-box;
        padding: 6px 0;         /* 将原本 td 的 padding 移到这里 */
    }

    /* 3. 针对不同列设置水平对齐方式 (justify-content) */
    .user-base .cell-content {
        justify-content: flex-start;
        padding-left: 20px;
    }

    .experience .cell-content,
    .register-type .cell-content,
    .create-at .cell-content {
        justify-content: center;
    }

    .tool .cell-content {
        justify-content: center;
    }

    /* 4. 清理内部元素的默认 margin */
    .cell-content p {
        margin: 0;
        line-height: 1.2;
    }

    /* --- 核心修改结束 --- */

    .user-base img {
        width: 40px;
        height: 40px;
        border-radius: 15px;
        margin-right: 15px;
        display: block; 
    }

    .user-base p {
        font-size: 14px;
    }

    .tool img {
        width: 18px;
        height: 18px;
        display: block;
    }

    .change {
        display: inline-flex;
        color: #1890FF;
        align-items: center;
        gap: 4px;
        cursor: pointer;
    }

    .change p {
        font-size: 13px;
    }

    .change:hover{
      transform: scale(1.1x);
      color: #0156f5;
      transition: 0.4s;
    }

    .experience p,
    .register-type p {
        font-size: 14px;
    }

    .create-at p {
        font-size: 13px;
    }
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
.window-overlay{
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.window-main{
  background: white;
  border-radius: 16px;
  width: 850px;
  height: 700px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
  overflow: hidden;
  padding: 30px;
  box-sizing: border-box;
  position: relative;
}

.close-btn {
  position: absolute;
  top: 20px;
  right: 20px;
  font-size: 24px;
  line-height: 1;
  cursor: pointer;
  z-index: 1001;
  color: #666;
  background: none;
  border: none;
  padding: 0;
  width: auto;
  height: auto;
}

.close-btn:hover {
  color: #333;
}

.user-detail-container {
  display: flex;
  height: 100%;
  gap: 40px;
}

.user-profile-side {
  flex: 0 0 300px;
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.avatar-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.detail-avatar {
  width: 150px;
  height: 150px;
  border-radius: 50%;
  object-fit: cover;
  border: 4px solid #f0f0f0;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.user-name {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  text-align: center;
}

.user-slogan {
  font-size: 14px;
  color: #666;
  text-align: center;
  line-height: 1.4;
  max-width: 250px;
  word-break: break-word;
}

.level-display {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.level-title {
  font-size: 16px;
  font-weight: 500;
  color: #495057;
}

.level-content {
  width: 70px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.user-info-side {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 25px;
  padding-right: 10px;
  max-height: 100%;
}

.info-section {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 18px;
}

.info-section h3 {
  margin: 0 0 15px 0;
  font-size: 18px;
  font-weight: 600;
  color: #343a40;
  border-bottom: 1px solid #dee2e6;
  padding-bottom: 8px;
}

.info-row {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e9ecef;
}

.info-row:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.info-label {
  flex: 0 0 100px;
  font-size: 14px;
  color: #6c757d;
  font-weight: 500;
}

.info-value {
  flex: 1;
  font-size: 15px;
  color: #212529;
  word-break: break-word;
}

.status-badge {
  display: inline-block;
  padding: 8px 4px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
  max-width: 90px;
  text-align: center;
  white-space: nowrap;
}

.status-badge.admin {
  background-color: #e3f2fd;
  color: #1976d2;
}

.status-badge.user {
  background-color: #e8f5e9;
  color: #388e3c;
}

.status-badge.normal {
  background-color: #e8f5e9;
  color: #388e3c;
}

.status-badge.banned {
  background-color: #ffebee;
  color: #d32f2f;
}

/* 编辑相关样式 */
.editable {
  cursor: pointer;
  padding: 2px 4px;
  border-radius: 4px;
  transition: background-color 0.2s;
}

.editable:hover {
  background-color: #f0f9ff;
  outline: 1px dashed #1890ff;
}

.edit-input {
  flex: 1;
  padding: 4px 8px;
  border: 1px solid #1890ff;
  border-radius: 4px;
  font-size: 15px;
  color: #212529;
  outline: none;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.2);
  transition: border-color 0.2s, box-shadow 0.2s;
  cursor: auto;
}

.edit-input:focus {
  border-color: #1890ff;
  box-shadow: 0 0 0 3px rgba(24, 144, 255, 0.2);
}

/* 经验值编辑样式 */
.experience-edit {
  width: 100%;
  margin-top: 10px;
}

.edit-controls {
  display: flex;
  flex-direction: column;
  gap: 8px;
  width: 100%;
}

.exp-input {
  width: 100%;
  padding: 6px 10px;
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  font-size: 14px;
  box-sizing: border-box;
  cursor: auto;
}

.exp-input:focus {
  border-color: #1890ff;
  outline: none;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.1);
}

.edit-buttons {
  display: flex;
  gap: 8px;
}

.save-btn, .cancel-btn, .edit-exp-btn {
  padding: 4px 12px;
  border: 1px solid transparent;
  border-radius: 4px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.save-btn {
  background-color: #1890ff;
  color: white;
  border-color: #1890ff;
  flex: 1;
}

.save-btn:hover {
  background-color: #40a9ff;
  border-color: #40a9ff;
}

.cancel-btn {
  background-color: #f5f5f5;
  color: rgba(0, 0, 0, 0.85);
  border-color: #d9d9d9;
  flex: 1;
}

.cancel-btn:hover {
  background-color: #e6e6e6;
  border-color: #d9d9d9;
  color: rgba(0, 0, 0, 0.85);
}

.edit-exp-btn {
  width: 100%;
  background-color: #f5f5f5;
  color: rgba(0, 0, 0, 0.85);
  border: 1px solid #d9d9d9;
}

.edit-exp-btn:hover {
  background-color: #e6e6e6;
  border-color: #d9d9d9;
  color: rgba(0, 0, 0, 0.85);
}

/* 头像、背景和重置密码按钮样式 */
.avatar-bg-buttons {
  display: flex;
  gap: 8px;
  width: 100%;
  margin-top: 10px;
}

.default-avatar-btn,
.default-bg-btn,
.reset-password-btn {
  flex: 1;
  padding: 4px 8px;
  border: 1px solid #d9d9d9;
  border-radius: 4px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
  background-color: #f5f5f5;
  color: rgba(0, 0, 0, 0.85);
}

.default-avatar-btn:hover,
.default-bg-btn:hover,
.reset-password-btn:hover {
  background-color: #e6e6e6;
  border-color: #d9d9d9;
  color: rgba(0, 0, 0, 0.85);
}

/* 重置密码按钮特殊样式（可选，使其更显眼） */
.reset-password-btn {
  background-color: #fff2f0;
  border-color: #ffccc7;
  color: #cf1322;
}

.reset-password-btn:hover {
  background-color: #ffccc7;
  border-color: #ffa39e;
  color: #a8071a;
}

/* 等级信息文本样式 */
.level-info-text {
  font-size: 11px;
  color: #999;
  text-align: center;
  line-height: 1.4;
  margin-top: 8px;
  width: 100%;
  word-break: break-word;
}

#text-auto{
  user-select: text
}
</style>



