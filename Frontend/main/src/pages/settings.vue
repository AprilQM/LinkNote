<template>
  <div class="settings-wrapper">
    <div class="settings-page">
      <div class="settings-container">
        <div class="settings-header">
          <h2 class="settings-title">设置</h2>
          <p class="settings-subtitle">管理您的账户和应用偏好</p>
        </div>

        <div class="settings-content">
          <div class="settings-section" v-for="(section, sectionIndex) in settingsSections" :key="sectionIndex">
            <h3 class="section-title">{{ section.title }}</h3>
            <div class="section-items">
              <div 
                v-for="(item, itemIndex) in section.items" 
                :key="itemIndex"
                class="settings-item-wrapper"
              >
                <div 
                  class="settings-item"
                  :class="{ 'settings-item-clickable': item.clickable }"
                  @click="item.clickable ? handleItemClick(item) : null"
                >
                  <div class="item-left">
                    <div class="item-icon" :style="{ backgroundColor: item.iconColor }">
                      <span class="iconfont" v-if="item.icon">{{ item.icon }}</span>
                    </div>
                    <div class="item-info">
                      <div class="item-label">{{ item.label }}</div>
                      <div class="item-description">{{ item.description }}</div>
                    </div>
                  </div>
                  <div class="item-right">
                    <SwitchItem 
                      v-if="item.type === 'switch'" 
                      :model-value="item.value"
                      @update:model-value="(val) => handleSwitchChange(item, val)"
                    />
                    <div v-else-if="item.type === 'value'" class="item-value">
                      {{ item.value }}
                    </div>
                    <div v-else-if="item.type === 'action' && item.showArrow" class="item-arrow">
                      <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                        <path d="M6 3L11 8L6 13" stroke="#c9c9c9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                      </svg>
                    </div>
                  </div>
                </div>
                
                <!-- 二级展开项 -->
                <template v-if="item.subItems !== undefined && item.subItems !== null">
                  <div class="sub-items" :class="{ 'sub-items-open': item.expanded }">
                    <div 
                      v-for="(subItem, subIndex) in item.subItems" 
                      :key="subIndex"
                      class="sub-item"
                      @click="handleSubItemClick(item, subItem)"
                    >
                      <span class="sub-item-label">{{ subItem.label }}</span>
                      <div class="sub-item-arrow">
                        <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
                          <path d="M5 2.5L9 6.5L5 10.5" stroke="#c9c9c9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                      </div>
                    </div>
                  </div>
                </template>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 弹窗面板 -->
    <Teleport to="body">
      <div v-if="currentPanel" class="panel-overlay" @click="closePanel">
        <div class="panel-dialog" @click.stop>
          <div class="panel-header">
            <h3 class="panel-title">{{ currentPanel.title }}</h3>
            <button class="panel-close" @click="closePanel">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M15 5L5 15M5 5L15 15" stroke="#c9c9c9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </button>
          </div>
          <div class="panel-body">
            <FormComponent
              v-if="currentPanel.type === 'form'"
              :fields="currentPanel.fields"
              :initial-values="currentPanel.data"
              @submit="handlePanelSubmit"
              @cancel="closePanel"
            />
            <div v-else-if="currentPanel.type === 'notification-detail'" class="notification-detail-panel">
              <div class="notification-detail-item">
                <span class="notification-detail-label">是否显示</span>
                <SwitchItem 
                  :model-value="tempNotificationSettings[currentPanel.notificationType].show"
                  @update:model-value="(val) => updateTempNotificationSetting(currentPanel.notificationType, 'show', val)"
                />
              </div>
              <div class="notification-detail-item" v-if="tempNotificationSettings[currentPanel.notificationType].show">
                <span class="notification-detail-label">显示时间（秒，0表示不自动消失）</span>
                <input 
                  type="number" 
                  :value="tempNotificationSettings[currentPanel.notificationType].duration"
                  @input="updateTempNotificationSetting(currentPanel.notificationType, 'duration', $event.target.value)"
                  class="notification-detail-input"
                  min="0"
                />
              </div>
              <div class="notification-detail-actions">
                <button class="button button-cancel" @click="handleNotificationCancel">取消</button>
                <button class="button button-confirm" @click="handleNotificationSave">保存</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import SwitchItem from '@/components/form/SwitchItem.vue'
