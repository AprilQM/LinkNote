<template>
    <!-- 加载动画 -->
    <div class="loading" v-if="isLoading && isShow">
        <img src="@/assets/loading/loading.svg" class="circle">
    </div>
    <div class="group-container" v-if="!isLoading">
        <!-- 页面头部 -->
        <div class="header">
            <h1>用户组管理</h1>
            <button class="add-btn" @click="showAddForm = !showAddForm">+ 添加组</button>
        </div>
        
        <!-- 添加组表单 -->
        <div class="add-form" v-if="showAddForm">
            <input v-model="newGroup.name" placeholder="组名称" class="form-input">
            <input v-model="newGroup.description" placeholder="组描述" class="form-input">
            <button class="submit-btn" @click="addGroup">添加</button>
            <button class="cancel-btn" @click="showAddForm = false">取消</button>
        </div>

        <!-- 组卡片网格 -->
        <div class="group-grid">
            <div v-for="item in group" :key="item.id" class="group-card" @click="openMemberModal(item)">
                <div class="card-content">
                    <h3 class="group-name">{{ item.name }}</h3>
                    <p class="group-description">{{ item.description }}</p>
                    <div class="card-footer">
                        <span class="group-id">ID: {{ item.id }}</span>
                        <button class="delete-btn" @click.stop="deleteGroup(item.id)">删除</button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- 成员管理模态框 -->
    <div class="modal-overlay" v-if="showMemberModal" @click="closeMemberModal">
        <div class="modal-content" @click.stop>
            <div class="modal-header">
                <h2>{{ selectedGroup ? selectedGroup.name : '' }} 的成员</h2>
                <button class="close-btn" @click="closeMemberModal">×</button>
            </div>
            
            <!-- 模态框操作栏 -->
            <div class="modal-actions">
                <button class="manage-btn" @click="toggleManageMode">
                    {{ isManageMode ? '退出管理' : '管理成员' }}
                </button>
                <button v-if="isManageMode" class="delete-selected-btn" @click="deleteSelectedMembers" :disabled="selectedMemberIds.length === 0">
                    删除选中成员 ({{ selectedMemberIds.length }})
                </button>
                <!-- 添加成员按钮（暂时不做功能） -->
                <button class="add-member-btn">添加成员</button>
            </div>
            
            <!-- 成员列表 -->
            <div class="members-list">
                <div v-for="member in currentGroupMembers" :key="member.user_id" class="member-item">
                    <div class="member-info">
                        <span class="member-id">用户ID: {{ member.user_id }}</span>
                        <span class="member-power">权限: {{ member.user_power }}</span>
                        <span class="member-joined">加入时间: {{ formatTime(member.joined_at) }}</span>
                    </div>
                    <div class="member-actions" v-if="isManageMode">
                        <input type="checkbox" :checked="selectedMemberIds.includes(member.user_id)" 
                               @change="toggleMemberSelection(member.user_id)">
                    </div>
                </div>
                <div v-if="currentGroupMembers.length === 0" class="empty-members">
                    该组暂无成员
                </div>
            </div>
        </div>
    </div>

    <!-- 组删除确认弹窗 -->
    <CheckModal 
        v-model="showDeleteGroupConfirm"
        title="删除组确认"
        message="确定要删除这个组吗？此操作不可撤销。"
        @confirm="confirmDeleteGroup"
        @cancel="showDeleteGroupConfirm = false"
    />

    <!-- 成员批量删除确认弹窗 -->
    <CheckModal 
        v-model="showDeleteMembersConfirm"
        :title="`删除成员确认`"
        :message="`确定要删除选中的 ${pendingDeleteMembers.length} 个成员吗？`"
        @confirm="confirmDeleteMembers"
        @cancel="cancelDeleteMembers"
    />
</template>

<script setup>
import { onMounted, ref, computed } from 'vue';
import CheckModal from '@/components/check.vue';

// 加载状态
const isLoading = ref(true)
const isShow = ref(true)
// 添加组表单显示状态
const showAddForm = ref(false)
// 新组表单数据
const newGroup = ref({
    name: '',
    description: ''
})

// 成员管理相关状态
const selectedGroup = ref(null) // 当前选中的组
const showMemberModal = ref(false) // 成员模态框显示状态
const isManageMode = ref(false) // 是否处于管理模式
const selectedMemberIds = ref([]) // 选中的成员ID列表

