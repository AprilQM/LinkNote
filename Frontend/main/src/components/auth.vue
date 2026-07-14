<template>
    <div 
        class="auth-overlay" 
        :class="{
            'show-auth': authStore.authState,
            'hide-auth': !authStore.authState
        }"
    >
        <div 
            class="auth-modal" 
            :class="authStore.authClass"
        >
            <button 
                class="close-btn iconfont icon-close" 
                @click="authStore.closeAuth"
            ></button>
            
            <div class="auth-login">
                <span class="title">Login</span>
                <input 
                    type="text" 
                    class="login-username" 
                    placeholder="用户名" 
                    ref="loginUsername" 
                    v-model="authStore.loginUsernameValue" 
                    @keydown.enter="loginPassword.focus()"
                >
                <input 
                    type="password" 
                    class="login-password" 
                    placeholder="密码" 
                    ref="loginPassword" 
                    v-model="authStore.loginPasswordValue" 
                    @keydown.enter="login"
                >
                <span class="to-register">
                    没有账号？
                    <button @click="authStore.toRegister">去注册</button>
                </span>
                <button class="submit-btn" @click="login">
                    <div v-show="authStore.isLogin" class="spinner-border text-light" role="status"></div>
                    {{ authStore.isLogin ? "" : "登 录" }}
                </button>
            </div>
            
            <div class="auth-register">
                <span class="title">Register</span>
                <div :class="authStore.registerStep === 1 ? 'register-step-show' : 'register-step-hide'">
                    <input 
                        type="email" 
                        class="register-email" 
                        placeholder="邮箱" 
                        ref="registerEmail" 
                        v-model="authStore.registerEmailValue" 
                        @keydown.enter="registerUsername.focus()"
                    >
                    <input 
                        type="text" 
                        class="register-username" 
                        placeholder="用户名" 
                        ref="registerUsername" 
                        v-model="authStore.registerUsernameValue" 
                        @keydown.enter="registerPassword.focus()"
                    >
                    <input 
                        type="password" 
                        class="register-password" 
                        placeholder="密码" 
                        ref="registerPassword" 
                        v-model="authStore.registerPasswordValue" 
                        @keydown.enter="registerConfirmPassword.focus()"
                    >
                    <input 
                        type="password" 
                        class="register-password" 
                        placeholder="确认密码" 
                        ref="registerConfirmPassword" 
                        v-model="authStore.registerConfirmPasswordValue" 
                        @keydown.enter="register"
                    >
                    <a href="/smart_school_register" class="go-to-smart_school_register" target="_blank">智慧食堂注册</a>
                    <button class="submit-btn" @click="register">
                        <div v-show="authStore.isRegister" class="spinner-border text-light" role="status"></div>
                        {{ authStore.isRegister ? "" : "注 册" }}
                    </button>
                </div>
                <div :class="authStore.registerStep === 2 ? 'register-step-show' : 'register-step-hide'">
                    <img src="@/assets/image/auth/right.svg">
                    <span class="register-step-2-light">邮件已发送至邮箱，注意查收验证。</span>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref } from 'vue'
// 图标
import { loadIconFont } from "@/utils/iconManager"
import "@/assets/icon/auth/iconfont.css"
loadIconFont('auth', '/src/assets/icon/auth/iconfont.css')
import { useTip } from "@/stores/useTipStore"
import { useAuth } from '@/stores/useAuthStore'
import { useUser } from '@/stores/useUserStore'
import { useUrlUtil } from "@/utils/urlUtil"
import { useRsaUtil } from "@/utils/rsaUtil"
import { useRandomUtil } from "@/utils/randomUtil"
import { useRouter, useRoute } from 'vue-router'

function rotr(x, n) {
    return (x >>> n) | (x << (32 - n)) >>> 0;
}

const route = useRoute()
const router = useRouter()
const { jumpToPage, apiAjax } = useUrlUtil(route, router)
const authStore = useAuth()
const tipStore = useTip()
const user = useUser()

const { createRandomString } = useRandomUtil()

const loginUsername = ref(null)
const loginPassword = ref(null)
const registerEmail = ref(null)
const registerUsername = ref(null)
const registerPassword = ref(null)
const registerConfirmPassword = ref(null)

const { encryptWithPublicKey } = useRsaUtil()

function errorShake(el) {
    el.value.classList.add("error-shake")
    setTimeout(() => {
        el.value.classList.remove("error-shake")
    }, 300);
}

function base64Encode(str) {
    const bytes = new TextEncoder().encode(str);
    let binary = '';
    bytes.forEach(b => binary += String.fromCharCode(b));
    return btoa(binary);
}



