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
            <input v-model="newGroup.slug" placeholder="组标签" class="form-input">
            <input v-model="newGroup.description" placeholder="组描述" class="form-input">
            <button class="submit-btn" @click="addGroup">添加</button>
            <button class="cancel-btn" @click="showAddForm = false">取消</button>
        </div>

        <!-- 组卡片网格 -->
        <div class="group-grid">
            <div v-for="item in group[page]" :key="item.id" class="group-card" @click="openMemberModal(item)">
                <div class="card-content">
                    <h3 class="group-name">{{ item.name }}</h3>
                    <p class="group-description">{{ item.description }}</p>
                    <div class="card-footer">
                        <span class="group-id">ID: {{ item.id }}</span>
                        <button class="delete-btn" @click.stop="deleteGroup(item.id)">删除</button>
                        <button class="group-op-btn" @click.stop="openGroupOpModal(item)">组操作</button>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <div class="next-page-box" v-if="!isLoading">
        <div class="to-next">
            <img class="logo" src="/src/assets/image/logo/last_page.svg" @click="to_last"></img>
            <p>第 {{ page }} 页</p>
            <img class="logo" src="/src/assets/image/logo/next_page.svg" @click="to_next"></img>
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
                <!-- 添加成员按钮 -->
                <button class="add-member-btn" @click="openAddMemberSelector">
                    添加成员
                </button>
            </div>

            <!-- 默认组成员选择界面 -->
            <div class="default-member-selector" v-if="showSelectDefaultMembers">
                <div class="selector-header">
                    <div class="selector-title">
                        <h3>选择要添加的成员 (默认组)</h3>
                        <div class="select-all-control">
                            <input type="checkbox" :checked="isCurrentPageAllSelected" @change="toggleSelectAllOnCurrentPage" id="select-all-checkbox">
                            <label for="select-all-checkbox">全选当前页</label>
                        </div>
                    </div>
                    <button class="confirm-select-btn" @click="confirmAddSelectedMembers" :disabled="selectedDefaultMemberIds.length === 0">
                        确认添加 ({{ selectedDefaultMemberIds.length }})
                    </button>
                </div>
                
                <!-- 默认组成员列表 -->
                <div class="default-members-list">
                    <div v-for="member in defaultGroupMembers" :key="member.user_id" class="default-member-item">
                        <div class="default-member-info">
                            <span class="default-member-username">{{ member.username }}</span>
                            <span v-if="isMemberInCurrentGroup(member.user_id)" class="already-in-group-tag">(已在组中)</span>
                        </div>
                        <div class="default-member-action">
                            <input type="checkbox" 
                                   :checked="isMemberInCurrentGroup(member.user_id) || selectedDefaultMemberIds.includes(member.user_id)" 
                                   :disabled="isMemberInCurrentGroup(member.user_id)"
                                   @change="toggleDefaultMemberSelection(member.user_id)">
                        </div>
                    </div>
                    <div v-if="defaultGroupMembers.length === 0" class="empty-default-members">
                        默认组暂无成员
                    </div>
                </div>
                
                <!-- 默认组成员分页控件 -->
                <div class="default-member-pagination" v-if="defaultGroupTotal > defaultGroupLimit">
                    <div class="to-next">
                        <img class="logo" src="/src/assets/image/logo/last_page.svg" @click="to_last_default_member"></img>
                        <p>第 {{ defaultGroupPage }} 页</p>
                        <img class="logo" src="/src/assets/image/logo/next_page.svg" @click="to_next_default_member"></img>
                    </div>
                </div>
            </div>

            <!-- 添加成员表单 -->
            <div class="add-member-form" v-if="showAddMemberForm">
                <div class="form-row">
                    <input v-model="newMemberInput" placeholder="输入用户ID，用空格或逗号分隔" class="form-input" @keyup.enter="addMembers">
                    <button class="submit-btn" @click="addMembers">添加</button>
                </div>
            </div>
            
            <!-- 成员列表 -->
            <div class="members-list">
                    <div v-for="member in currentGroupMembers" :key="member.id" class="member-item">
                        <div class="member-info">
                            <span class="member-id">用户ID: {{ member.id }}</span>
                            <span class="member-username">用户名: {{ member.username }}</span>
                            <span class="member-power">权限: {{ member.user_power }}</span>
                            <span class="member-joined">加入时间: {{ formatTime(member.joined_at) }}</span>
                        </div>
                        <div class="member-actions" v-if="isManageMode">
                            <input type="checkbox" :checked="selectedMemberIds.includes(member.id)" 
                                   @change="toggleMemberSelection(member.id)">
                        </div>
                    </div>
                    <div v-if="currentGroupMembers.length === 0" class="empty-members">
                        该组暂无成员
                    </div>
                    <!-- 成员分页控件 -->
                    <div class="next-page-box" v-if="selectedGroup && selectedGroup.id !== 265280824434816 && memberTotal > memberLimit">
                        <div class="to-next">
                            <img class="logo" src="/src/assets/image/logo/last_page.svg" @click="to_last_member"></img>
                            <p>第 {{ memberPage }} 页</p>
                            <img class="logo" src="/src/assets/image/logo/next_page.svg" @click="to_next_member"></img>
                        </div>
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

    <!-- 批量组操作模态框 -->
    <div class="modal-overlay" v-if="showGroupOpModal" @click="showGroupOpModal = false">
        <div class="modal-content" @click.stop>
            <div class="modal-header">
                <h2>批量组操作 - {{ selectedGroupForOp ? selectedGroupForOp.name : '' }}</h2>
                <button class="close-btn" @click="showGroupOpModal = false">×</button>
            </div>
            <div class="group-op-body">
                <p class="group-op-info">将对组内所有成员执行以下操作</p>

                <div class="group-op-section">
                    <h3 class="group-op-title">批量加经验</h3>
                    <div class="group-op-row">
                        <input v-model.number="expAmount" type="number" placeholder="输入经验值（可填负数）" class="form-input op-input">
                        <button class="op-btn op-btn-experience" @click="executeGroupOp('add_experience')" :disabled="isOpLoading || !expAmount">确定添加</button>
                    </div>
                </div>

                <div class="group-op-section">
                    <h3 class="group-op-title">批量上标签</h3>
                    <div class="group-op-row">
                        <select v-model="selectedTagId" class="form-input op-input">
                            <option value="0" disabled>请选择标签</option>
                            <option v-for="tag in tagList" :key="tag.id" :value="tag.id">{{ tag.tag_name }}</option>
                        </select>
                        <button class="op-btn op-btn-tag" @click="executeGroupOp('add_tag')" :disabled="isOpLoading || !selectedTagId">确定添加</button>
                    </div>
                </div>

                <!-- 移除标签 -->
                <div class="group-op-section">
                    <h3 class="group-op-title">批量移除标签</h3>
                    <div class="group-op-row">
                        <select v-model="removeTagId" class="form-input op-input">
                            <option value="0" disabled>请选择标签</option>
                            <option v-for="tag in tagList" :key="tag.id" :value="tag.id">{{ tag.tag_name }}</option>
                        </select>
                        <button class="op-btn op-btn-remove-tag" @click="executeGroupOp('remove_tag')" :disabled="isOpLoading || !removeTagId">确定移除</button>
                    </div>
                </div>

                <div class="group-op-section">
                    <h3 class="group-op-title">批量发通知</h3>
                    <div class="group-op-row">
                        <input v-model="notificationContent" type="text" placeholder="输入通知内容" class="form-input op-input">
                        <button class="op-btn op-btn-notification" @click="executeGroupOp('send_notification')" :disabled="isOpLoading || !notificationContent.trim()">确定发送</button>
                    </div>
                </div>
            </div>
        </div>
    </div>

