<template>
    <div class="loading" v-if="isLoading && isShow">
        <img src="@/assets/loading/loading.svg" class="circle"></img>
    </div>
    <div class="content" v-if="!isLoading">
        <div class="header">
            <h1>标签管理</h1>
            <button class="add-btn" @click="openCreateDialog">添加标签</button>
        </div>
        <div class="tag-list" v-if="label_list.length > 0">
            <div class="tag-item" v-for="item in label_list" :key="item.id" @click="openDialog(item.id)">
                <div class="tag-left">
                    <span class="tag-color" :style="{ backgroundColor: item.tag_color }"></span>
                    <span class="tag-name">{{ item.tag_name }}</span>
                </div>
                <div class="tag-right">
                    <span class="tag-description">{{ item.description }}</span>
                    <button class="delete-tag-btn" @click.stop="deleteTag(item.id)">删除</button>
                </div>
            </div>
        </div>
        <div class="empty-state" v-else>
            暂无标签
        </div>
    </div>

    <!-- 弹窗：显示使用该标签的用户 -->
    <div class="modal-overlay" v-if="showDialog" @click.self="closeDialog">
        <div class="modal-content">
            <div class="modal-header">
                <h2>标签用户管理</h2>
                <span class="close-btn" @click="closeDialog">&times;</span>
            </div>
            <div class="modal-body">
                <div class="tag-info">
                    <span class="tag-color" :style="{ backgroundColor: currentTagColor }"></span>
                    <span class="tag-name">{{ currentTagName }}</span>
                    <span class="tag-desc">{{ currentTagDescription }}</span>
                </div>
                <div class="user-list-header">
                    <h3>使用该标签的用户列表</h3>
                    <div class="user-list-header-buttons">
                        <button class="add-user-btn" @click="showAddUserInput = !showAddUserInput">
                            添加用户
                        </button>
                        <button class="manage-btn" @click="toggleManageMode">
                            {{ manageMode ? '取消管理' : '管理用户' }}
                        </button>
                    </div>
                </div>
                
                <div class="add-user-section" v-if="showAddUserInput">
                    <div class="add-user-input-group">
                        <input type="number" v-model="newUserId" placeholder="输入用户ID" class="user-id-input" min="1">
                        <button class="confirm-add-btn" @click="addUserToTag" :disabled="!newUserId">添加</button>
                        <button class="cancel-add-btn" @click="cancelAddUser">取消</button>
                    </div>
                    <div class="add-user-hint" v-if="newUserId">
                        准备添加用户ID: {{ newUserId }}
                    </div>
                </div>
                
                <div class="user-list">
                    <div class="user-item" v-for="user in currentTagUsers" :key="user.id">
                        <div class="user-info">
                            <span class="user-avatar">
                                <img :src="user.avatar" alt="avatar" v-if="user.avatar" style="width: 24px; height: 24px; border-radius: 50%; margin-right: 8px;">
                            </span>
                            <span class="user-id">用户ID: {{ user.id }}</span>
                            <span class="user-name">用户名: {{ user.username || '未知用户' }}</span>
                            <span class="join-time" v-if="user.created_at">加入时间: {{ formatTime(user.created_at) }}</span>
                        </div>
                        <div class="user-action" v-if="manageMode">
                            <input type="checkbox" :checked="selectedUserIds.includes(user.id)"
                                @change="toggleUserSelection(user.id)">
                            <label>选择</label>
                        </div>
                    </div>
                </div>
                <div class="modal-footer" v-if="manageMode">
                    <button class="delete-btn" @click="deleteSelectedUsers" :disabled="selectedUserIds.length === 0">
                        删除选中用户 ({{ selectedUserIds.length }})
                    </button>
                </div>
            </div>
        </div>
    </div>

    <!-- 弹窗：创建新标签 -->
    <div class="modal-overlay" v-if="showCreateDialog" @click.self="closeCreateDialog">
        <div class="modal-content create-modal">
            <div class="modal-header">
                <h2>创建新标签</h2>
                <span class="close-btn" @click="closeCreateDialog">&times;</span>
            </div>
            <div class="modal-body">
                <form @submit.prevent="addLabel" class="create-form">
                    <div class="form-group">
                        <label for="tag_name">标签名称 *</label>
                        <input type="text" id="tag_name" v-model="newTagForm.tag_name" required 
                               placeholder="请输入标签名称" class="form-input">
                    </div>
                    <div class="form-group">
                        <label for="tag_color">标签颜色</label>
                        <div class="color-picker">
                            <input type="color" id="tag_color" v-model="newTagForm.tag_color" class="color-input">
                            <span class="color-preview" :style="{ backgroundColor: newTagForm.tag_color }"></span>
                            <span class="color-value">{{ newTagForm.tag_color }}</span>
                        </div>
                        <div class="color-options">
                            <div v-for="color in colorOptions" :key="color" 
                                 class="color-option" :style="{ backgroundColor: color }"
                                 @click="newTagForm.tag_color = color"
                                 :class="{ 'selected': newTagForm.tag_color === color }"></div>
                        </div>
                    </div>
                    <div class="form-group">
                        <label for="description">标签描述</label>
                        <textarea id="description" v-model="newTagForm.description" 
                                  placeholder="请输入标签描述（可选）" class="form-textarea" rows="3"></textarea>
                    </div>
                </form>
            </div>
            <div class="modal-footer">
                <button type="button" class="cancel-btn" @click="closeCreateDialog">取消</button>
                <button type="submit" class="submit-btn" @click="addLabel">创建标签</button>
            </div>
        </div>
    </div>