// 弹窗相关状态
const showDeleteGroupConfirm = ref(false) // 删除组确认弹窗显示状态
const showDeleteMembersConfirm = ref(false) // 删除成员确认弹窗显示状态
const pendingDeleteGroupId = ref(null) // 待删除的组ID
const pendingDeleteMembers = ref([]) // 待删除的成员ID列表

onMounted(() => {
  // 设置定时器：3秒后隐藏（销毁）加载组件
  const timer = setTimeout(() => {
    isLoading.value = false; // 置为false，组件会被销毁
    clearTimeout(timer); // 清除定时器（避免内存泄漏）
  }, 500); // 这里的3000是毫秒，可根据需求调整（比如2000=2秒）
});

// 组数据列表（模拟数据）
const group = ref([
    {"id":265280824443648,"owner_id":265280824434816,"name":"default","slug":"default","description":"所有新用户自动加入的默认","created_at":1768833026},
    {"id":265280824451840,"owner_id":265280824434816,"name":"ban","slug":"ban","description":"封禁用户的组","created_at":1768833026},
    {"id":265280824460032,"owner_id":265280824434816,"name":"admin","slug":"admin","description":"系统管理员专用群组","created_at":1768833026},
    {"id":265281516471040,"owner_id":265281516441728,"name":"friend","slug":"265281516441728_friend","description":"好友，1768833195","created_at":1768833195},
    {"id":265281516471041,"owner_id":265281516441729,"name":"family","slug":"family_group","description":"家庭成员群组","created_at":1768833200},
    {"id":265281516471042,"owner_id":265281516441730,"name":"work","slug":"work_team","description":"工作团队协作群","created_at":1768833205},
    {"id":265281516471043,"owner_id":265281516441731,"name":"project-alpha","slug":"project_alpha","description":"Alpha项目开发组","created_at":1768833210},
    {"id":265281516471044,"owner_id":265281516441732,"name":"gaming","slug":"gaming_club","description":"游戏玩家俱乐部","created_at":1768833215},
    {"id":265281516471045,"owner_id":265281516441733,"name":"study","slug":"study_group","description":"学习讨论小组","created_at":1768833220},
    {"id":265281516471046,"owner_id":265281516441734,"name":"travel","slug":"travel_buddies","description":"旅行伙伴群组","created_at":1768833225}
])

// 组成员关系数据（模拟数据）
const group_member= ref([
    {"group_id":265280824443648,"user_id":265280824434816,"user_power":10,"joined_at":1768833026},
    {"group_id":265280824443648,"user_id":265281516441728,"user_power":0,"joined_at":1768833195},
    {"group_id":265280824443648,"user_id":265281516441729,"user_power":5,"joined_at":1768833201},
    {"group_id":265280824451840,"user_id":265281516441730,"user_power":1,"joined_at":1768833202},
    {"group_id":265280824451840,"user_id":265281516441731,"user_power":1,"joined_at":1768833203},
    {"group_id":265280824460032,"user_id":265280824434816,"user_power":10,"joined_at":1768833026},
    {"group_id":265280824460032,"user_id":265281516441732,"user_power":5,"joined_at":1768833204},
    {"group_id":265281516471040,"user_id":265281516441728,"user_power":8,"joined_at":1768833205},
    {"group_id":265281516471040,"user_id":265281516441733,"user_power":3,"joined_at":1768833206},
    {"group_id":265281516471041,"user_id":265281516441734,"user_power":7,"joined_at":1768833207},
    {"group_id":265281516471041,"user_id":265281516441735,"user_power":6,"joined_at":1768833208},
    {"group_id":265281516471042,"user_id":265281516441736,"user_power":9,"joined_at":1768833209},
    {"group_id":265281516471042,"user_id":265281516441729,"user_power":4,"joined_at":1768833210},
    {"group_id":265281516471043,"user_id":265281516441730,"user_power":8,"joined_at":1768833211},
    {"group_id":265281516471043,"user_id":265281516441737,"user_power":7,"joined_at":1768833212},
    {"group_id":265281516471044,"user_id":265281516441731,"user_power":3,"joined_at":1768833213},
    {"group_id":265281516471044,"user_id":265281516441738,"user_power":2,"joined_at":1768833214},
    {"group_id":265281516471045,"user_id":265281516441739,"user_power":6,"joined_at":1768833215},
    {"group_id":265281516471045,"user_id":265281516441732,"user_power":5,"joined_at":1768833216},
    {"group_id":265281516471046,"user_id":265281516441733,"user_power":7,"joined_at":1768833217}
])

