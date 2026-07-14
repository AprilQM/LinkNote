<template>
    <Teleport to="body">
        <div v-show="visible" class="progress-overlay">
        <div class="progress-dialog">
            <div class="progress-header">
            <h3 class="progress-title">{{ title || '任务进行中' }}</h3>
            </div>
            <div class="progress-body">
            <p v-if="stageTitle" class="progress-stage">{{ stageTitle }}</p>
            <div class="progress-bar-container">
                <div
                class="progress-bar-fill"
                :style="{ width: percent + '%' }"
                ></div>
            </div>
            <div class="progress-percent">{{ Math.round(percent) }}%</div>
            </div>
        </div>
        </div>
    </Teleport>
</template>

<script setup>
const props = defineProps({
    visible: {
        type: Boolean,
        required: true
    },
    percent: {
        type: Number,
        default: 0,
        validator: (value) => value >= 0 && value <= 100
    },
    title: {
        type: String,
        default: '任务进行中'
    },
    stageTitle: {
        type: String,
        default: ''
    }
})
</script>

<style scoped>
.progress-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    background: rgba(0, 0, 0, 0.4);
    backdrop-filter: blur(4px);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.progress-dialog {
    background: var(--primary-grey_7);
    border-radius: 12px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
    width: 90%;
    max-width: 420px;
    padding: 24px;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}


@media screen and (max-width: 768px) {
    .progress-dialog {
        transform: scale(0.8);
    }
}

.progress-title {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
    color: var(--primary-grey_1);
    width: 100%;
}

.progress-body {
    margin-top: 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    width: 100%;
    justify-content: flex-start;
}

.progress-stage {
    margin: 0 0 24px 0;
    color: var(--primary-grey_2);
    font-size: 15px;
    line-height: 1.5;
    width: 100%;
}

.progress-bar-container {
    width: 100%;
    height: 12px;
    background-color: var(--primary-grey_5);
    border-radius: 6px;
    overflow: hidden;
    position: relative;
}

.progress-bar-fill {
    height: 100%;
    background: var(--primary-blue_1);
    border-radius: 6px;
    transition: width 0.3s ease;
}

.progress-percent {
    margin-top: 8px;
    font-size: 14px;
    color: var(--primary-grey_2);
    font-weight: 500;
}
</style>