</template>

<script setup>
import { onMounted, ref, computed, reactive } from 'vue';
import api from '@/utils/api'

const isLoading = ref(true)
const isShow = ref(true)

// 获取标签列表
const fetchLabelList = () => {
    console.log('📤 发送获取标签列表请求: /tag/list')
    api.get('/tag/list')
        .then(response => {
            console.log('🔍 获取标签列表响应:', response)
            
            // 根据api.js拦截器的处理，response会是data字段的内容
            // 响应格式: { message: "success", data: { tags: [...] } }
            // 拦截器返回 data 字段，所以 response 是 { tags: [...] }
            
            if (response && response.tags && Array.isArray(response.tags)) {
                label_list.value = response.tags
                console.log('✅ 标签列表获取成功，共', response.tags.length, '个标签')
            } else {
                console.warn('⚠️ 响应格式不符合预期，使用默认数据', response)
                // 如果响应格式不对，可以保持默认数据或显示错误
            }
            
            // 隐藏加载组件
            isLoading.value = false
        })
        .catch(error => {
            console.error('❌ 获取标签列表失败:', error)
            // 显示错误消息，但可以继续使用默认数据
            alert('获取标签列表失败，请检查网络连接')
            // 隐藏加载组件，使用默认数据
            isLoading.value = false
        })
}

// 静默刷新标签列表（不显示加载状态）
const refreshLabelList = () => {
    console.log('🔄 静默刷新标签列表')
    api.get('/tag/list')
        .then(response => {
            if (response && response.tags && Array.isArray(response.tags)) {
                label_list.value = response.tags
                console.log('✅ 标签列表刷新成功，共', response.tags.length, '个标签')
            } else {
                console.warn('⚠️ 刷新标签列表：响应格式不符合预期', response)
            }
        })
        .catch(error => {
            console.error('❌ 刷新标签列表失败:', error)
            // 静默失败，不显示错误提示
        })
}

onMounted(() => {
    // 组件挂载后获取标签列表
    fetchLabelList()
    
    // 设置一个超时，防止请求时间过长
    const fallbackTimer = setTimeout(() => {
        if (isLoading.value) {
            console.warn('⏰ 获取标签列表超时，使用默认数据')
            isLoading.value = false
        }
        clearTimeout(fallbackTimer)
    }, 10000) // 10秒超时
});

// 标签列表数据
const label_list = ref([])

// 标签用户关联数据
const label_user = ref([])

// 弹窗相关状态
const showDialog = ref(false)
const showCreateDialog = ref(false)
const currentTagId = ref(null)
const manageMode = ref(false)
const selectedUserIds = ref([])

// 添加用户相关状态
const showAddUserInput = ref(false)
const newUserId = ref('')

// 新标签表单数据
const newTagForm = reactive({
    tag_name: '',
    tag_color: '#cccccc',
    description: ''
})

// 预定义颜色选项
const colorOptions = [
    '#FF4444', '#FFAA00', '#00AAFF', '#44CC44', '#888888',
    '#FF6666', '#AA88FF', '#FFAA88', '#88CCFF', '#66CCCC',
    '#FF88C0', '#61DAFB', '#00A86B', '#336791', '#4A4A4A',
    '#DC3545', '#FFC107', '#28A745', '#17A2B8', '#6F42C1'
]

// 计算当前标签的信息
const currentTagInfo = computed(() => {
    return label_list.value.find(tag => tag.id === currentTagId.value) || {}
})

const currentTagName = computed(() => currentTagInfo.value.tag_name || '')
const currentTagColor = computed(() => currentTagInfo.value.tag_color || '')
const currentTagDescription = computed(() => currentTagInfo.value.description || '')

