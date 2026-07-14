import { defineStore } from "pinia"

export const useAuth = defineStore("auth", {
    state: () => ({
        authState: false,
        authClass: "no-state",
        registerStep: 1,
        loginUsernameValue: "",
        loginPasswordValue: "",
        registerEmailValue: "",
        registerUsernameValue: "",
        registerPasswordValue: "",
        registerConfirmPasswordValue: "",
        isLogin: false,
        isRegister: false
    }),
    getters: {

    },
    actions: {
        closeAuth() {
            if (this.authClass == "register") {
                this.toLogin()
            } else {
                this.authState = false
                this.authClass = "no-state"
            }
            this.registerStep = 1
            this.loginUsernameValue = ""
            this.loginPasswordValue = ""
            this.registerEmailValue = ""
            this.registerUsernameValue = ""
            this.registerPasswordValue = "",
            this.registerConfirmPasswordValue = ""
            this.isLogin = false
            this.isRegister = false
        },
        showAuth() {
            this.toLogin()
            this.authState = true
        },
        toRegister() {
            this.authClass = "register"
        },
        toLogin() {
            this.authClass = "login"
        },

    }
})