/**
 * 计算当前选中组的成员列表
 * @returns {Array} 当前组的成员数组
 */
const currentGroupMembers = computed(() => {
    if (!selectedGroup.value) return []
    return group_member.value.filter(member => member.group_id === selectedGroup.value.id)
})

/**
 * 添加新组
 * 验证输入，生成新组ID和slug，将新组添加到列表
 */
const addGroup = () => {
    if (!newGroup.value.name.trim()) {
        alert('组名称不能为空')
        return
    }
    const maxId = Math.max(...group.value.map(g => g.id))
    const newId = maxId + 1
    const groupToAdd = {
        id: newId,
        owner_id: 1000, // 默认所有者ID
        name: newGroup.value.name,
        slug: newGroup.value.name.toLowerCase().replace(/\s+/g, '-'),
        description: newGroup.value.description,
        created_at: Math.floor(Date.now() / 1000)
    }
    group.value.push(groupToAdd)
    console.log('添加组:')
    console.log('  组ID:', groupToAdd.id)
    console.log('  组名称:', groupToAdd.name)
    console.log('  完整对象:', groupToAdd)
    newGroup.value.name = ''
    newGroup.value.description = ''
    showAddForm.value = false
}

/**
 * 删除组（触发确认弹窗）
 * 检查是否为受保护组（default, ban, admin），如果是则阻止删除
 * 设置待删除组ID并显示确认弹窗
 * @param {number} id - 要删除的组ID
 */
const deleteGroup = (id) => {
    // 检查是否为不允许删除的特殊组（default, ban, admin）
    const protectedGroups = ['default', 'ban', 'admin'];
    const groupToDelete = group.value.find(item => item.id === id);
    if (groupToDelete && protectedGroups.includes(groupToDelete.name)) {
        alert('系统默认组（default, ban, admin）不可删除');
        return;
    }
    
    // 设置待删除组ID并显示确认弹窗
    pendingDeleteGroupId.value = id;
    showDeleteGroupConfirm.value = true;
}

/**
 * 确认删除组
 * 从组列表中删除指定的组，并在控制台打印删除信息
 */
const confirmDeleteGroup = () => {
    const id = pendingDeleteGroupId.value;
    const index = group.value.findIndex(item => item.id === id)
    if (index !== -1) {
        const deletedGroup = group.value[index]
        group.value.splice(index, 1)
        console.log('删除组:')
        console.log('  组ID:', deletedGroup.id)
        console.log('  组名称:', deletedGroup.name)
        console.log('  完整对象:', deletedGroup)
    }
    showDeleteGroupConfirm.value = false;
    pendingDeleteGroupId.value = null;
}

/**
 * 打开成员管理模态框
 * 设置选中的组，显示模态框，重置管理模式和选中状态
 * @param {Object} group - 要查看成员的组对象
 */
const openMemberModal = (group) => {
    selectedGroup.value = group
    showMemberModal.value = true
    isManageMode.value = false // 重置管理模式
    selectedMemberIds.value = [] // 清空选中
}

/**
 * 关闭成员管理模态框
 * 隐藏模态框，清空选中组，重置管理模式和选中状态
 */
const closeMemberModal = () => {
    showMemberModal.value = false
    selectedGroup.value = null
    isManageMode.value = false
    selectedMemberIds.value = []
}

/**
 * 切换管理模式
 * 在管理/普通模式之间切换，退出管理模式时清空选中成员
 */
const toggleManageMode = () => {
    isManageMode.value = !isManageMode.value
    if (!isManageMode.value) {
        selectedMemberIds.value = [] // 退出管理模式时清空选中
    }
}

/**
 * 切换成员选择状态
 * 如果成员未选中则添加，已选中则移除
 * @param {number} userId - 要切换选择的用户ID
 */
const toggleMemberSelection = (userId) => {
    const index = selectedMemberIds.value.indexOf(userId)
    if (index === -1) {
        selectedMemberIds.value.push(userId)
    } else {
        selectedMemberIds.value.splice(index, 1)
    }
}