import FormComponent from '@/components/form/FormComponent.vue'
import { useUrlUtil } from '@/utils/urlUtil'
import { useRsaUtil } from '@/utils/rsaUtil'
import { useRandomUtil } from '@/utils/randomUtil'
import { useTip } from '@/stores/useTipStore'
import { useNotice } from '@/stores/useNoticeStore'
import { useUserUtil } from '@/utils/userUtil'
import { useUser } from '@/stores/useUserStore'

const router = useRouter()
const { apiAjax } = useUrlUtil(router, router)
const { encryptWithPublicKey } = useRsaUtil()
const { createRandomString } = useRandomUtil()
const tipStore = useTip()
const notice = useNotice()
const user = useUser()
const { updateUser } = useUserUtil(router, router)

const currentPanel = ref(null)

const settingsSections = reactive([
  {
    title: '账户设置',
    items: [
      {
        type: 'action',
        label: '个人信息',
        description: '修改头像、昵称和个人简介',
        icon: '',
        iconColor: 'var(--primary-blue_1)',
        clickable: true,
        action: 'editProfile',
        showArrow: true,
        expanded: false,
        subItems: [
          { label: '修改用户名', key: 'username' },
          { label: '修改头像', key: 'avatar' },
          { label: '修改壁纸', key: 'background' },
          { label: '修改个性签名', key: 'slogan' }
        ]
      },
      {
        type: 'action',
        label: '账号安全',
        description: '修改密码和安全设置',
        icon: '',
        iconColor: 'var(--secondary-orange_1)',
        clickable: true,
        action: 'security',
        showArrow: true,
        expanded: false,
        subItems: [
          { label: '修改密码', key: 'password' }
        ]
      }
    ]
  },
  {
    title: '应用偏好',
    items: [
      {
        type: 'action',
        label: '消息通知',
        description: '设置消息通知偏好',
        icon: '',
        iconColor: '#666',
        clickable: true,
        action: 'notifications',
        showArrow: true,
        expanded: false,
        subItems: [
          { label: '紧急消息设置', key: 'matter' },
          { label: '正常消息设置', key: 'usual' },
          { label: '可忽略消息设置', key: 'ignore' }
        ]
      }
    ]
  },
  {
    title: '关于语链',
    items: [
      {
        type: 'action',
        label: '用户协议',
        description: '查看用户服务协议',
        icon: '',
        iconColor: 'var(--primary-grey_1)',
        clickable: true,
        action: 'userAgreement',
        showArrow: true
      },
      {
        type: 'action',
        label: '隐私政策',
        description: '查看隐私保护政策',
        icon: '',
        iconColor: 'var(--primary-grey_1)',
        clickable: true,
        action: 'privacyPolicy',
        showArrow: true
      }
    ]
  }
])

const profileData = reactive({
  username: '',
  slogan: '',
  avatar: '',
  background: ''
})

const profileFields = {
  username: [
    {
      name: 'username',
      type: 'text',
      label: '用户名',
      placeholder: '请输入用户名',
      required: true,
      maxlength: 20
    }
  ],
  avatar: [
    {
      name: 'avatar',
      type: 'file',
      label: '头像',
      placeholder: '点击上传头像',
      accept: 'image/*'
    }
  ],
  background: [
    {
      name: 'background',
      type: 'file',
      label: '壁纸',
      placeholder: '点击上传壁纸',
      accept: 'image/*'
    }
  ],
  slogan: [
    {
      name: 'slogan',
      type: 'textarea',
      label: '个性签名',
      placeholder: '请输入个性签名',
      rows: 3,
      maxlength: 100
    }
  ]
}

