import { useUser } from '@/stores/useUserStore'
import api from './api'

export function useUrlUtil(route, router) {
  // 通用请求函数
  const apiAjax = (method, url, data, successCallback, errorCallback, intercept401 = false) => {
    // 构建请求配置
    const config = {
      method: method.toUpperCase(),
      url,
      data: method.toUpperCase() === 'GET' ? undefined : data,
      params: method.toUpperCase() === 'GET' ? data : undefined
    }

    // 使用统一的api客户端
    api.request(config)
      .then(response => {
        if (successCallback) successCallback(response)
      })
      .catch(error => {
        // 401处理
        if (error.response?.status === 401 && !intercept401) {
          alert("token已过期，请返回重新登陆")
          return
        }
        if (errorCallback) errorCallback(error)
      })
  }

  // 文件上传函数
  const fileAjax = (
    file,
    additionalData = {},
    successCallback,
    errorCallback,
    progressCallback = null
  ) => {
    const formData = new FormData()
    formData.append('file', file)

    for (const [key, value] of Object.entries(additionalData)) {
      formData.append(key, value)
    }

    // 先检查文件哈希
    api.get('/file/hash', { file_hash: additionalData.file_hash })
      .then(response => {
        if (response.message === 'success') {
          // 文件已存在，直接返回成功
          if (successCallback) successCallback(response)
          return
        } else if (response.message === 'exist') {
          // 文件不存在，上传文件
          const uploadConfig = {
            onUploadProgress: progressCallback
          }
          api.upload('/file/upload', formData, uploadConfig)
            .then(response => {
              if (successCallback) successCallback(response)
            })
            .catch(error => {
              if (error.response?.status === 401) {
                alert("token已过期，请返回重新登陆")
                return
              }
              if (errorCallback) errorCallback(error)
            })
        }
      })
      .catch(error => {
        if (error.response?.status === 401) {
          alert("token已过期，请返回重新登陆")
          return
        }
        if (errorCallback) errorCallback(error)
      })
  }

  return {
    apiAjax,
    fileAjax
  }
}
