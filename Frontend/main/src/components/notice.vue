<template>
    <div class="notification-container">
        <div 
            v-for="(item, index) in displayTaskList" 
            :class="['item-box', item.type, { 
                'deleting': deletingIds.has(item.id),
                'click-animation': clickAnimatingIds.has(item.id)
            }]" 
            :ref="el => setItemRef(el, index)"
            :style="{ bottom: getItemPosition(index) }"
            :key="item.id"
            @click="clickItem(item.id, item.command)"
        >
            <button @click.stop="deleteTask(item.id)">忽略</button>
            <p>{{ item.text }}</p>
        </div>
    </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useNotice } from "@/stores/useNoticeStore"

const notice = useNotice();

// 响应式数据
const itemBoxes = ref([]);
const deletingIds = ref(new Set()); // 正在删除的ID集合
const enteringIds = ref(new Set()); // 正在进入动画的ID集合
const clickAnimatingIds = ref(new Set()); // 正在点击动画的ID集合

// 计算属性
const displayTaskList = computed(() => {
    const tempDisplayTaskList = notice.taskList.slice(0, 3);
    
    tempDisplayTaskList.forEach((task) => {
        // 只有新任务才设置定时器
        if (!task.displayTimestap) {
            task.displayTimestap = Date.now();
            
            // 添加进入动画
            enteringIds.value.add(task.id);
            
            // 短暂延迟后开始进入动画
            setTimeout(() => {
                enteringIds.value.delete(task.id);
            }, 10);
            
            let timeout = 0;
            if (task.type === "usual") {
                timeout = 10000;
            } else if (task.type === "ignore") {
                timeout = 5000;
            }
            
            if (timeout > 0) {
                setTimeout(() => {
                    deleteTask(task.id);
                }, timeout);
            }
        }
    });

    return tempDisplayTaskList;
});

// 修复类型问题
const setItemRef = (el, index) => {
    // 只处理 DOM 元素，忽略组件实例
    if (el && 'clientHeight' in el) {
        itemBoxes.value[index] = el;
    } else {
        itemBoxes.value[index] = null;
    }
}

const occupyingHeights = computed(() => {
    return itemBoxes.value.map(box => {
        if (!box) return 0;
        return box.clientHeight || 0;
    });
});

const itemPositions = computed(() => {
    const positions = [];
    const gap = 8;
    const length = displayTaskList.value.length;
    
    if (length === 0) return positions;
    
    // 从底部开始计算位置
    let currentBottom = gap;
    for (let i = length - 1; i >= 0; i--) {
        positions[i] = currentBottom;
        // 累加当前元素的高度和间距
        currentBottom += (occupyingHeights.value[i] || 0) + gap;
    }
    
    return positions;
});

// 获取项目位置
const getItemPosition = (index) => {
    const item = displayTaskList.value[index];
    if (!item) return '-250px';
    
    // 如果正在进入动画，使用初始位置
    if (enteringIds.value.has(item.id)) {
        return '-250px';
    }
    
    // 否则使用计算位置
    return `${itemPositions.value[index] || 0}px`;
}

// 工具函数
const getNoticeIdFromElement = (element) => {
    // 通过查找对应的任务来获取 ID
    const index = itemBoxes.value.findIndex(box => box === element);
    if (index !== -1 && displayTaskList.value[index]) {
        return displayTaskList.value[index].id;
    }
    return null;
}

const findTaskIndexById = (id) => {
    return notice.taskList.findIndex(item => item.id === id);
}

// 主要功能函数
function deleteTask(id) {
    // 如果已经在删除中，直接返回
    if (deletingIds.value.has(id)) return;
    
    // 添加到删除集合
    deletingIds.value.add(id);
    
    // 先播放动画 500ms 后从数据中移除
    setTimeout(() => {
        const index = findTaskIndexById(id);
        if (index !== -1) {
            notice.taskList.splice(index, 1);
        }
        // 从删除集合中移除
        deletingIds.value.delete(id);
    }, 500);
}

function clickItem(id, command) {
    if (clickAnimatingIds.value.has(id)) return;

    // 添加点击动画
    clickAnimatingIds.value.add(id);
    
    // 执行命令
    if (command) {
        if (typeof command === 'function') {
            command();
        } else if (command.type === 'open_notifications') {
            // 跳转到聊天界面的通知界面
            // 通过事件总线或全局状态来触发
            window.dispatchEvent(new CustomEvent('open-chat-notifications'));
        } else if (command.type === 'open_chat') {
            // 跳转到聊天界面的指定会话
            window.dispatchEvent(new CustomEvent('open-chat-session', {
                detail: { chatId: command.chatId }
            }));
        }
    }
    
    setTimeout(() => {
        notice.taskList.forEach(item => {
            if (item.id === id) {
                notice.taskList.splice(notice.taskList.indexOf(item), 1);
            }
        });
    }, 500);
}
</script>

<style scoped>
.notification-container {
    --color1: #ccc;
    --color2: #ddd;
    --color3: #2472ef;
}

.item-box {
    width: 320px;
    background-color: #fff;
    box-shadow: 0 0 4px var(--color1);
    border-radius: 0 4px 4px 0;
    position: fixed;
    right: 8px;
    z-index: 1100;
    transition: 0.5s bottom ease; /* 缩短过渡时间与动画一致 */
    max-height: 240px;
    overflow: hidden;
    cursor: pointer;
}

.item-box.deleting {
    animation: delete-animation 0.5s ease forwards;
}

.item-box.click-animation {
    animation: click-animation 0.3s ease forwards;
}

.item-box::before {
    content: "";
    width: 20px;
    height: 20px;
    position: absolute;
    top: 8px;
    left: 8px;
    box-shadow: 0 0 3px var(--color2);
}

.matter::before {
    background-color: #ec4a4a;
}

.matter {
    border-left: 2px solid #ec4a4a;
}

.usual::before {
    background-color: #4077ed;
}

.usual {
    border-left: 2px solid #4077ed;
}

.ignore::before {
    background-color: #767676;
}

.ignore {
    border-left: 2px solid #767676;
}

.item-box button {
    background-color: transparent;
    border: none;
    width: 40px;
    height: 32px;
    margin-left: calc(100% - 40px - 8px);
    padding: 0;
    color: #525252;
    font-size: 13px;
    transition: 0.3s all ease;
}

.item-box button:hover {
    color: var(--color3);
}

.item-box p {
    width: 100%;
    padding: 16px;
    font-size: 14px;
    line-height: 1.5;
    color: #333;
    margin: 0;
    overflow-y: auto;
    max-height: 200px;
}

@keyframes delete-animation {
    0% {
        transform: translateX(0);
        opacity: 1;
    }
    100% {
        transform: translateX(calc(100% + 16px));
        opacity: 0;
    }
}

@keyframes click-animation {
    0% {
        transform: scale(1);
        opacity: 1;
    }
    100% {
        transform: scale(0.9);
        opacity: 0;
    }
}
</style>