const securityData = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const securityFields = [
  {
    name: 'old_password',
    type: 'password',
    label: '旧密码',
    placeholder: '请输入旧密码',
    required: true
  },
  {
    name: 'new_password',
    type: 'password',
    label: '新密码',
    placeholder: '请输入新密码',
    required: true,
    minlength: 6
  },
  {
    name: 'confirm_password',
    type: 'password',
    label: '确认新密码',
    placeholder: '请再次输入新密码',
    required: true
  }
]

const notificationSettings = reactive({
  matter: {
    title: '紧急消息',
    show: user.notification_settings?.matter?.show ?? true,
    duration: user.notification_settings?.matter?.duration ?? 0
  },
  usual: {
    title: '正常消息',
    show: user.notification_settings?.usual?.show ?? true,
    duration: user.notification_settings?.usual?.duration ?? 10
  },
  ignore: {
    title: '可忽略消息',
    show: user.notification_settings?.ignore?.show ?? true,
    duration: user.notification_settings?.ignore?.duration ?? 5
  }
})

// 临时通知设置（用于编辑）
const tempNotificationSettings = reactive({
  matter: {
    show: notificationSettings.matter.show,
    duration: notificationSettings.matter.duration
  },
  usual: {
    show: notificationSettings.usual.show,
    duration: notificationSettings.usual.duration
  },
  ignore: {
    show: notificationSettings.ignore.show,
    duration: notificationSettings.ignore.duration
  }
})

const handleSwitchChange = (item, value) => {
  item.value = value
  console.log(`Setting ${item.key} changed to:`, value)
}

const handleItemClick = (item) => {
  item.expanded = !item.expanded
  if (item.action === 'userAgreement') {
    router.push('/document?type=userAgreement')
  } else if (item.action === 'privacyPolicy') {
    router.push('/document?type=privacyPolicy')
  } else if (item.action) {
    console.log('Action clicked:', item.action)
  }
}

const handleSubItemClick = (item, subItem) => {
  if (item.action === 'editProfile') {
    const fieldLabels = {
      username: '修改用户名',
      avatar: '修改头像',
      background: '修改壁纸',
      slogan: '修改个性签名'
    }
    
    // 头像和壁纸跳转到 cut 页面
    if (subItem.key === 'avatar') {
      router.push('/cut?type=avatar')
      return
    }
    if (subItem.key === 'background') {
      router.push('/cut?type=background')
      return
    }
    
    // 设置表单初始值
    if (subItem.key === 'username') {
      profileData.username = user.username
    } else if (subItem.key === 'slogan') {
      profileData.slogan = user.slogan
    }
    
    currentPanel.value = {
      title: fieldLabels[subItem.key],
      type: 'form',
      fields: profileFields[subItem.key],
      data: profileData,
      action: 'profile'
    }
  } else if (item.action === 'security') {
    currentPanel.value = {
      title: '修改密码',
      type: 'form',
      fields: securityFields,
      data: securityData,
      action: 'security'
    }
  } else if (item.action === 'notifications') {
    const typeLabels = {
      matter: '紧急消息设置',
      usual: '正常消息设置',
      ignore: '可忽略消息设置'
    }
    currentPanel.value = {
      title: typeLabels[subItem.key],
      type: 'notification-detail',
      notificationType: subItem.key
    }
    
    // 初始化临时设置
    tempNotificationSettings.matter.show = notificationSettings.matter.show
    tempNotificationSettings.matter.duration = notificationSettings.matter.duration
    tempNotificationSettings.usual.show = notificationSettings.usual.show
    tempNotificationSettings.usual.duration = notificationSettings.usual.duration
    tempNotificationSettings.ignore.show = notificationSettings.ignore.show
    tempNotificationSettings.ignore.duration = notificationSettings.ignore.duration
  }
}

const closePanel = () => {
  currentPanel.value = null
}