function login() { 
    authStore.isLogin = true
    if (authStore.loginUsernameValue === "") {
        errorShake(loginUsername)
        authStore.isLogin = false
        tipStore.addTip("error", "用户名不能为空")
        return
    }
    if (authStore.loginPasswordValue === "") {
        errorShake(loginPassword)
        tipStore.addTip("error", "密码不能为空")
        authStore.isLogin = false
        return
    }

    const identification = createRandomString(32) 
    apiAjax(
        "GET",
        `/api/encrypt/public_key`,
        {
            identification
        },
        function (public_key_res) {
            if (public_key_res.message === "success") {

                let public_key = public_key_res.data
                encryptWithPublicKey(base64Encode(authStore.loginPasswordValue), public_key)
                    .then(function (encrypted_password) { 
                        apiAjax(
                            "POST",
                            "/api/auth/login",
                            {
                                username: authStore.loginUsernameValue,
                                identification: identification,
                                password: encrypted_password
                            },
                            function (res) {
                                authStore.isLogin = false
                                user.login(
                                    res.data.id,
                                    res.data.username,
                                    res.data.register_type,
                                    res.data.register_value,
                                    res.data.can_check_in,
                                    res.data.experience,
                                    res.data.slogan,
                                    res.data.is_admin,
                                    res.data.is_ban,
                                    res.data.is_system,
                                    res.data.avatar,
                                    res.data.background,
                                    res.data.token,
                                    res.data.notification_settings,
                                    res.data.message_count
                                )
                                tipStore.addTip("success", "登录成功")
                                authStore.closeAuth()
                            },
                            function (err) {
                                const detail = err.response?.data?.detail
                                if (detail === "未知用户") {
                                    errorShake(loginUsername)
                                } else if (detail === "用户名或密码错误") {
                                    errorShake(loginUsername)
                                    errorShake(loginPassword)
                                }
                                tipStore.addTip("error", detail)
                                authStore.isLogin = false
                            },
                            true
                        )
                    })
            }
        },
        function (err) {
            tipStore.addTip("error", err.response?.data?.detail)
            authStore.isLogin = false
        }
    )
    
}

let VerifyStatusTimer;
function register() { 
    authStore.isRegister = true
    if (authStore.registerEmailValue === "") {
        errorShake(registerEmail)
        tipStore.addTip("error", "邮箱不能为空")
        authStore.isRegister = false
        return
    }
    if (authStore.registerUsernameValue === "") {
        errorShake(registerUsername)
        tipStore.addTip("error", "用户名不能为空")
        authStore.isRegister = false
        return
    }
    if (authStore.registerPasswordValue === "") {
        errorShake(registerPassword)
        tipStore.addTip("error", "密码不能为空")
        authStore.isRegister = false
        return
    }
    if (authStore.registerPasswordValue !== authStore.registerConfirmPasswordValue) { 
        errorShake(registerPassword)
        errorShake(registerConfirmPassword)
        tipStore.addTip("error", "两次输入的密码不一致")
        authStore.isRegister = false
        return
    }

    const identification = createRandomString(32)
    apiAjax(
        "GET",
        "/api/encrypt/public_key",
        {
            identification
        },
        function (public_key_res) {
            if (public_key_res.message === "success") {

                let public_key = public_key_res.data
                encryptWithPublicKey(base64Encode(authStore.registerPasswordValue), public_key)
                    .then(function (encrypted_password) { 
                        apiAjax(
                            "POST",
                            "/api/auth/email/register",
                            {
                                email: authStore.registerEmailValue,
                                username: authStore.registerUsernameValue,
                                identification: identification,
                                password: encrypted_password
                            },
                            function (res) {
                                authStore.isRegister = false
                                authStore.registerStep = 2
                            },
                            function (err) {
                                const detail = err.response?.data?.detail
                                if (detail === "用户已存在") {
                                    errorShake(registerUsername)
                                } else if (detail === "邮箱已存在") {
                                    errorShake(registerEmail)
                                } else if (detail === "密码长度不能小于6") {
                                    errorShake(registerPassword)
                                } else if (detail === "用户名长度不能大于15") {
                                    errorShake(registerPassword)
                                } else if (detail === "用户名长度不能小于4") {
                                    errorShake(registerUsername)
                                }
                                tipStore.addTip("error", detail)
                                clearInterval(VerifyStatusTimer)
                                authStore.isRegister = false
                            },
                            true
                        )
                    })
            }
        },
        function (err) {
            console.log(err);
            
            tipStore.addTip("error", err.response?.data?.detail)
            clearInterval(VerifyStatusTimer)
            authStore.isRegister = false
        },
        true
    )


    VerifyStatusTimer = setInterval(() => {
        apiAjax(
            "GET",
            "/api/auth/email/verify_state",
            { email: authStore.registerEmailValue  },
            function (res) {
                if (res.message === "verified") {
                    clearInterval(VerifyStatusTimer)
                    authStore.loginUsernameValue = authStore.registerUsernameValue
                    authStore.authClass = "login"
                }
                if (authStore.authClass !== "register" || !authStore.authState) {
                    clearInterval(VerifyStatusTimer)
                }
            },
            function (err) {
                authStore.toLogin()
                clearInterval(VerifyStatusTimer)
                authStore.authClass
            },
            true
            
        )
    }, 3000)
}


