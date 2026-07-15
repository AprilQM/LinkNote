import axios from 'axios'

// 创建axios实例
const apiClient = axios.create({
  // 基础URL，可以在一个地方统一修改
  baseURL: '/api',
  timeout: 10000, // 请求超时时间
  headers: {
    'Content-Type': 'application/json'
  }
})

// 导出基础URL（不含/api路径）用于其他用途
export const BASE_URL = ''

// 请求拦截器：自动添加token
apiClient.interceptors.request.use(
  (config) => {
    // 打印请求详情，便于调试分页参数
    console.log('🔍 API请求详情:', {
      url: config.url,
      method: config.method,
      params: config.params,
      data: config.data
    });
    
    try {
      // 从localStorage获取token，因为useUserStore将token保存在localStorage中
      const userStr = localStorage.getItem('user')
      if (userStr) {
        const user = JSON.parse(userStr)
        if (user.token) {
          config.headers.Authorization = `Bearer ${user.token}`
          console.log('✅ 已添加token到请求头:', config.url)
        } else {
          console.warn('⚠️ localStorage中的user对象没有token字段')
        }
      } else {
        console.warn('⚠️ localStorage中没有user对象')
      }
    } catch (error) {
      console.warn('无法从localStorage获取token:', error.message)
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器：统一处理错误
apiClient.interceptors.response.use(
  (response) => {
    // 打印完整响应以便调试
    console.log('🔍 API响应原始数据:', {
      status: response.status,
      statusText: response.statusText,
      data: response.data,
      headers: response.headers
    })
    
    // 根据常见的响应结构返回数据
    const data = response.data
    
    // 统一处理 message: "success" 格式的响应
    if (data && typeof data === 'object' && data.message === 'success') {
      console.log('✅ 后端返回成功消息:', data.message)
      
      // 如果响应中有 data 字段，无论是否为空对象，都返回 data 字段
      if ('data' in data) {
        console.log('📦 返回data字段:', data.data)
        return data.data
      } else {
        // 如果没有 data 字段，返回整个响应对象
        console.log('📄 返回整个响应对象（无data字段）:', data)
        return data
      }
    }
    
    // 如果后端返回的数据结构是 { code: 0, data: {...}, message: 'success' }
    if (data && typeof data === 'object' && 'code' in data && 'data' in data) {
      // 假设code为0表示成功
      if (data.code === 0) {
        console.log('✅ 后端返回成功，返回data字段:', data.data)
        return data.data
      } else {
        // 如果code不为0，抛出错误，让catch处理
        const error = new Error(data.message || '请求失败')
        error.code = data.code
        error.data = data.data
        return Promise.reject(error)
      }
    }
    
    // 如果后端返回的数据结构是 { data: {...} }（嵌套的data）
    if (data && typeof data === 'object' && 'data' in data && Object.keys(data).length === 1) {
      console.log('📦 返回嵌套的data字段:', data.data)
      return data.data
    }
    
    // 默认直接返回整个响应数据
    console.log('📄 返回原始响应数据:', data)
    return data
  },
  (error) => {
    // 统一错误处理
    const { response } = error
    if (response) {
      console.error('❌ API请求错误:', {
        status: response.status,
        statusText: response.statusText,
        data: response.data,
        headers: response.headers,
        url: response.config?.url,
        method: response.config?.method
      })
      
      switch (response.status) {
        case 401:
          // token过期或未授权
          console.error('未授权或token过期')
          // 可以在这里触发登出逻辑
          break
        case 403:
          console.error('拒绝访问')
          break
        case 404:
          console.error('请求的资源不存在')
          break
        case 500:
          console.error('服务器内部错误')
          break
        default:
          console.error('请求错误', response.status)
      }
    } else {
      console.error('网络错误或服务器无响应:', error.message)
    }
    return Promise.reject(error)
  }
)

// 导出常用的HTTP方法
export default {
  // 通用请求方法
  request(config) {
    return apiClient.request(config)
  },
  
  // GET请求
  get(url, params = {}, config = {}) {
    return apiClient.get(url, { params, ...config })
  },
  
  // POST请求
  post(url, data = {}, config = {}) {
    return apiClient.post(url, data, config)
  },
  
  // PUT请求
  put(url, data = {}, config = {}) {
    return apiClient.put(url, data, config)
  },
  
  // DELETE请求
  delete(url, data = {}, config = {}) {
    return apiClient.delete(url, { data, ...config })
  },
  
  // PATCH请求
  patch(url, data = {}, config = {}) {
    return apiClient.patch(url, data, config)
  },
  
  // 文件上传
  upload(url, formData, config = {}) {
    return apiClient.post(url, formData, {
      ...config,
      headers: {
        'Content-Type': 'multipart/form-data',
        ...config.headers
      }
    })
  }
}