// 存储从后端获取的标签用户列表
const fetchedTagUsers = ref([])

// 计算当前标签的用户列表
const currentTagUsers = computed(() => {
    return fetchedTagUsers.value
})

// 获取标签用户列表的函数（可复用）
const fetchTagUsers = (tagId) => {
    console.log('📤 发送获取标签用户请求:', {
        url: '/tag/tag_list',
        method: 'GET',
        params: { tag_id: tagId },
        timestamp: new Date().toISOString()
    })
    
    return api.get('/tag/tag_list', { tag_id: tagId })
        .then(response => {
            console.log('🔍 获取标签用户响应:', response)
            
            // 根据api.js拦截器的处理，response会是data字段的内容
            // 响应格式: { message: "success", data: { users: [...] } }
            // 拦截器返回 data 字段，所以 response 是 { users: [...] }
            
            if (response && response.users && Array.isArray(response.users)) {
                fetchedTagUsers.value = response.users
                console.log('✅ 标签用户列表获取成功，共', response.users.length, '个用户')
                return response.users
            } else {
                console.warn('⚠️ 响应格式不符合预期，使用空用户列表', response)
                fetchedTagUsers.value = []
                return []
            }
        })
        .catch(error => {
            console.error('❌ 获取标签用户失败:', error)
            // 显示错误消息，但可以继续使用空列表
            alert('获取用户列表失败，请检查网络连接')
            fetchedTagUsers.value = []
            throw error
        })
}

// 时间格式化
const formatTime = (timestamp) => {
    const date = new Date(timestamp * 1000)
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString()
}

// 打开标签详情弹窗
const openDialog = (tagId) => {
    currentTagId.value = tagId
    showDialog.value = true
    manageMode.value = false
    selectedUserIds.value = []
    showAddUserInput.value = false
    newUserId.value = ''
    
    // 清空之前的用户数据
    fetchedTagUsers.value = []
    
    // 发送请求获取该标签的用户列表
    fetchTagUsers(tagId)
}

// 关闭标签详情弹窗
const closeDialog = () => {
    showDialog.value = false
    currentTagId.value = null
    manageMode.value = false
    selectedUserIds.value = []
    showAddUserInput.value = false
    newUserId.value = ''
}

// 切换管理模式
const toggleManageMode = () => {
    manageMode.value = !manageMode.value
    if (!manageMode.value) {
        selectedUserIds.value = []
    }
}

// 切换用户选择
const toggleUserSelection = (userId) => {
    const index = selectedUserIds.value.indexOf(userId)
    if (index === -1) {
        selectedUserIds.value.push(userId)
    } else {
        selectedUserIds.value.splice(index, 1)
    }
}