const handlePanelSubmit = (formData) => {
  if (currentPanel.value.action === 'profile') {
    // 提交个人信息修改
    const key = Object.keys(formData)[0]
    const value = formData[key]
    
    let apiUrl = ''
    let requestData = {}
    
    if (key === 'username') {
      apiUrl = '/api/user/username'
      requestData = { username: value }
    } else if (key === 'slogan') {
      apiUrl = '/api/user/slogan'
      requestData = { slogan: value }
    }
    
    if (apiUrl) {
      apiAjax(
        'PUT',
        apiUrl,
        requestData,
        function (res) {
          tipStore.addTip('success', '修改成功')
          closePanel()
          // 更新用户信息
          updateUser()
        },
        function (err) {
          const detail = err.response?.data?.detail
          tipStore.addTip('error', detail || '修改失败')
        },
        true
      )
    }
  } else if (currentPanel.value.action === 'security') {
    if (formData.new_password !== formData.confirm_password) {
      tipStore.addTip('error', '两次密码输入不一致')
      return
    }
    
    // 加密并提交密码修改
    const identification = createRandomString(32)
    const identificationNew = createRandomString(32)
    
    // 获取公钥并加密旧密码
    apiAjax(
      "GET",
      `/api/encrypt/public_key`,
      { identification },
      function (public_key_res) {
        if (public_key_res.message === "success") {
          const public_key = public_key_res.data
          
          // Base64 编码旧密码并加密
          const oldPasswordBase64 = btoa(unescape(encodeURIComponent(formData.old_password)))
          
          encryptWithPublicKey(oldPasswordBase64, public_key)
            .then(function (encrypted_old_password) {
              // 获取公钥并加密新密码
              apiAjax(
                "GET",
                `/api/encrypt/public_key`,
                { identification: identificationNew },
                function (public_key_res_new) {
                  if (public_key_res_new.message === "success") {
                    const public_key_new = public_key_res_new.data
                    
                    // Base64 编码新密码并加密
                    const newPasswordBase64 = btoa(unescape(encodeURIComponent(formData.new_password)))
                    
                    encryptWithPublicKey(newPasswordBase64, public_key_new)
                      .then(function (encrypted_new_password) {
                        // 提交密码修改请求
                        apiAjax(
                          "PUT",
                          "/api/user/password",
                          {
                            old_password: encrypted_old_password,
                            new_password: encrypted_new_password,
                            identification: identification,
                            identification_new: identificationNew
                          },
                          function (res) {
                            tipStore.addTip('success', '密码修改成功')
                            closePanel()
                            // 清空表单
                            formData.old_password = ''
                            formData.new_password = ''
                            formData.confirm_password = ''
                          },
                          function (err) {
                            const detail = err.response?.data?.detail
                            tipStore.addTip('error', detail || '密码修改失败')
                          },
                          true
                        )
                      })
                  }
                },
                function (err) {
                  tipStore.addTip('error', err.response?.data?.detail || '获取公钥失败')
                },
                true
              )
            })
        }
      },
      function (err) {
        tipStore.addTip('error', err.response?.data?.detail || '获取公钥失败')
      },
      true
    )
  } else {
    console.log('Panel submit:', formData)
    closePanel()
  }
}

const updateNotificationSetting = (type, key, value) => {
  notificationSettings[type][key] = value
  // 同时更新 pinia 中的通知设置
  user.notification_settings[type][key] = value
  // 通知 notice 组件更新设置
  notice.updateSettings(user.notification_settings)
  console.log(`Notification setting ${type}.${key} changed to:`, value)
}

const updateTempNotificationSetting = (type, key, value) => {
  tempNotificationSettings[type][key] = value
  console.log(`Temp notification setting ${type}.${key} changed to:`, value)
}

const handleNotificationCancel = () => {
  // 恢复临时设置到原始值
  tempNotificationSettings.matter.show = notificationSettings.matter.show
  tempNotificationSettings.matter.duration = notificationSettings.matter.duration
  tempNotificationSettings.usual.show = notificationSettings.usual.show
  tempNotificationSettings.usual.duration = notificationSettings.usual.duration
  tempNotificationSettings.ignore.show = notificationSettings.ignore.show
  tempNotificationSettings.ignore.duration = notificationSettings.ignore.duration
  closePanel()
}

