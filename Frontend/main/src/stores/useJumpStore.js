import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useJump = defineStore('jump', {
    state: () => ({
        beforeJumpTask: [],
        reloadKey: 0  // 添加重载key
    }),
    actions: {
        addJumpTask(task) {
            this.beforeJumpTask.push(task)
        },
        // 添加重载方法
        triggerReload() {
            this.reloadKey += 1
        }
    },
})