// 添加用户到当前标签
const addUserToTag = () => {
    if (!newUserId.value || !currentTagId.value) {
        console.warn('⚠️ 添加用户：缺少必要参数')
        return
    }
    
    const userId = parseInt(newUserId.value)
    if (isNaN(userId) || userId <= 0) {
        alert('请输入有效的用户ID（正整数）')
        return
    }
    
    // 保存原始值用于显示
    const originalUserId = newUserId.value
    
    const requestData = {
        tag_id: currentTagId.value,
        user_id: userId
    }
    
    console.log('📤 发送添加用户到标签请求:', {
        url: '/tag/join',
        method: 'POST',
        data: requestData,
        timestamp: new Date().toISOString(),
        tag_id: currentTagId.value,
        user_id: userId
    })
    
    // 先清空输入框，防止重复点击
    newUserId.value = ''
    
    api.post('/tag/join', requestData)
        .then(response => {
            console.log('✅ 添加用户到标签响应:', response)
            
            // 添加用户成功后，刷新用户列表
            fetchTagUsers(currentTagId.value)
            
            // 关闭输入框
            showAddUserInput.value = false
            
            // 显示成功消息
            alert(`用户ID ${originalUserId} 添加成功！`)
        })
        .catch(error => {
            console.error('❌ 添加用户到标签失败详情:', {
                error: error,
                response: error.response ? {
                    status: error.response.status,
                    statusText: error.response.statusText,
                    data: error.response.data,
                    headers: error.response.headers
                } : null,
                request: error.request,
                config: error.config,
                timestamp: new Date().toISOString(),
                original_user_id: originalUserId
            })
            
            // 获取HTTP状态码和错误消息
            const status = error.response?.status
            const errorMsg = error.response?.data?.message || error.response?.data?.error || error.message || '未知错误'
            
            // 检查是否是网络错误或500错误
            const isNetworkError = !error.response || 
                                 error.code === 'ERR_NETWORK' || 
                                 (error.message && error.message.toLowerCase().includes('network')) ||
                                 (errorMsg.toLowerCase().includes('network'))
            
            // 对于网络错误或500错误，我们假设请求可能已经到达服务器并处理成功
            // 因为用户观察到数据库已更新，即使前端收到错误
            if (isNetworkError || status === 500) {
                // 这些错误可能只是响应问题，但请求可能已经成功处理
                console.warn('⚠️ 网络错误或500错误，但请求可能已成功，刷新列表确认')
                
                // 延迟一会儿再刷新列表，给服务器一些时间处理
                setTimeout(() => {
                    fetchTagUsers(currentTagId.value)
                        .then(users => {
                            // 检查用户是否已在列表中
                            const userExists = users.some(user => user.id === parseInt(originalUserId) || user.id === originalUserId)
                            
                            if (userExists) {
                                alert(`用户ID ${originalUserId} 已成功添加到标签！`)
                            } else {
                                // 用户不在列表中，但仍然可能是成功但列表更新延迟
                                alert(`网络或服务器响应错误，但用户 ${originalUserId} 可能已添加成功。\n如果未出现在列表中，请稍后刷新页面或联系管理员。`)
                            }
                        })
                        .catch(refreshError => {
                            console.error('❌ 刷新用户列表失败:', refreshError)
                            alert(`网络或服务器响应错误，但用户 ${originalUserId} 可能已添加成功。\n请手动刷新页面检查列表。`)
                        })
                }, 500) // 延迟500ms刷新
            } else {
                // 对于其他类型的错误（非网络/500），正常处理
                fetchTagUsers(currentTagId.value)
                    .then(users => {
                        // 检查用户是否已在列表中
                        const userExists = users.some(user => user.id === parseInt(originalUserId) || user.id === originalUserId)
                        
                        let userMessage = ''
                        
                        if (userExists) {
                            userMessage = `用户ID ${originalUserId} 已成功添加到标签！`
                        } else if (status === 409) {
                            userMessage = `用户ID ${originalUserId} 可能已经在此标签中。\n已刷新列表，请确认用户是否已存在。`
                        } else if (status === 422) {
                            userMessage = `添加用户失败：数据验证错误（422）。\n错误信息：${errorMsg}`
                        } else if (status === 400) {
                            userMessage = `添加用户失败：请求错误（400）。\n错误信息：${errorMsg}`
                        } else if (status === 404) {
                            userMessage = `添加用户失败：用户或标签不存在（404）。\n错误信息：${errorMsg}`
                        } else if (status) {
                            userMessage = `添加用户失败：服务器返回 ${status} 错误。\n错误信息：${errorMsg}`
                        } else {
                            userMessage = `添加用户失败：${errorMsg}。\n请检查网络连接后重试。`
                        }
                        
                        alert(userMessage)
                    })
                    .catch(refreshError => {
                        console.error('❌ 刷新用户列表失败:', refreshError)
                        alert(`添加用户失败：${errorMsg}。\n刷新用户列表时也发生错误，请手动刷新页面检查。`)
                    })
            }
            
            // 无论何种情况，都关闭输入框
            showAddUserInput.value = false
        })
}

// 取消添加用户
const cancelAddUser = () => {
    newUserId.value = ''
    showAddUserInput.value = false
}

// 删除选中的用户
const deleteSelectedUsers = () => {
    if (selectedUserIds.value.length === 0) return

    if (!confirm(`确定要删除选中的 ${selectedUserIds.value.length} 个用户吗？`)) {
        return
    }

    // 记录删除前的数据用于日志
    const deletedUsers = fetchedTagUsers.value.filter(item => 
        selectedUserIds.value.includes(item.id)
    )
    
    // 创建所有删除请求的Promise数组
    const deletePromises = selectedUserIds.value.map(userId => {
        const requestData = {
            tag_id: currentTagId.value,
            user_id: userId
        }
        
        console.log('🗑️ 发送删除用户请求:', {
            url: '/tag/leave',
            method: 'DELETE',
            data: requestData,
            timestamp: new Date().toISOString()
        })
        
        return api.delete('/tag/leave', requestData)
            .then(response => {
                console.log('✅ 删除用户响应:', response)
                return { success: true, userId, response }
            })
            .catch(error => {
                console.error('❌ 删除用户失败:', {
                    userId,
                    error: error,
                    response: error.response ? {
                        status: error.response.status,
                        data: error.response.data
                    } : null,
                    timestamp: new Date().toISOString()
                })
                return { success: false, userId, error }
            })
    })
    
    // 等待所有请求完成
    Promise.all(deletePromises)
        .then(results => {
            const successResults = results.filter(r => r.success)
            const failedResults = results.filter(r => !r.success)
            
            if (failedResults.length === 0) {
                // 所有删除成功，刷新用户列表
                fetchTagUsers(currentTagId.value)
                alert(`成功删除 ${successResults.length} 个用户`)
            } else {
                // 部分失败
                if (successResults.length > 0) {
                    // 部分成功，刷新列表以同步状态
                    fetchTagUsers(currentTagId.value)
                    alert(`成功删除 ${successResults.length} 个用户，失败 ${failedResults.length} 个。请检查网络或用户权限。`)
                } else {
                    // 全部失败
                    alert('删除用户失败，请检查网络或联系管理员')
                }
            }
            
            // 无论成功或失败，都清空选中列表
            selectedUserIds.value = []
        })
        .catch(error => {
            console.error('❌ 批量删除用户失败:', error)
            alert('删除用户时发生错误，请重试')
            selectedUserIds.value = []
        })
}

