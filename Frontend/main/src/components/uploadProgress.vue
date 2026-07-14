<template>
    <div class="upload-progress-container">
        <TransitionGroup name="upload-item" tag="div" class="upload-list">
            <div
                v-for="upload in uploads"
                :key="upload.id"
                class="upload-item"
                :class="{ 'completed': upload.progress === 100, 'failed': upload.failed }"
            >
                <div class="upload-icon">
                    <span v-if="upload.type === 'image'" class="iconfont icon-picture"></span>
                    <span v-else-if="upload.type === 'video'" class="iconfont icon-video"></span>
                    <span v-else class="iconfont icon-file"></span>
                </div>
                <div class="upload-info">
                    <div class="upload-name">{{ upload.name }}</div>
                    <div class="upload-status">
                        <span v-if="upload.failed" class="status-failed">上传失败</span>
                        <span v-else-if="upload.progress === 100" class="status-success">上传完成</span>
                        <span v-else class="status-uploading">上传中 {{ upload.progress }}%</span>
                    </div>
                    <div class="upload-progress-bar">
                        <div class="upload-progress-fill" :style="{ width: upload.progress + '%' }"></div>
                    </div>
                </div>
                <button v-if="upload.failed || upload.progress === 100" class="upload-close-btn" @click="removeUpload(upload.id)">
                    <span class="iconfont icon-close"></span>
                </button>
            </div>
        </TransitionGroup>
    </div>
</template>

<script setup>
import { ref } from 'vue';

// 上传任务列表
const uploads = ref([]);

let uploadIdCounter = 0;

// 添加上传任务
function addUpload(name, type) {
    const id = ++uploadIdCounter;
    uploads.value.push({
        id,
        name,
        type,
        progress: 0,
        failed: false
    });
    return id;
}

// 更新上传进度
function updateProgress(id, progress) {
    const upload = uploads.value.find(u => u.id === id);
    if (upload) {
        upload.progress = progress;

        // 如果上传完成，2秒后自动移除
        if (progress === 100) {
            setTimeout(() => {
                removeUpload(id);
            }, 2000);
        }
    }
}

// 标记上传失败
function markFailed(id) {
    const upload = uploads.value.find(u => u.id === id);
    if (upload) {
        upload.failed = true;

        // 2秒后自动移除
        setTimeout(() => {
            removeUpload(id);
        }, 2000);
    }
}

// 移除上传任务
function removeUpload(id) {
    const index = uploads.value.findIndex(u => u.id === id);
    if (index !== -1) {
        uploads.value.splice(index, 1);
    }
}

// 暴露方法供外部使用
defineExpose({
    addUpload,
    updateProgress,
    markFailed,
    removeUpload
});
</script>

<style scoped>
.upload-progress-container {
    position: fixed;
    bottom: 20px;
    right: 20px;
    z-index: 1000;
    max-width: 400px;
}

.upload-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.upload-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px;
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    min-width: 300px;
    transition: all 0.3s ease;
}

.upload-item.completed {
    border-left: 4px solid var(--primary-green);
}

.upload-item.failed {
    border-left: 4px solid var(--primary-red);
}

.upload-icon {
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    background-color: var(--primary-grey_6);
    border-radius: 8px;
    flex-shrink: 0;
}

.upload-icon .iconfont {
    font-size: 20px;
    color: var(--primary-blue_3);
}

.upload-info {
    flex: 1;
    min-width: 0;
}

.upload-name {
    font-size: 14px;
    font-weight: 500;
    color: var(--primary-grey_1);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    margin-bottom: 4px;
}

.upload-status {
    font-size: 12px;
    margin-bottom: 6px;
}

.status-uploading {
    color: var(--primary-blue_3);
}

.status-success {
    color: var(--primary-green);
}

.status-failed {
    color: var(--primary-red);
}

.upload-progress-bar {
    width: 100%;
    height: 4px;
    background-color: var(--primary-grey_6);
    border-radius: 2px;
    overflow: hidden;
}

.upload-progress-fill {
    height: 100%;
    background-color: var(--primary-blue_3);
    transition: width 0.3s ease;
}

.upload-item.completed .upload-progress-fill {
    background-color: var(--primary-green);
}

.upload-item.failed .upload-progress-fill {
    background-color: var(--primary-red);
}

.upload-close-btn {
    width: 24px;
    height: 24px;
    border: none;
    background-color: transparent;
    color: var(--primary-grey_2);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    transition: all 0.2s ease;
    flex-shrink: 0;
}

.upload-close-btn:hover {
    background-color: var(--primary-grey_6);
    color: var(--primary-grey_1);
}

/* 动画效果 */
.upload-item-enter-active {
    animation: slideIn 0.3s ease-out;
}

.upload-item-leave-active {
    animation: slideOut 0.3s ease-in;
}

@keyframes slideIn {
    from {
        opacity: 0;
        transform: translateX(50px);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

@keyframes slideOut {
    from {
        opacity: 1;
        transform: translateX(0);
    }
    to {
        opacity: 0;
        transform: translateX(50px);
    }
}
</style>