</script>

<style scoped>
.auth-overlay {
    position: fixed;
    width: 100vw;
    height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(0, 0, 0, 0.4);
    backdrop-filter: blur(4px);
    top: 0;
    left: 0;
    transition: 0.3s ease opacity;
    z-index: 900;
}
.show-auth {
    opacity: 1;
    visibility: visible;
}
.hide-auth {
    opacity: 0;
    visibility: hidden;
}

.auth-modal {
    width: 360px;
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 0 4px #e4e4e4;
    position: relative;
    transition: 0.3s ease all;
    display: flex;
    align-items: center;
    overflow: hidden;
}
.login{
    height: 440px;
}
.register{
    height: 496px;
}
.show-auth .auth-modal {
    transform: translateY(0);
}
.hide-auth .auth-modal {
    transform: translateY(16px);
}
@media screen and (max-width: 768px) {
    .auth-modal {
        width: 100%;
        height: 100%;
        border-radius: 0;
    }
}

.close-btn {
    position: absolute;
    top: 12px;
    right: 12px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_3);
    transition: 0.3s ease color, transform;
    z-index: 800;
}
.close-btn:hover {
    color: var(--primary-grey_1);
    transform: scale(1.02);
}
</style>

<!-- 内容 -->
<style scoped>
.auth-login,
.auth-register { 
    width: 100%;
    height: 100%;
    position: absolute;
    transition: 0.3s all ease;
    display: flex;
    align-items: center;
    flex-direction: column;
}
.login .auth-login,
.register .auth-register {
    opacity: 1;
    visibility: visible;
}
.login .auth-register,
.no-state .auth-register {
    transform: translateX(100%);
}
.register .auth-login {
    transform: translateX(-100%);
}
.no-state .auth-register,
.no-state .auth-login {
    opacity: 0;
    visibility: hidden;
}

.title {
    margin-top: 64px;
    font-size: 28px;
    font-weight: 600;
    margin-bottom: 24px;
    z-index: 900;
}
input {
    width: 80%;
    font-size: 16px;
    margin-top: 24px;
    border: none;
    outline: none;
    background-color: var(--primary-grey_6);
    padding: 8px 16px;
    border-radius: 8px;
    transition: 0.3s all ease;
    border: 1px solid;
    border-color: #fff;
}
input:focus {
    background-color: var(--primary-grey_5);
}
.to-register {
    margin-top: 32px;
}
.to-register button {
    color: var(--primary-grey_2);
    background-color: transparent;
    border: none;
    transition: 0.3s all ease;
}
.to-register button:hover {
    color: var(--primary-blue_3);
    text-decoration: underline;
}
.submit-btn {
    margin-top: 16px;
    width: 80%;
    height: 48px;
    border-radius: 8px;
    border: none;
    background-color: var(--primary-blue_3);
    color: #fff;
    transition: 0.3s all ease;
    display: flex;
    align-items: center;
    justify-content: center;
}
.submit-btn:hover {
    background-color: var(--primary-blue_2);
}
.auth-register > div {
    margin-top: 40px;
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    flex-direction: column;
    justify-content: center;
    transition: 0.3s all ease;
    position: absolute;
}
.register-step-show {
    opacity: 1;
    visibility: visible;
    transform: scale(1);
}
.register-step-hide {
    opacity: 0;
    visibility: hidden;
    transform: scale(0.9) translateY(8px);
}
.register-step-2-light {
    color: var(--primary-grey_2);
    margin-top: 32px;
}
.error-shake {
    animation: error-shake 0.3s ease;
    border-color: #f56a6a;
}
@keyframes error-shake {
    0% { transform: translateX(0); }
    25% { transform: translateX(-2px); }
    50% { transform: translateX(2px); }
    75% { transform: translateX(-2px); }
    100% { transform: translateX(0); }
}
.go-to-smart_school_register{
    margin-top: 16px;
    color: var(--primary-grey_2);
    text-decoration: none;
    transition: 0.3s all ease;
}
.go-to-smart_school_register:hover{
    color: var(--primary-blue_3);
    text-decoration: underline;
}
</style>