const handleNotificationSave = () => {
  // 保存临时设置到正式设置
  notificationSettings.matter.show = tempNotificationSettings.matter.show
  notificationSettings.matter.duration = tempNotificationSettings.matter.duration
  notificationSettings.usual.show = tempNotificationSettings.usual.show
  notificationSettings.usual.duration = tempNotificationSettings.usual.duration
  notificationSettings.ignore.show = tempNotificationSettings.ignore.show
  notificationSettings.ignore.duration = tempNotificationSettings.ignore.duration
  
  // 同时更新 pinia 中的通知设置
  user.notification_settings.matter.show = notificationSettings.matter.show
  user.notification_settings.matter.duration = notificationSettings.matter.duration
  user.notification_settings.usual.show = notificationSettings.usual.show
  user.notification_settings.usual.duration = notificationSettings.usual.duration
  user.notification_settings.ignore.show = notificationSettings.ignore.show
  user.notification_settings.ignore.duration = notificationSettings.ignore.duration
  
  // 通知 notice 组件更新设置
  notice.updateSettings(user.notification_settings)
  
  // 提交到后端
  apiAjax(
    'PUT',
    '/api/user/settings',
    {
      notification_settings: {
        matter_show: notificationSettings.matter.show,
        matter_duration: notificationSettings.matter.duration,
        usual_show: notificationSettings.usual.show,
        usual_duration: notificationSettings.usual.duration,
        ignore_show: notificationSettings.ignore.show,
        ignore_duration: notificationSettings.ignore.duration
      }
    },
    function (res) {
      tipStore.addTip('success', '通知设置已保存')
      closePanel()
    },
    function (err) {
      const detail = err.response?.data?.detail
      tipStore.addTip('error', detail || '保存失败')
    },
    true
  )
}
</script>

<style scoped>
.settings-wrapper {
  width: 100%;
  height: 100%;
  overflow-y: auto;
  overflow-x: hidden;
}

.settings-page {
  width: 100%;
  min-height: 100%;
  padding: 16px;
  animation: fadeIn 0.3s ease-in-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.settings-container {
  max-width: 800px;
  margin: 0 auto;
}

.settings-header {
  margin-bottom: 24px;
  text-align: center;
}

.settings-title {
  font-size: 28px;
  font-weight: bold;
  color: var(--primary-grey_1);
  margin: 0 0 8px 0;
}

.settings-subtitle {
  font-size: 14px;
  color: var(--primary-grey_2);
  margin: 0;
}

.settings-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.settings-section {
  background-color: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px var(--primary-shadow);
  overflow: hidden;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--primary-grey_1);
  margin: 0;
  padding: 16px 20px;
  border-bottom: 1px solid var(--primary-grey_5);
}

.section-items {
  padding: 8px 0;
}

.settings-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  transition: background-color 0.2s ease;
}

.settings-item-clickable {
  cursor: pointer;
}

.settings-item-clickable:hover {
  background-color: var(--primary-grey_7);
}

.item-left {
  display: flex;
  align-items: center;
  flex: 1;
  min-width: 0;
}

.item-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
  flex-shrink: 0;
}

.item-icon .iconfont {
  font-size: 20px;
  color: #fff;
}

.item-info {
  flex: 1;
  min-width: 0;
}

.item-label {
  font-size: 15px;
  font-weight: 500;
  color: var(--primary-grey_1);
  margin-bottom: 4px;
}

.item-description {
  font-size: 13px;
  color: var(--primary-grey_2);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.item-right {
  display: flex;
  align-items: center;
  margin-left: 12px;
  flex-shrink: 0;
}

.item-value {
  font-size: 14px;
  color: var(--primary-grey_2);
}

.item-arrow {
  display: flex;
  align-items: center;
}

.sub-items {
  padding: 0 0 8px 0;
  overflow: hidden;
  max-height: 0;
  opacity: 0;
  transition: max-height 0.3s ease, opacity 0.3s ease;
}

.sub-items-open {
  max-height: 200px;
  opacity: 1;
}

.sub-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px 12px 72px;
  cursor: pointer;
  transition: background-color 0.2s;
  border-bottom: 1px solid var(--primary-grey_6);
}

