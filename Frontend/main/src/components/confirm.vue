<template>
    <Teleport to="body">
        <div
            v-show="visible"
            class="confirm-overlay"
            @click.self="handleNo"
        >
        <div class="confirm-dialog">
            <div class="confirm-header">
                <h3 class="confirm-title">{{ title || '提示' }}</h3>
            </div>
            <div class="confirm-body">
                <p class="confirm-content">{{ content }}</p>
            </div>
            <div class="confirm-footer">
                <button
                    type="button"
                    class="button button-cancel"
                    @click="handleNo"
                >
                    取消
                </button>
                <button
                    type="button"
                    class="button button-confirm"
                    @click="handleYes"
                >
                    确定
                </button>
            </div>
        </div>
        </div>
    </Teleport>
</template>

<script setup>
const props = defineProps({
    title: {
        type: String,
        default: '提示'
    },
    content: {
        type: String,
        required: true
    },
    visible: {
        type: Boolean,
        default: false
    },
    yesCallback: {
        type: Function,
        default: null
    },
    noCallback: {
        type: Function,
        default: null
    }
})

const emit = defineEmits(['update:visible'])

const handleYes = () => {
    if (typeof props.yesCallback === 'function') {
        props.yesCallback()
    }
    emit('update:visible', false)
}

const handleNo = () => {
    if (typeof props.noCallback === 'function') {
        props.noCallback()
    }
    emit('update:visible', false)
}
</script>

<style scoped>

.confirm-overlay {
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


.confirm-dialog {
    background: var(--primary-grey_7);
    border-radius: 12px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
    width: 90%;
    max-width: 420px;
    padding: 24px;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}


@media screen and (max-width: 768px) {
    .confirm-dialog{
        transform: scale(0.8);
    }
}

.confirm-title {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
    color: var(--primary-grey_1);
}

.confirm-content {
    margin: 16px 0;
    color: var(--primary-grey_2);
    line-height: 1.5;
    font-size: 15px;
}

.confirm-footer {
    display: flex;
    gap: 12px;
    justify-content: center;
    margin-top: 20px;
    width: 50%;
    float: right;
}

.button {
    flex: 1;
    padding: 10px;
    border: none;
    border-radius: 6px;
    font-size: 15px;
    font-weight: 500;
    cursor: pointer;
    transition: background-color 0.2s;
}

.button-cancel {
    background: var(--primary-grey_5);
    color: var(--primary-grey_2);
}

.button-cancel:hover {
    background: #d9d9d9;
}

.button-confirm {
    background: var(--primary-blue_1);
    color: white;
}

.button-confirm:hover {
    background: var(--primary-blue_2);
}
</style>