// 打开创建标签弹窗
const openCreateDialog = () => {
    newTagForm.tag_name = ''
    newTagForm.tag_color = '#cccccc'
    newTagForm.description = ''
    showCreateDialog.value = true
}

// 关闭创建标签弹窗
const closeCreateDialog = () => {
    showCreateDialog.value = false
}

// 添加标签
const addLabel = () => {
    if (!newTagForm.tag_name.trim()) {
        alert('请输入标签名称')
        return
    }

    const requestData = {
        tag_name: newTagForm.tag_name.trim(),
        tag_color: newTagForm.tag_color,
        description: newTagForm.description.trim()
    }
    
    // 打印详细请求信息
    console.log('📤 发送创建标签请求:', {
        url: '/tag/create',
        method: 'POST',
        data: requestData,
        timestamp: new Date().toISOString(),
        note: '使用统一的api客户端，自动添加token'
    })
    
    // 发送POST请求创建标签，接口为/api/tag/create
    api.post('/tag/create', requestData)
        .then(response => {
            // api.js拦截器已经统一处理了响应格式，现在response可能是：
            // 1. 如果后端返回 { message: "success", data: { ...标签对象 } }，则response就是data字段（标签对象）
            // 2. 如果后端返回 { message: "success" }（无data字段），则response就是整个对象 { message: "success" }
            
            console.log('🔍 addLabel接收到的响应:', response)
            
            // 情况1：response是标签对象（有id和tag_name字段）
            if (response && typeof response === 'object' && response.id !== undefined && response.tag_name !== undefined) {
                // 直接使用后端返回的标签对象
                console.log('📦 使用后端返回的标签对象，添加到列表')
                label_list.value.push(response)
                
                // 打印创建信息
                logCreateTag(response)
                
                console.log('✅ 创建标签成功（使用后端返回数据）:', response)
            } 
            // 情况2：response是成功消息对象 { message: "success" }
            else if (response && typeof response === 'object' && response.message === 'success') {
                console.log('📝 后端返回成功消息，静默刷新标签列表')
                // 静默刷新标签列表，确保数据一致性
                refreshLabelList()
            }
            // 情况3：其他情况（理论上不会发生）
            else {
                console.warn('⚠️ 未知的响应格式，静默刷新标签列表', response)
                // 静默刷新标签列表
                refreshLabelList()
            }
            
            // 打印详细响应信息
            console.log('✅ 创建标签响应处理完成:', {
                status: 'success',
                originalResponse: response,
                timestamp: new Date().toISOString(),
                note: '请求成功，已更新本地标签列表'
            })
            
            // 关闭弹窗
            closeCreateDialog()
            
            // 显示成功弹窗提示
            alert('标签创建成功')
        })
        .catch(error => {
            console.error('❌ 创建标签错误详情:', {
                status: 'error',
                error: error,
                response: error.response ? {
                    status: error.response.status,
                    statusText: error.response.statusText,
                    data: error.response.data,
                    headers: error.response.headers
                } : null,
                request: error.request,
                config: error.config,
                timestamp: new Date().toISOString(),
                note: '请求失败，请检查网络或服务器状态'
            })
            // 显示错误消息给用户
            alert('创建标签失败，请检查网络或联系管理员')
        })
}

// 编辑标签
const editTag = (tagId) => {
    const tagIndex = label_list.value.findIndex(tag => tag.id === tagId)
    if (tagIndex === -1) return
    
    const oldTag = { ...label_list.value[tagIndex] }
    
    // 这里可以添加编辑逻辑，比如打开编辑弹窗
    // 为了简单起见，我们假设直接修改第一个字段作为示例
    // 在实际应用中应该打开编辑弹窗
    
    // 打印编辑信息
    logEditTag(tagId, oldTag, label_list.value[tagIndex])
    
    // 可以在这里调用sendToBackend函数发送到后端
    // sendToBackend('edit_tag', { id: tagId, old: oldTag, new: label_list.value[tagIndex] })
}

