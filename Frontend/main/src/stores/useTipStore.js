import { defineStore } from "pinia"

export const useTip = defineStore("tip", {
    state: () => ({
        state: "error",
        text: "提示",
        isShow: false,
        taskList: [],
        running: false
    }),
    actions: {
        // 递归直到把taskList清空
        showTip() {
            const task = this.taskList.shift()
            if (task) {
                this.running = true
                this.state = task.state
                this.text = task.text
                this.isShow = true
                setTimeout(() => {
                    this.isShow = false
                    setTimeout(() => {
                        this.showTip()
                    }, 500)
                }, 1500 + 500)
            } else {
                this.running = false
            }
        },
        // 添加任务
        addTip(showState, showText) { 
            this.taskList.push(
                {
                    state: showState,
                    text: showText,
                }
            )
            if (!this.running) { 
                this.showTip()
            }
        },
        // 清理所有提示
        clearTip() { 
            this.taskList = []
        }
    },
})