/**
 * 删除选中的成员（触发确认弹窗）
 * 检查是否有选中的成员，设置待删除成员并显示确认弹窗
 */
const deleteSelectedMembers = () => {
    if (selectedMemberIds.value.length === 0) return
    
    // 设置待删除成员并显示确认弹窗
    pendingDeleteMembers.value = selectedMemberIds.value;
    showDeleteMembersConfirm.value = true;
}

/**
 * 确认删除成员
 * 从组成员数据中删除选中的成员，打印详细日志，清空选中状态并退出管理模式
 */
const confirmDeleteMembers = () => {
    if (pendingDeleteMembers.value.length === 0) return;
    
    console.log('批量删除成员:')
    console.log('  组ID:', selectedGroup.value?.id)
    console.log('  组名称:', selectedGroup.value?.name)
    console.log('  删除的用户ID列表:', pendingDeleteMembers.value)
    
    // 从group_member中删除选中的成员
    pendingDeleteMembers.value.forEach(userId => {
        const index = group_member.value.findIndex(member => 
            member.user_id === userId && member.group_id === selectedGroup.value.id
        )
        if (index !== -1) {
            const deletedMember = group_member.value[index]
            group_member.value.splice(index, 1)
            console.log('  删除成员详情:')
            console.log('    用户ID:', deletedMember.user_id)
            console.log('    权限:', deletedMember.user_power)
            console.log('    完整对象:', deletedMember)
        }
    })
    
    // 清空选中并退出管理模式
    selectedMemberIds.value = []
    pendingDeleteMembers.value = []
    isManageMode.value = false
    showDeleteMembersConfirm.value = false;
}

/**
 * 取消删除成员
 * 隐藏删除成员确认弹窗，清空待删除成员列表
 */
const cancelDeleteMembers = () => {
    showDeleteMembersConfirm.value = false;
    pendingDeleteMembers.value = [];
}

/**
 * 格式化时间戳为可读字符串
 * 将Unix时间戳转换为本地日期时间字符串
 * @param {number} timestamp - Unix时间戳（秒）
 * @returns {string} 格式化的日期时间字符串
 */
const formatTime = (timestamp) => {
    // 简单格式化时间戳
    const date = new Date(timestamp * 1000)
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString()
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

.group-container {
    padding: 20px;
    max-width: 1700px;
    margin: 0 auto;
    cursor: default;
    user-select: none;
    outline: none;
}

.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
    user-select: none;
    outline: none; 
    transition: 0.5s;
}

.header h1 {
    font-size: 35px;
    color: black;
    margin: 0;
    cursor: default;
    user-select: none;
    outline: none;
}

.add-btn {
    background-color: var(--primary-blue_2);
    color: white;
    border: none;
    padding: 10px 20px;
    border-radius: 6px;
    font-size: 16px;
    cursor: pointer;
    transition: background-color 0.3s;
}

.add-btn:hover {
    background-color: var(--primary-blue_1);
}

.add-form {
    background-color: var(--primary-grey_7);
    border: 1px solid var(--primary-grey_5);
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 24px;
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    user-select: none;
    outline: none; 
    transition: 0.5s;
}

.form-input {
    flex: 1;
    min-width: 200px;
    padding: 10px 14px;
    border: 1px solid var(--primary-grey_4);
    border-radius: 6px;
    font-size: 15px;
    transition: border-color 0.3s;
}

.form-input:focus {
    outline: none;
    border-color: var(--primary-blue_2);
}

.submit-btn, .cancel-btn {
    padding: 10px 20px;
    border-radius: 6px;
    font-size: 15px;
    cursor: pointer;
    border: none;
    transition: background-color 0.3s;
}

.submit-btn {
    background-color: var(--primary-blue_2);
    color: white;
}

.submit-btn:hover {
    background-color: var(--primary-blue_1);
}

.cancel-btn {
    background-color: var(--primary-grey_5);
    color: var(--primary-grey_1);
}

.cancel-btn:hover {
    background-color: var(--primary-grey_4);
}

.group-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 20px;
    cursor: default;
    user-select: none;
    outline: none;
}

.group-card {
    background-color: white;
    border-radius: 10px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    transition: transform 0.3s, box-shadow 0.3s;
    overflow: hidden;
    border: 1px solid var(--primary-grey_6);
    user-select: none;
    outline: none; 
    transition: 0.2s;
    cursor: pointer;
}

