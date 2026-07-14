// @/utils/rsaUtil.js
import forge from 'node-forge'

export function useRsaUtil() { 
    const encryptWithPublicKey = (plaintext, publicKeyPem) => {
        return new Promise((resolve, reject) => {
            try {
                // 1. 清理公钥（保持换行符）
                const cleanKey = publicKeyPem.trim()
                console.log('🔑 公钥前100字符:', cleanKey.substring(0, 100))
                
                // 2. 使用 forge 解析公钥
                const publicKey = forge.pki.publicKeyFromPem(cleanKey)
                
                // 3. 关键：使用 RSA-OAEP with SHA256（与后端完全匹配）
                // 注意：这里必须使用 'RSA-OAEP'，而不是 'RSAES-PKCS1-V1_5'
                const encrypted = publicKey.encrypt(plaintext, 'RSA-OAEP', {
                    md: forge.md.sha256.create(),      // SHA-256 哈希算法
                    mgf1: {                            // MGF1 掩码生成函数
                        md: forge.md.sha256.create()   // 同样使用 SHA-256
                    }
                })
                
                // 4. 转换为 Base64
                const encryptedBase64 = forge.util.encode64(encrypted)
                
                // 5. 验证 Base64 格式
                try {
                    forge.util.decode64(encryptedBase64)
                    console.log('✓ Base64 格式验证通过')
                } catch (e) {
                    console.warn('Base64 格式可能有问题:', e.message)
                }
                
                resolve(encryptedBase64)
                
            } catch (error) {
                reject(new Error(`加密失败: ${error.message}`))
            }
        })
    }

    return {
        encryptWithPublicKey
    }
}