// 删除标签
const deleteTag = (tagId) => {
    if (!confirm('确定要删除这个标签吗？删除后不可恢复。')) {
        return
    }
    
    // 确保tagId是数字类型
    const numericTagId = Number(tagId)
    
    console.log('🗑️ 发送删除标签请求:', {
        url: '/tag/delete',
        method: 'DELETE',
        data: { tag_id: numericTagId },
        timestamp: new Date().toISOString(),
        note: '使用请求体发送数据，格式: {tag_id: number}'
    })
    
    // 发送DELETE请求，数据在请求体中
    api.delete('/tag/delete', { tag_id: numericTagId })
        .then(response => {
            console.log('✅ 删除标签响应:', response)
            
            // 从本地标签列表中移除
            const index = label_list.value.findIndex(tag => tag.id === tagId || tag.id === numericTagId)
            if (index !== -1) {
                const deletedTag = label_list.value[index]
                label_list.value.splice(index, 1)
                
                console.log('✅ 已从本地列表删除标签:', deletedTag)
            }
            
            // 弹窗提示成功
            alert('删除成功！')
        })
        .catch(error => {
            console.error('❌ 删除标签失败详情:', {
                error: error,
                response: error.response ? {
                    status: error.response.status,
                    statusText: error.response.statusText,
                    data: error.response.data,
                    headers: error.response.headers
                } : null,
                request: error.request,
                config: error.config,
                timestamp: new Date().toISOString(),
                note: '请求失败，请检查网络或服务器状态'
            })
            
            // 显示更详细的错误信息
            if (error.response?.status === 422) {
                alert('删除失败：数据验证错误（422）。\n服务器返回: ' + JSON.stringify(error.response?.data) + '\n请检查标签ID是否正确或是否有其他约束。')
            } else if (error.response?.status === 400) {
                alert('删除失败：请求格式错误（400）。\n服务器返回: ' + JSON.stringify(error.response?.data))
            } else {
                alert('删除标签失败，请检查网络或联系管理员')
            }
        })
}

// 日志函数
const logCreateTag = (tagData) => {
    console.log('📝 创建标签:', {
        id: tagData.id,
        tag_name: tagData.tag_name,
        tag_color: tagData.tag_color,
        description: tagData.description,
        created_at: new Date(tagData.created_at * 1000).toISOString()
    })
}

const logAddUser = (tagId, userData) => {
    console.log('➕ 添加用户到标签:', {
        tag_id: tagId,
        user_id: userData.user_id,
        created_at: new Date(userData.created_at * 1000).toISOString(),
        note: '用户名尚未获取，当前显示为XXX'
    })
}

const logEditTag = (tagId, oldData, newData) => {
    console.log('✏️ 编辑标签:', {
        tag_id: tagId,
        old_data: oldData,
        new_data: newData,
        changes: getObjectChanges(oldData, newData)
    })
}

const logDeleteUsers = (tagId, deletedUsers) => {
    console.log('🗑️ 删除标签用户:', {
        tag_id: tagId,
        deleted_count: deletedUsers.length,
        deleted_users: deletedUsers.map(user => ({
            id: user.id,
            username: user.username || '未知用户',
            avatar: user.avatar
        }))
    })
}

// 辅助函数：获取对象变化
const getObjectChanges = (oldObj, newObj) => {
    const changes = {}
    for (const key in newObj) {
        if (oldObj[key] !== newObj[key]) {
            changes[key] = {
                old: oldObj[key],
                new: newObj[key]
            }
        }
    }
    return changes
}