</template>

<script setup>
import { onMounted, ref, computed, nextTick } from 'vue';
import CheckModal from '@/components/check.vue';
import api from '@/utils/api';
import { useUser } from '@/stores/useUserStore';
// 加载状态
const isLoading = ref(true)
const isShow = ref(true)
// 添加组表单显示状态
const showAddForm = ref(false)
// 新组表单数据
const newGroup = ref({
    name: '',
    slug:'',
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
const page=ref(1)
const group=ref({})
const User = useUser()
const test_limit=9

// 添加成员相关状态
const showAddMemberForm = ref(false) // 是否显示添加成员表单
const newMemberInput = ref('') // 新成员输入框内容

// 默认组成员选择相关状态
const showSelectDefaultMembers = ref(false) // 是否显示默认组成员选择界面
const defaultGroupMembers = ref([]) // 默认组成员列表
const defaultGroupPage = ref(1) // 默认组成员分页页码
const defaultGroupLimit = ref(10) // 每页显示数量
const defaultGroupTotal = ref(0) // 默认组成员总数
const selectedDefaultMemberIds = ref([]) // 在默认组成员中选择的成员ID列表
onMounted(async() => {
  // 设置定时器：3秒后隐藏（销毁）加载组件
  const timer = setTimeout(() => {
    isLoading.value = false; // 置为false，组件会被销毁
    clearTimeout(timer); // 清除定时器（避免内存泄漏）
  }, 500); // 这里的3000是毫秒，可根据需求调整（比如2000=2秒）
  const group_info = await api.get("/group/group_list",
    {
        skip:(page.value-1)*test_limit,
        limit:test_limit
    }
  )
  group.value[page.value]=group_info
});

// 组数据列表（模拟数据）
// const group = ref([
//     {"id":265280824443648,"owner_id":265280824434816,"name":"default","slug":"default","description":"所有新用户自动加入的默认","created_at":1768833026},
//     {"id":265280824451840,"owner_id":265280824434816,"name":"ban","slug":"ban","description":"封禁用户的组","created_at":1768833026},
//     {"id":265280824460032,"owner_id":265280824434816,"name":"admin","slug":"admin","description":"系统管理员专用群组","created_at":1768833026},
//     {"id":265281516471040,"owner_id":265281516441728,"name":"friend","slug":"265281516441728_friend","description":"好友，1768833195","created_at":1768833195},
//     {"id":265281516471041,"owner_id":265281516441729,"name":"family","slug":"family_group","description":"家庭成员群组","created_at":1768833200},
//     {"id":265281516471042,"owner_id":265281516441730,"name":"work","slug":"work_team","description":"工作团队协作群","created_at":1768833205},
//     {"id":265281516471043,"owner_id":265281516441731,"name":"project-alpha","slug":"project_alpha","description":"Alpha项目开发组","created_at":1768833210},
//     {"id":265281516471044,"owner_id":265281516441732,"name":"gaming","slug":"gaming_club","description":"游戏玩家俱乐部","created_at":1768833215},
//     {"id":265281516471045,"owner_id":265281516441733,"name":"study","slug":"study_group","description":"学习讨论小组","created_at":1768833220},
//     {"id":265281516471046,"owner_id":265281516441734,"name":"travel","slug":"travel_buddies","description":"旅行伙伴群组","created_at":1768833225}
// ])

    // 组成员关系数据（支持多个组的分页数据）
const group_member = ref({}) // 结构：{ [groupId]: { members: [], total: 0, page: 1, limit: 10 } }

// 弹窗分页相关状态
const memberPage = ref(1)
const memberLimit = ref(10)
const memberTotal = ref(0)

/**
 * 计算当前选中组的成员列表
 * @returns {Array} 当前组的成员数组
 */
const currentGroupMembers = computed(() => {
    if (!selectedGroup.value) return []
    const groupId = selectedGroup.value.id
    if (!group_member.value[groupId]) return []
    
    // 特殊处理组ID为265280824434816的情况（所有用户的组）
    if (groupId === 265280824434816) {
        // 确保有模拟数据
        if (!group_member.value[groupId].members || group_member.value[groupId].members.length === 0) {
            // 添加一些模拟成员数据，格式与API返回一致
            group_member.value[groupId].members = [
                {"id": 265280824434816, "username": "system", "user_power": 10, "joined_at": 1768833026},
                {"id": 265281516441728, "username": "user1", "user_power": 5, "joined_at": 1768833195},
                {"id": 265281516441729, "username": "user2", "user_power": 3, "joined_at": 1768833200}
            ]
        }
        return group_member.value[groupId].members.slice(0, 3) // 只显示前三个
    }
    
    return group_member.value[groupId].members || []
})

/**
 * 添加新组
 * 验证输入，生成新组ID和slug，将新组添加到列表
 */
const  addGroup = async() => {
    if (!newGroup.value.name.trim()) {
        alert('组名称不能为空')
        return
    }
    
    // 检查组描述长度是否大于5个字
    if (!newGroup.value.description || newGroup.value.description.trim().length <= 5) {
        alert('组描述需要大于5个字')
        return
    }
    
    //alert(User.id)
    const group_info = await api.post('/group/create',
        {
        name: newGroup.value.name,
        slug: newGroup.value.slug,
        description: newGroup.value.description,
        owner_id: User.id
        }
    )
    console.log(group_info)
    const groupToAdd = {
        id: group_info.group_id,
        owner_id: User.id, // 默认所有者ID
        name: newGroup.value.name,
        slug: newGroup.value.slug,
        description: newGroup.value.description,
        created_at: Math.floor(Date.now() / 1000)
    }

    group.value[page.value].push(groupToAdd)
    console.log('添加组:')
    console.log('  组ID:', groupToAdd.id)
    console.log('  组名称:', groupToAdd.name)
    console.log('  完整对象:', groupToAdd)
    newGroup.value.name = ''
    newGroup.value.description = ''
    newGroup.value.slug = ''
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
    const groupToDelete = group.value[page.value].find(item => item.id === id);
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
    const index = group.value[page.value].findIndex(item => item.id === id)
        api.delete(`/group/delete?group_id=${id}`)
    if (index !== -1) {
        const deletedGroup = group.value[page.value][index]
        group.value[page.value].splice(index, 1)
        console.log('删除组:')
        console.log('  组ID:', deletedGroup.id)
        console.log('  组名称:', deletedGroup.name)
        console.log('  完整对象:', deletedGroup)
    }
    re_divide_group();
    showDeleteGroupConfirm.value = false;
    pendingDeleteGroupId.value = null;
}
function re_divide_group(){
    // 1. 把所有帖子合并成一个数组
  const allPosts = Object.values(group.value).flat();
  // 2. 清空原字典
  group.value = {};
  // 3. 重新分页（每页10条）
  allPosts.forEach((post, index) => {
    const newPage = Math.floor(index / 9) + 1;
    if (!group.value[newPage]) {
      group.value[newPage] = [];
    }
    group.value[newPage].push(post);
  });
}
/**
 * 打开成员管理模态框
 * 设置选中的组，显示模态框，重置管理模式和选中状态，并加载成员数据
 * @param {Object} group - 要查看成员的组对象
 */
const openMemberModal = async (group) => {
    selectedGroup.value = group
    showMemberModal.value = true
    isManageMode.value = false // 重置管理模式
    selectedMemberIds.value = [] // 清空选中
    memberPage.value = 1 // 重置页码
    
    // 加载该组的成员数据（第一页）
    await loadGroupMembers()
}

/**
 * 加载当前选中组的成员数据
 */
const loadGroupMembers = async () => {
    if (!selectedGroup.value) return
    
    const groupId = selectedGroup.value.id
    
    // 特殊处理组ID为278236405748480的情况，调用API获取前三个成员
    if (groupId === 278236405748480) {
        try {
            const response = await api.get("/group/user_list", {
                group_id: groupId,
                skip: 0,
                limit: 3
            })
            
            // API直接返回成员数组，如果没有数据返回[]
            const members = Array.isArray(response) ? response : []
            
            // 更新group_member数据结构 - 使用新对象确保响应式更新
            const newGroupMemberData = {
                members: members,
                total: members.length,
                page: 1,
                limit: 3
            }
            
            // 确保响应式更新
            group_member.value = {
                ...group_member.value,
                [groupId]: newGroupMemberData
            }
            
            memberTotal.value = members.length
        } catch (error) {
            console.error("加载特殊组成员失败:", error)
            // 确保响应式更新
            group_member.value = {
                ...group_member.value,
                [groupId]: {
                    members: [],
                    total: 0,
                    page: 1,
                    limit: 3
                }
            }
            memberTotal.value = 0
        }
        return
    }
    
    // 特殊处理组ID为265280824434816的情况（所有用户的组），只显示三个，不调用API
    if (groupId === 265280824434816) {
        // 这里可以模拟数据或从其他地方获取，暂时留空
        return
    }
    
    try {
        console.log(`正在加载组 ${groupId} 的成员，页码: ${memberPage.value}, 每页: ${memberLimit.value}`)
        const response = await api.get("/group/user_list", {
            group_id: groupId,
            skip: (memberPage.value - 1) * memberLimit.value,
            limit: memberLimit.value
        })
        
        console.log(`API返回的响应:`, response)
        
        // API直接返回成员数组，如果没有数据返回[]
        const members = Array.isArray(response) ? response : []
        
        console.log(`解析后的成员数组，长度: ${members.length}`, members)
        
        // 更新group_member数据结构 - 使用新对象确保响应式更新
        const newGroupMemberData = {
            members: members,
            total: members.length,
            page: memberPage.value,
            limit: memberLimit.value
        }
        
        // 确保响应式更新
        group_member.value = {
            ...group_member.value,
            [groupId]: newGroupMemberData
        }
        
        console.log(`更新后的group_member[${groupId}]:`, group_member.value[groupId])
        
        // 如果返回的成员数量等于limit，可能还有更多数据，否则就是最后一页
        // 注意：这里假设如果返回数量等于limit，则总数可能更多，但无法准确知道总数
        // 为了简化，暂时使用一个较大的估计值，或者不显示总页数
        memberTotal.value = members.length === memberLimit.value ? 
            (memberPage.value * memberLimit.value + 1) : // 估计值，表示可能还有更多
            (memberPage.value - 1) * memberLimit.value + members.length
        
        console.log(`设置memberTotal为: ${memberTotal.value}`)
        
    } catch (error) {
        console.error("加载组成员失败:", error)
        // 初始化空数据 - 使用响应式更新
        group_member.value = {
            ...group_member.value,
            [groupId]: {
                members: [],
                total: 0,
                page: memberPage.value,
                limit: memberLimit.value
            }
        }
        memberTotal.value = 0
        console.log(`加载失败，初始化空数据`)
    }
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
    
    // 检查是否为特殊组278236405748480，该组的成员不能删除
    if (selectedGroup.value && selectedGroup.value.id === 278236405748480) {
        alert('特殊组的成员不能删除')
        return
    }
    
    // 设置待删除成员并显示确认弹窗
    pendingDeleteMembers.value = selectedMemberIds.value;
    showDeleteMembersConfirm.value = true;
}

/**
 * 确认删除成员
 * 调用API删除选中的成员，然后刷新成员列表
 */
const confirmDeleteMembers = async () => {
    if (pendingDeleteMembers.value.length === 0) return;
    
    const groupId = selectedGroup.value?.id
    if (!groupId) return
    
    try {
        // 调用API删除成员
        await api.delete("/group/leave", {
            user_ids: pendingDeleteMembers.value,
            group_id: groupId
        })
        
        console.log('批量删除成员成功:')
        console.log('  组ID:', groupId)
        console.log('  组名称:', selectedGroup.value?.name)
        console.log('  删除的用户ID列表:', pendingDeleteMembers.value)
        
        // 刷新成员列表
        await loadGroupMembers()
        
    } catch (error) {
        console.error("删除成员失败:", error)
        alert("删除成员失败，请重试")
    }
    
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

/**
 * 成员分页 - 下一页
 */
async function to_next_member() {
    const groupId = selectedGroup.value?.id
    if (!groupId) return
    
    // 检查是否还有更多页
    const totalPages = Math.ceil(memberTotal.value / memberLimit.value)
    if (memberPage.value >= totalPages) return
    
    memberPage.value += 1
    await loadGroupMembers()
}

/**
 * 成员分页 - 上一页
 */
async function to_last_member() {
    if (memberPage.value <= 1) return
    memberPage.value -= 1
    await loadGroupMembers()
}

async function to_next(){
    //alert(group.value[page.value])
    if(group.value[page.value+1]){
        page.value+=1;
    }else{
        const group_info = await api.get("/group/group_list",
            {
                skip:(page.value)*test_limit,
                limit:test_limit
            }
        )
        if(group_info.length==0){
            return;
        }else{
            //console.log(group_info.length)
            group.value[page.value+1]=group_info
            page.value+=1
        }
    }
}

function to_last(){
    if(page.value>=2){
        page.value-=1
    }
}

/**
 * 打开添加成员选择器
 * 显示默认组成员选择界面，并加载默认组成员数据
 */
const openAddMemberSelector = async () => {
    // 切换显示状态
    showAddMemberForm.value = false
    showSelectDefaultMembers.value = !showSelectDefaultMembers.value
    
    if (showSelectDefaultMembers.value) {
        // 重置选择状态
        selectedDefaultMemberIds.value = []
        defaultGroupPage.value = 1
        // 加载默认组成员
        await loadDefaultGroupMembers()
    }
}

/**
 * 加载默认组成员数据
 */
const loadDefaultGroupMembers = async () => {
    try {
        console.log(`正在加载默认组成员，页码: ${defaultGroupPage.value}, 每页: ${defaultGroupLimit.value}`)
        const response = await api.get("/user/user_list", {
            skip: (defaultGroupPage.value - 1) * defaultGroupLimit.value,
            limit: defaultGroupLimit.value
        })
        
        console.log(`默认组成员API响应:`, response)
        
        // 根据API响应结构解析数据
        // 从日志看，API返回格式为：{ users: [...] }，经过api.js拦截器处理后直接返回data字段
        // 所以response应该是 { users: [...] } 结构
        const users = response?.users || []
        
        console.log(`解析后的默认组成员，数量: ${users.length}`, users)
        
        // 使用slice()确保新数组，触发响应式更新
        defaultGroupMembers.value = users.slice()
        
        // 假设返回数量等于limit时可能还有更多数据
        defaultGroupTotal.value = users.length === defaultGroupLimit.value ? 
            (defaultGroupPage.value * defaultGroupLimit.value + 1) : 
            (defaultGroupPage.value - 1) * defaultGroupLimit.value + users.length
        
        console.log(`设置默认组成员总数: ${defaultGroupTotal.value}`)
        console.log(`defaultGroupMembers更新后长度:`, defaultGroupMembers.value.length)
        
    } catch (error) {
        console.error("加载用户列表失败:", error)
        defaultGroupMembers.value = []
        defaultGroupTotal.value = 0
    }
}

/**
 * 检查用户是否已经在当前组中
 * @param {number} userId - 用户ID
 * @returns {boolean} 是否已在当前组中
 */
const isMemberInCurrentGroup = (userId) => {
    if (!selectedGroup.value) return false
    
    // 特殊处理默认组（ID 278236405748480）：所有用户默认都在该组中
    if (selectedGroup.value.id === 278236405748480) {
        console.log(`用户 ${userId} 在默认组中，返回 true`)
        return true
    }
    
    if (!currentGroupMembers.value || currentGroupMembers.value.length === 0) return false
    const isInGroup = currentGroupMembers.value.some(member => member.id === userId)
    console.log(`检查用户 ${userId} 是否在组 ${selectedGroup.value.id} 中: ${isInGroup}`)
    return isInGroup
}

/**
 * 切换默认组成员选择状态
 * @param {number} userId - 要切换选择的用户ID
 */
const toggleDefaultMemberSelection = (userId) => {
    // 如果用户已经在当前组中，则不允许选择
    if (isMemberInCurrentGroup(userId)) {
        return
    }
    const index = selectedDefaultMemberIds.value.indexOf(userId)
    if (index === -1) {
        selectedDefaultMemberIds.value.push(userId)
    } else {
        selectedDefaultMemberIds.value.splice(index, 1)
    }
}

/**
 * 确认添加选中的默认组成员到当前组
 */
const confirmAddSelectedMembers = async () => {
    if (selectedDefaultMemberIds.value.length === 0) {
        alert('请选择要添加的成员')
        return
    }
    
    const groupId = selectedGroup.value?.id
    if (!groupId) return
    
    try {
        // 调用API添加成员
        const response = await api.post("/group/join", {
            user_ids: selectedDefaultMemberIds.value,
            group_id: groupId,
            user_power: 0  // 默认权限为0
        })
        
        console.log('添加选中的默认组成员成功:')
        console.log('  组ID:', groupId)
        console.log('  组名称:', selectedGroup.value?.name)
        console.log('  添加的用户ID列表:', selectedDefaultMemberIds.value)
        console.log('  失败列表:', response.fail_list)
        
        // 重置页码到第一页，确保新添加的成员能显示
        memberPage.value = 1
        
        // 刷新当前组的成员列表
        await loadGroupMembers()
        
        // 调试：检查更新后的成员数据
        console.log('更新后的group_member数据:', group_member.value[groupId])
        console.log('当前组的成员计算属性:', currentGroupMembers.value)
        
        // 使用nextTick确保DOM更新
        await nextTick()
        console.log('DOM已更新')
        
        // 计算成功数量（在清空之前）
        const successCount = selectedDefaultMemberIds.value.length - (response.fail_list?.length || 0)
        
        // 关闭选择界面
        showSelectDefaultMembers.value = false
        selectedDefaultMemberIds.value = []
        
        // 显示成功消息
        if (successCount > 0) {
            alert(`成功添加 ${successCount} 个成员到组中`)
        } else {
            alert('添加用户到组失败')
        }
        
    } catch (error) {
        console.error("添加成员失败:", error)
        alert("添加成员失败，请重试")
    }
}

/**
 * 默认组成员分页 - 下一页
 */
async function to_next_default_member() {
    // 检查是否还有更多页
    const totalPages = Math.ceil(defaultGroupTotal.value / defaultGroupLimit.value)
    if (defaultGroupPage.value >= totalPages) return
    
    defaultGroupPage.value += 1
    await loadDefaultGroupMembers()
}

/**
 * 默认组成员分页 - 上一页
 */
async function to_last_default_member() {
    if (defaultGroupPage.value <= 1) return
    defaultGroupPage.value -= 1
    await loadDefaultGroupMembers()
}

/**
 * 计算当前页是否全部选中
 */
const isCurrentPageAllSelected = computed(() => {
    if (defaultGroupMembers.value.length === 0) return false
    return defaultGroupMembers.value.every(member => 
        selectedDefaultMemberIds.value.includes(member.user_id)
    )
})

/**
 * 检查当前页是否有可选用户（即不在当前组中的用户）
 */
const hasSelectableUsersOnCurrentPage = computed(() => {
    if (defaultGroupMembers.value.length === 0) return false
    return defaultGroupMembers.value.some(member => !isMemberInCurrentGroup(member.user_id))
})

/**
 * 切换全选当前页
 */
const toggleSelectAllOnCurrentPage = () => {
    if (isCurrentPageAllSelected.value) {
        // 如果当前页已全选，则取消选中当前页所有成员
        defaultGroupMembers.value.forEach(member => {
            const index = selectedDefaultMemberIds.value.indexOf(member.user_id)
            if (index !== -1) {
                selectedDefaultMemberIds.value.splice(index, 1)
            }
        })
    } else {
        // 如果当前页未全选，则选中当前页所有成员
        defaultGroupMembers.value.forEach(member => {
            if (!selectedDefaultMemberIds.value.includes(member.user_id)) {
                selectedDefaultMemberIds.value.push(member.user_id)
            }
        })
    }
}

/**
 * 添加成员到当前组（旧方法，保留兼容）
 * 解析输入框中的用户ID（支持空格或逗号分隔），调用API添加成员
 */
const addMembers = async () => {
    if (!newMemberInput.value.trim()) {
        alert('请输入要添加的用户ID')
        return
    }
    
    const groupId = selectedGroup.value?.id
    if (!groupId) return
    
    // 解析用户ID：支持空格或逗号分隔，也支持混合
    const input = newMemberInput.value.trim()
    // 使用正则表达式分割：空格或逗号或两者组合
    const userIds = input.split(/[,\s]+/).filter(id => id.trim() !== '')
    
    if (userIds.length === 0) {
        alert('没有找到有效的用户ID')
        return
    }
    
    try {
        // 调用API添加成员
        const responseawait = await api.post("/group/join", {
            user_ids: userIds,
            group_id: groupId,
            user_power: 0  // 默认权限为0
        })
        console.log(responseawait.fail_list)
        console.log('添加成员成功:')
        console.log('  组ID:', groupId)
        console.log('  组名称:', selectedGroup.value?.name)
        console.log('  添加的用户ID列表:', userIds)
        
        // 清空输入框
        newMemberInput.value = ''
        
        // 刷新成员列表
        await loadGroupMembers()
        
        // 隐藏添加表单
        showAddMemberForm.value = false
        if(userIds.length-responseawait.fail_list.length>0){
            alert(`本次添加${userIds.length}个成员，成功添加 ${userIds.length-responseawait.fail_list.length} 个成员到组中`)
        }else{
            alert('添加用户到组失败')
        }
    } catch (error) {
        console.error("添加成员失败:", error)
        alert("添加成员失败，请重试")
    }
}
// ====== 批量组操作
const showGroupOpModal = ref(false)
const selectedGroupForOp = ref(null)
const expAmount = ref(0)
const selectedTagId = ref(0)
const removeTagId = ref(0)
const notificationContent = ref('')
const tagList = ref([])
const isOpLoading = ref(false)

const openGroupOpModal = (group) => {
    selectedGroupForOp.value = group
    expAmount.value = 0
    selectedTagId.value = 0
    removeTagId.value = 0
    notificationContent.value = ''
    isOpLoading.value = false
    // 加载标签列表
    api.get('/tag/list').then(resp => {
        tagList.value = resp.tags || []
    }).catch(() => {
        tagList.value = []
    })
    showGroupOpModal.value = true
}

const executeGroupOp = async (operation) => {
    isOpLoading.value = true
    let params = {}
    if (operation === 'add_experience') {
        if (expAmount.value === "" || expAmount.value === null || expAmount.value === undefined) {
            alert('请输入有效的经验值')
            isOpLoading.value = false
            return
        }
        params = { amount: expAmount.value }
    } else if (operation === 'add_tag') {
        if (!selectedTagId.value) {
            alert('请选择标签')
            isOpLoading.value = false
            return
        }
        params = { tag_id: selectedTagId.value }
    } else if (operation === 'send_notification') {
        if (!notificationContent.value.trim()) {
            alert('请输入通知内容')
            isOpLoading.value = false
            return
        }
        params = { content: notificationContent.value }
    } else if (operation === 'remove_tag') {
        if (!removeTagId.value) {
            alert('请选择要移除的标签')
            isOpLoading.value = false
            return
        }
        params = { tag_id: removeTagId.value }
    }
    try {
        const resp = await api.post('/group/operation', {
            operation: operation,
            group_id: selectedGroupForOp.value.id,
            user_ids: [],
            params: params
        })
        if (resp && resp.success) {
            alert('操作成功')
        } else {
            alert('操作完成，但部分可能失败')
        }
    } catch (error) {
        console.error('组操作失败:', error)
        alert('操作失败: ' + (error.response?.data?.detail || error.message))
    } finally {
        isOpLoading.value = false
    }
}
</script>

<style scoped>
/* 定义组件内使用的CSS变量 */
.group-container {
    padding: 12px 24px;
    --primary-green: #28a745;
    --primary-orange: #fd7e14;
    --primary-purple: #6f42c1;
    --primary-blue_1: #0056b3;
    --primary-blue_2: #007bff;
    --primary-grey_1: #212529;
    --primary-grey_2: #495057;
    --primary-grey_3: #868e96;
    --primary-grey_4: #ced4da;
    --primary-grey_5: #e9ecef;
    --primary-grey_6: #f1f3f5;
    --primary-grey_7: #f8f9fa;
}

/* 添加成员表单样式 */
.add-member-form {
    background-color: var(--primary-grey_7);
    border: 1px solid var(--primary-grey_5);
    border-radius: 10px;
    padding: 20px;
    margin: 0 24px 20px 24px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.add-member-form .form-row {
    display: flex;
    gap: 12px;
    margin-bottom: 12px;
}

.add-member-form .form-input {
    flex: 1;
    padding: 12px 16px;
    border: 2px solid var(--primary-grey_4);
    border-radius: 8px;
    font-size: 15px;
    transition: all 0.3s ease;
    background-color: white;
}

.add-member-form .form-input:focus {
    outline: none;
    border-color: var(--primary-blue_2);
    box-shadow: 0 0 0 3px rgba(0, 123, 255, 0.15);
}

.add-member-form .form-input::placeholder {
    color: var(--primary-grey_3);
}

.add-member-form .submit-btn {
    background-color: var(--primary-blue_2);
    color: white;
    border: none;
    padding: 12px 24px;
    border-radius: 8px;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
    white-space: nowrap;
}

.add-member-form .submit-btn:hover {
    background-color: var(--primary-blue_1);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 123, 255, 0.2);
}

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

.content{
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
    overflow: hidden;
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
    min-height: 0;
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
    align-items: center;
    gap: 20px;
    cursor: default;
    user-select: none;
    outline: none;
    flex-wrap: wrap;
}

.member-id, .member-username, .member-power, .member-joined {
    font-size: 14px;
    color: var(--primary-grey_2);
    cursor: default;
    user-select: none;
    outline: none;
}

.member-id {
    font-weight: bold;
    color: var(--primary-blue_1);
}

.member-username {
    color: var(--primary-green);
}

.member-power {
    color: var(--primary-orange);
}

.member-joined {
    color: var(--primary-purple);
}

.member-actions input[type="checkbox"] {
    width: 20px;
    height: 20px;
    cursor: pointer;
    accent-color: var(--primary-blue_2);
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

/* 默认组成员选择器样式 */
.default-member-selector {
    background-color: var(--primary-grey_7);
    border: 1px solid var(--primary-grey_5);
    border-radius: 10px;
    padding: 20px;
    margin: 0 24px 20px 24px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
    min-height: 0;
    overflow-y: auto;
}

.selector-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}

.selector-title {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.selector-title h3 {
    margin: 0;
    font-size: 18px;
    color: var(--primary-blue_1);
}

.select-all-control {
    display: flex;
    align-items: center;
    gap: 8px;
}

.select-all-control input[type="checkbox"] {
    width: 16px;
    height: 16px;
    cursor: pointer;
    accent-color: var(--primary-blue_2);
}

.select-all-control label {
    font-size: 14px;
    color: var(--primary-grey_2);
    cursor: pointer;
    user-select: none;
}

.confirm-select-btn {
    background-color: var(--primary-blue_2);
    color: white;
    border: none;
    padding: 10px 20px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
}

.confirm-select-btn:hover:not(:disabled) {
    background-color: var(--primary-blue_1);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 123, 255, 0.2);
}

.confirm-select-btn:disabled {
    background-color: var(--primary-grey_4);
    cursor: not-allowed;
    transform: none;
}

.default-members-list {
    max-height: 300px;
    overflow-y: auto;
    margin-bottom: 20px;
}

.default-member-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 12px;
    margin-bottom: 8px;
    border: 1px solid var(--primary-grey_5);
    border-radius: 6px;
    background-color: white;
    transition: all 0.2s ease;
}

.default-member-item:hover {
    background-color: var(--primary-grey_7);
    border-color: var(--primary-blue_2);
    transform: translateY(-1px);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
}

.default-member-info {
    display: flex;
    align-items: center;
}

.default-member-username {
    font-size: 14px;
    font-weight: 500;
    color: var(--primary-blue_1);
}

.default-member-action input[type="checkbox"] {
    width: 18px;
    height: 18px;
    cursor: pointer;
    accent-color: var(--primary-blue_2);
}

.default-member-action input[type="checkbox"]:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    accent-color: var(--primary-grey_4);
}

.empty-default-members {
    text-align: center;
    padding: 40px 20px;
    color: var(--primary-grey_3);
    font-style: italic;
}

.default-member-pagination {
    width: 100%;
    padding: 10px 0;
    box-sizing: border-box;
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

/* 黄色组操作按钮 */
.group-op-btn {
    background-color: #ffc107 !important;
    color: #212529 !important;
    border: none;
    padding: 6px 12px;
    border-radius: 4px;
    font-size: 14px;
    cursor: pointer;
    transition: background-color 0.3s;
    margin-left: 8px;
}
.group-op-btn:hover {
    background-color: #e0a800 !important;
}
.group-op-body { flex: 1; min-height: 0; overflow-y: auto; padding: 20px 24px; }
.group-op-info { font-size: 15px; color: var(--primary-grey_2); margin-bottom: 20px; font-weight: 500; }
.group-op-section { background-color: var(--primary-grey_7); border: 1px solid var(--primary-grey_5); border-radius: 8px; padding: 16px 20px; margin-bottom: 16px; }
.group-op-title { font-size: 16px; color: var(--primary-blue_1); margin: 0 0 12px 0; font-weight: 600; }
.group-op-row { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }
.op-input { flex: 1; padding: 10px 14px; border: 2px solid var(--primary-grey_4); border-radius: 6px; font-size: 14px; transition: border-color 0.3s; background-color: white; }
.op-input:focus { outline: none; border-color: var(--primary-blue_2); box-shadow: 0 0 0 3px rgba(0, 123, 255, 0.15); }
.op-btn { padding: 10px 20px; border-radius: 6px; font-size: 14px; font-weight: 600; cursor: pointer; border: none; white-space: nowrap; transition: all 0.3s ease; color: white; }
.op-btn:hover:not(:disabled) { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15); }
.op-btn:disabled { background-color: var(--primary-grey_4) !important; cursor: not-allowed; }
.op-btn-experience { background-color: #28a745; }
.op-btn-experience:hover:not(:disabled) { background-color: #218838; }
.op-btn-tag { background-color: #6f42c1; }
.op-btn-tag:hover:not(:disabled) { background-color: #5a32a3; }
.op-btn-notification { background-color: #17a2b8; }
.op-btn-notification:hover:not(:disabled) { background-color: #138496; }
.op-btn-remove-tag { background-color: #dc3545; }
.op-btn-remove-tag:hover:not(:disabled) { background-color: #c82333; }
</style>