.group-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
}

.card-content {
    padding: 20px;
    cursor: default;
    user-select: none;
    outline: none;
}

.group-name {
    font-size: 20px;
    color: var(--primary-blue_1);
    margin-top: 0;
    margin-bottom: 10px;
    cursor: default;
    user-select: none;
    outline: none;
}

.group-description {
    font-size: 15px;
    color: var(--primary-grey_1);
    line-height: 1.5;
    margin-bottom: 16px;
    cursor: default;
    user-select: none;
    outline: none;
}

.card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 16px;
    border-top: 1px solid var(--primary-grey_6);
    cursor: default;
    user-select: none;
    outline: none;
}

.group-id {
    font-size: 14px;
    color: var(--primary-grey_3);
    cursor: default;
    user-select: none;
    outline: none;
}

.delete-btn {
    background-color: rgb(248, 115, 115);
    color: white;
    border: none;
    padding: 6px 12px;
    border-radius: 4px;
    font-size: 14px;
    cursor: pointer;
    transition: background-color 0.3s;
}

.delete-btn:hover {
    background-color: rgb(253, 41, 41);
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
    cursor: default;
    user-select: none;
    outline: none;
}

.modal-content {
    background-color: white;
    border-radius: 12px;
    width: 90%;
    max-width: 800px;
    max-height: 80vh;
    display: flex;
    flex-direction: column;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    cursor: default;
    user-select: none;
    outline: none;
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 24px;
    border-bottom: 1px solid var(--primary-grey_5);
    cursor: default;
    user-select: none;
    outline: none;
}

.modal-header h2 {
    margin: 0;
    font-size: 22px;
    color: var(--primary-blue_1);
    cursor: default;
    user-select: none;
    outline: none;
}

.close-btn {
    background: none;
    border: none;
    font-size: 28px;
    cursor: pointer;
    color: var(--primary-grey_2);
    line-height: 1;
    padding: 0;
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 4px;
}

.close-btn:hover {
    background-color: var(--primary-grey_6);
    color: var(--primary-grey_1);
}

.modal-actions {
    padding: 16px 24px;
    display: flex;
    gap: 12px;
    border-bottom: 1px solid var(--primary-grey_6);
    flex-wrap: wrap;
    cursor: default;
    user-select: none;
    outline: none;
}

.manage-btn, .delete-selected-btn, .add-member-btn {
    padding: 8px 16px;
    border-radius: 6px;
    font-size: 14px;
    cursor: pointer;
    border: none;
    transition: background-color 0.3s;
}

.manage-btn {
    background-color: var(--primary-blue_2);
    color: white;
}

.manage-btn:hover {
    background-color: var(--primary-blue_1);
}

.delete-selected-btn {
    background-color: rgb(248, 115, 115);
    color: white;
}

.delete-selected-btn:hover:not(:disabled) {
    background-color: rgb(253, 41, 41);
}

.delete-selected-btn:disabled {
    background-color: var(--primary-grey_4);
    cursor: not-allowed;
}

.add-member-btn {
    background-color: var(--primary-blue_2);
    color: white;
}

.add-member-btn:hover{
    background-color: var(--primary-blue_1);
}

.members-list {
    padding: 20px 24px;
    overflow-y: auto;
    flex-grow: 1;
    cursor: default;
    user-select: none;
    outline: none;
}

.member-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 16px;
    border-bottom: 1px solid var(--primary-grey_6);
    transition: background-color 0.2s;
    cursor: default;
    user-select: none;
    outline: none;
}

.member-item:hover {
    background-color: var(--primary-grey_7);
}

.member-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
    cursor: default;
    user-select: none;
    outline: none;
}

.member-id, .member-power, .member-joined {
    font-size: 14px;
    color: var(--primary-grey_1);
    cursor: default;
    user-select: none;
    outline: none;
}

.member-id {
    font-weight: bold;
    color: var(--primary-blue_1);
    cursor: default;
    user-select: none;
    outline: none;
}

.member-actions input[type="checkbox"] {
    width: 18px;
    height: 18px;
    cursor: pointer;
}

.empty-members {
    text-align: center;
    padding: 40px 20px;
    color: var(--primary-grey_3);
    font-style: italic;
    cursor: default;
    user-select: none;
    outline: none;
}
</style>