// 发送到后端函数（使用统一的api客户端）
const sendToBackend = (action, data) => {
    console.log(`📤 发送到后端 [${action}]:`, data)
    
    // 根据不同的action选择不同的HTTP方法和URL
    const endpoints = {
        'create_tag': { method: 'post', url: '/tag/create' },
        'edit_tag': { method: 'put', url: `/tags/${data.id}` },
        'add_user_to_tag': { method: 'post', url: `/tags/${data.tag_id}/users` },
        'delete_tag_users': { method: 'delete', url: `/tags/${data.tag_id}/users` }
    }
    
    const endpoint = endpoints[action]
    if (!endpoint) {
        console.error(`未知的action: ${action}`)
        return
    }
    
    // 打印详细请求信息
    console.log(`🔍 请求详情 [${action}]:`, {
        method: endpoint.method.toUpperCase(),
        url: endpoint.url,
        data: data,
        timestamp: new Date().toISOString(),
        note: '使用统一的api客户端，自动从pinia获取token'
    })
    
    // 使用统一的api客户端
    api[endpoint.method](endpoint.url, data)
        .then(response => {
            console.log(`✅ ${action} 成功:`, {
                status: 'success',
                data: response,
                timestamp: new Date().toISOString(),
                note: '请求成功完成'
            })
            // 这里可以根据需要更新本地状态或显示成功消息
        })
        .catch(error => {
            console.error(`❌ ${action} 失败:`, {
                status: 'error',
                error: error,
                timestamp: new Date().toISOString(),
                note: '请求失败，请检查错误详情'
            })
            // 这里可以显示错误消息给用户
        })
}
</script>

<style scoped>
.loading {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.circle {
    width: 50px;
    height: 50px;
}

.header {
    padding: 30px 20px 10px 20px;
    width: 100%;
    box-sizing: border-box;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
    overflow: hidden;
}

.header h1 {
    margin: 0;
}

.add-btn {
    padding: 10px 20px;
    background-color: #4CAF50;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-size: 16px;
}

.add-btn:hover {
    background-color: #45a049;
}

.tag-list {
    padding: 0 25px;
    width: 100%;
    box-sizing: border-box;
    overflow-x: hidden;
    overflow-y: auto;
}

.content {
    overflow-x: hidden;
    padding: 0 24px;
    overflow-y: auto;
    width: 100%;
    box-sizing: border-box;
    margin: 0;
    padding: 0 0 20px 0;
}

.tag-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 15px 20px;
    margin-bottom: 12px;
    background-color: #fff;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    width: 100%;
    box-sizing: border-box;
}

.tag-item:hover {
    background-color: #f5f5f5;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.tag-left {
    display: flex;
    align-items: center;
    gap: 10px;
}

.tag-color {
    width: 16px;
    height: 16px;
    border-radius: 2px;
    display: inline-block;
}

.tag-name {
    font-size: 16px;
    font-weight: 600;
    color: #333;
}

.tag-right {
    display: flex;
    align-items: center;
    gap: 10px;
    max-width: 60%;
    min-width: 0;
}

.tag-description {
    font-size: 14px;
    color: #666;
    text-align: right;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: normal;
    word-break: break-word;
    display: block;
    flex-shrink: 1;
}

.delete-tag-btn {
    padding: 5px 12px;
    background-color: #dc3545;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    font-size: 12px;
    flex-shrink: 0;
    transition: background-color 0.2s;
}

.delete-tag-btn:hover {
    background-color: #c82333;
}

.delete-tag-btn:active {
    background-color: #bd2130;
}

/* 弹窗样式 */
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
    overflow: hidden;
}

.modal-content {
    background-color: white;
    width: 90%;
    max-width: 700px;
    max-height: 80%;
    border-radius: 10px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    overflow-x: hidden;
    margin: 0 10px;
}

.modal-header {
    padding: 20px;
    background-color: #f5f5f5;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #ddd;
}

.modal-header h2 {
    margin: 0;
}

.close-btn {
    font-size: 24px;
    cursor: pointer;
    color: #999;
}

.close-btn:hover {
    color: #333;
}

.modal-body {
    padding: 20px;
    overflow-y: auto;
    flex-grow: 1;
}

.tag-info {
    display: flex;
    align-items: center;
    margin-bottom: 20px;
    padding-bottom: 15px;
    border-bottom: 1px solid #eee;
}

.tag-info .tag-color {
    width: 20px;
    height: 20px;
    margin-right: 10px;
}

.tag-info .tag-name {
    font-size: 20px;
    font-weight: bold;
    margin-right: 15px;
}

.tag-info .tag-desc {
    color: #666;
    font-size: 14px;
}

.user-list-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 15px;
}

.user-list-header-buttons {
    display: flex;
    gap: 10px;
}

.add-user-btn, .manage-btn {
    padding: 8px 15px;
    background-color: #007bff;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-size: 14px;
}

.add-user-btn:hover, .manage-btn:hover {
    background-color: #0056b3;
}

.add-user-section {
    margin-bottom: 20px;
    padding: 15px;
    background-color: #f8f9fa;
    border-radius: 5px;
    border: 1px solid #e9ecef;
}

.add-user-input-group {
    display: flex;
    gap: 10px;
    align-items: center;
    margin-bottom: 10px;
}

.user-id-input {
    flex: 1;
    padding: 8px 12px;
    border: 1px solid #ddd;
    border-radius: 4px;
    font-size: 14px;
}

