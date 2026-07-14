import { useUser } from '@/stores/useUserStore'
import { useJump } from '@/stores/useJumpStore'
import axios from 'axios'
import { method } from 'lodash'

export function useUrlUtil(route, router) {
    const jumpToPage = async (page) => {
        const jumpStore = useJump()
        
        const targetPath = router.resolve(page).path
        
        // 如果目标路径与当前路径相同
        if (targetPath === route.path) {
            // 触发重载
            jumpStore.triggerReload()
            return
        }

        for (const task of [...jumpStore.beforeJumpTask]) {
            const result = await Promise.resolve(task())
            if (!result) return 
        }

        jumpStore.beforeJumpTask = []
        router.push(page)
    }

    const apiAjax = (method, url, data, successCallback, errorCallback, intercept401 = false) => {
        
        const user = useUser()
        
        const config = {
            method: method.toUpperCase(),
            url,
            headers: {
                'Authorization': `Bearer ${user.token}`
            }
        }

        if (method.toUpperCase() === 'GET') {
            const params = new URLSearchParams(data).toString()
            config.url = `${url}?${params}`
        } else {
            config.data = data
        }

        axios(config)
            .then(response => successCallback(response.data))
            .catch(error => {
                if (error.response?.status === 401 && !intercept401) {
                    user.logout()
                    return
                }
                errorCallback(error)
            })
    }

    const fileAjax = (
        file,
        additionalData = {},
        successCallback,
        errorCallback,
        progressCallback = null
    ) => {
        const user = useUser()

        const formData = new FormData()
        formData.append('file', file)

        for (const [key, value] of Object.entries(additionalData)) {
            formData.append(key, value)
        }
        
        const hashConfig = {
            method: 'GET',
            url: '/api/file/hash?file_hash=' + additionalData.file_hash,
            data: {},
            headers: {
                'Authorization': `Bearer ${user.token}`
            }
        }


        const fileConfig = {
            method: 'POST',
            url: '/api/file/upload',
            data: formData,
            headers: {
                'Authorization': `Bearer ${user.token}`,
                'Content-Type': 'multipart/form-data'
            },
            onUploadProgress: progressCallback
        }

        axios(hashConfig)
            .then(response => {
                if (response.data.message === 'success') {
                    successCallback(response.data)
                    return
                } else if (response.data.message === 'exist') {
                    axios(fileConfig)
                        .then(response => successCallback(response.data))
                        .catch(error => {
                            if (error.response?.status === 401) {
                                user.logout()
                                return
                            }
                            errorCallback(error)
                        })
                }
            })
            .catch(error => {
                if (error.response?.status === 401) {
                    user.logout()
                    return
                }
                errorCallback(error)
            })
    }

    return {
        jumpToPage,
        apiAjax,
        fileAjax
    }
}