.sub-item:last-child {
  border-bottom: none;
}

.sub-item:hover {
  background-color: var(--primary-grey_7);
}

.sub-item-label {
  font-size: 14px;
  color: var(--primary-grey_2);
}

.sub-item-arrow {
  display: flex;
  align-items: center;
}

.panel-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(4px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  animation: fadeInOverlay 0.2s ease;
}

@keyframes fadeInOverlay {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.panel-dialog {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
  width: 90%;
  max-width: 500px;
  max-height: 80vh;
  overflow: hidden;
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  border-bottom: 1px solid var(--primary-grey_5);
}

.panel-title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--primary-grey_1);
}

.panel-close {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  transition: background-color 0.2s;
}

.panel-close:hover {
  background-color: var(--primary-grey_6);
}

.panel-body {
  padding: 24px;
  overflow-y: auto;
  max-height: calc(80vh - 73px);
}

.notification-detail-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.notification-detail-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 0;
}

.notification-detail-item:not(:last-child) {
  border-bottom: 1px solid var(--primary-grey_5);
}

.notification-detail-label {
  font-size: 14px;
  color: var(--primary-grey_2);
  flex: 1;
}

.notification-detail-input {
  width: 120px;
  padding: 8px 12px;
  font-size: 14px;
  color: var(--primary-grey_1);
  background-color: #fff;
  border: 1px solid var(--primary-grey_4);
  border-radius: 6px;
  outline: none;
  transition: border-color 0.2s;
}

.notification-detail-input:focus {
  border-color: var(--primary-blue_1);
}

.notification-detail-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 20px;
}

.notification-detail-actions .button {
  padding: 10px 24px;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.2s;
}

.notification-detail-actions .button-cancel {
  background: var(--primary-grey_5);
  color: var(--primary-grey_2);
}

.notification-detail-actions .button-cancel:hover {
  background: #d9d9d9;
}

.notification-detail-actions .button-confirm {
  background: var(--primary-blue_1);
  color: white;
}

.notification-detail-actions .button-confirm:hover {
  background: var(--primary-blue_2);
}

@media screen and (max-width: 768px) {
  .settings-wrapper {
    overflow-y: auto;
  }

  .settings-page {
    padding: 12px;
  }

  .settings-title {
    font-size: 24px;
  }

  .settings-subtitle {
    font-size: 13px;
  }

  .settings-section {
    border-radius: 8px;
  }

  .section-title {
    font-size: 15px;
    padding: 14px 16px;
  }

  .settings-item {
    padding: 14px 16px;
  }

  .item-icon {
    width: 36px;
    height: 36px;
    border-radius: 8px;
    margin-right: 10px;
  }

  .item-icon .iconfont {
    font-size: 18px;
  }

  .item-label {
    font-size: 14px;
  }

  .item-description {
    font-size: 12px;
  }

  .panel-dialog {
    width: 95%;
    max-width: 400px;
  }

  .panel-header {
    padding: 16px 20px;
  }

  .panel-title {
    font-size: 16px;
  }

  .panel-body {
    padding: 20px;
  }
}

@media screen and (max-width: 480px) {
  .settings-wrapper {
    overflow-y: auto;
  }

  .settings-page {
    padding: 8px;
  }

  .settings-title {
    font-size: 20px;
  }

  .settings-header {
    margin-bottom: 16px;
  }

  .settings-content {
    gap: 16px;
  }

  .item-label {
    font-size: 14px;
  }

  .item-description {
    display: none;
  }

  .panel-dialog {
    width: 100%;
    max-width: none;
    border-radius: 12px 12px 0 0;
    position: fixed;
    bottom: 0;
    top: auto;
    max-height: 70vh;
    animation: slideUpMobile 0.3s ease;
  }

  @keyframes slideUpMobile {
    from {
      transform: translateY(100%);
    }
    to {
      transform: translateY(0);
    }
  }

  .panel-header {
    padding: 16px;
  }

  .panel-body {
    padding: 16px;
  }
}
</style>