.user-id-input:focus {
    outline: none;
    border-color: #007bff;
}

.confirm-add-btn, .cancel-add-btn {
    padding: 8px 15px;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-size: 14px;
}

.confirm-add-btn {
    background-color: #28a745;
    color: white;
}

.confirm-add-btn:hover:not(:disabled) {
    background-color: #218838;
}

.confirm-add-btn:disabled {
    background-color: #6c757d;
    cursor: not-allowed;
}

.cancel-add-btn {
    background-color: #6c757d;
    color: white;
}

.cancel-add-btn:hover {
    background-color: #5a6268;
}

.add-user-hint {
    font-size: 12px;
    color: #6c757d;
    font-style: italic;
}

.user-list {
    margin-bottom: 20px;
}

.user-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px;
    border-bottom: 1px solid #eee;
}

.user-item:hover {
    background-color: #f9f9f9;
}

.user-info {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
}

.user-id,
.user-name,
.join-time {
    font-size: 14px;
}

.user-action {
    display: flex;
    align-items: center;
    gap: 5px;
}

.modal-footer {
    padding: 15px;
    background-color: #f5f5f5;
    border-top: 1px solid #ddd;
    text-align: right;
}

.delete-btn {
    padding: 10px 20px;
    background-color: #dc3545;
    color: white;
    border: none;
    border-radius: 5px;
    cursor: pointer;
}

.delete-btn:hover:not(:disabled) {
    background-color: #c82333;
}

.delete-btn:disabled {
    background-color: #e0a3ab;
    cursor: not-allowed;
}

/* 创建标签弹窗特定样式 */
.create-modal {
    max-width: 500px;
    max-height: 85%;
}

.create-form {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.form-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.form-group label {
    font-weight: 600;
    color: #333;
    font-size: 14px;
}

.form-input, .form-textarea {
    padding: 10px;
    border: 1px solid #ddd;
    border-radius: 4px;
    font-size: 14px;
    transition: border-color 0.2s;
    width: 100%;
    box-sizing: border-box;
}

.form-input:focus, .form-textarea:focus {
    outline: none;
    border-color: #007bff;
}

.form-textarea {
    resize: vertical;
    min-height: 80px;
}

.color-picker {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 10px;
}

.color-input {
    width: 40px;
    height: 40px;
    padding: 0;
    border: none;
    border-radius: 4px;
    cursor: pointer;
}

.color-preview {
    width: 30px;
    height: 30px;
    border-radius: 4px;
    border: 1px solid #ddd;
}

.color-value {
    font-size: 12px;
    color: #666;
    font-family: monospace;
}

.color-options {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 5px;
}

.color-option {
    width: 25px;
    height: 25px;
    border-radius: 4px;
    cursor: pointer;
    border: 2px solid transparent;
    transition: transform 0.2s, border-color 0.2s;
}

.color-option:hover {
    transform: scale(1.1);
}

.color-option.selected {
    border-color: #333;
    transform: scale(1.1);
}

.create-modal .modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    padding: 20px;
}

.cancel-btn, .submit-btn {
    padding: 10px 20px;
    border: none;
    border-radius: 5px;
    font-size: 14px;
    cursor: pointer;
    transition: background-color 0.2s;
}

.cancel-btn {
    background-color: #6c757d;
    color: white;
}

.cancel-btn:hover {
    background-color: #5a6268;
}

.submit-btn {
    background-color: #28a745;
    color: white;
}

.submit-btn:hover {
    background-color: #218838;
}

/* 禁用光标样式 */
.no-cursor {
    cursor: default !important;
    user-select: none !important;
}

.tag-item, .add-btn, .manage-btn, .delete-btn, .cancel-btn, .submit-btn,
.close-btn, .color-option, .form-input, .form-textarea, .color-input,
.add-user-btn, .confirm-add-btn, .cancel-add-btn {
    user-select: none;
}

/* 只允许文本输入框有光标 */
.form-input[type="text"], .form-textarea, .user-id-input {
    cursor: text;
    user-select: auto;
}

/* 空状态样式 */
.empty-state {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 60px 20px;
    text-align: center;
    color: #888;
    min-height: 300px;
    font-size: 18px;
    cursor: default;
    user-select: none;
    background-color: #f9f9f9;
    border-radius: 8px;
    margin: 0 25px;
}

/* 禁用其他交互元素的光标选择 */
.modal-header h2, .modal-header .close-btn, .tag-info .tag-name, 
.tag-info .tag-desc, .user-list-header h3, .user-info span,
.tag-name, .tag-description, .header h1 {
    user-select: none;
    cursor: default;
}
</style>

