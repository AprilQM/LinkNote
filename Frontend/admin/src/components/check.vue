<template>
    <transition name="fade">
        <div class="modal-overlay" v-if="modelValue" @click="handleOverlayClick">
            <div class="modal-content" @click.stop>
                <div class="modal-header">
                    <h3 class="modal-title">{{ title }}</h3>
                    <button class="close-btn" @click="cancel">×</button>
                </div>
                <div class="modal-body">
                    <p class="modal-message">{{ message }}</p>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-cancel" @click="cancel">{{ cancelText }}</button>
                    <button class="btn btn-confirm" @click="confirm">{{ confirmText }}</button>
                </div>
            </div>
        </div>
    </transition>
</template>

<script setup>
import { defineProps, defineEmits } from 'vue';

const props = defineProps({
    modelValue: {
        type: Boolean,
        required: true
    },
    title: {
        type: String,
        default: '提示'
    },
    message: {
        type: String,
        required: true
    },
    confirmText: {
        type: String,
        default: '确定'
    },
    cancelText: {
        type: String,
        default: '取消'
    },
    closeOnOverlayClick: {
        type: Boolean,
        default: true
    }
});

const emit = defineEmits(['update:modelValue', 'confirm', 'cancel']);

const confirm = () => {
    emit('confirm');
    emit('update:modelValue', false);
};

const cancel = () => {
    emit('cancel');
    emit('update:modelValue', false);
};

const handleOverlayClick = () => {
    if (props.closeOnOverlayClick) {
        cancel();
    }
};
</script>

<style scoped>
.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background-color: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 2000;
    backdrop-filter: blur(1px);
}

.modal-content {
    background-color: white;
    border-radius: 8px;
    width: 90%;
    max-width: 400px;
    box-shadow: 0 5px 20px rgba(0, 0, 0, 0.15);
    overflow: hidden;
    animation: modal-appear 0.2s ease-out;
}

@keyframes modal-appear {
    from {
        opacity: 0;
        transform: scale(0.95) translateY(10px);
    }
    to {
        opacity: 1;
        transform: scale(1) translateY(0);
    }
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 18px 24px 0 24px;
}

.modal-title {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
    color: var(--primary-blue_1);
}

.close-btn {
    background: none;
    border: none;
    font-size: 22px;
    cursor: pointer;
    color: var(--primary-grey_3);
    line-height: 1;
    padding: 0;
    width: 28px;
    height: 28px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 4px;
    transition: background-color 0.2s;
}

.close-btn:hover {
    background-color: var(--primary-grey_6);
    color: var(--primary-grey_1);
}

.modal-body {
    padding: 18px 24px;
}

.modal-message {
    margin: 0;
    font-size: 16px;
    line-height: 1.5;
    color: var(--primary-grey_1);
}

.modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding: 16px 24px 18px 24px;
    border-top: 1px solid var(--primary-grey_6);
}

.btn {
    padding: 10px 20px;
    border-radius: 6px;
    font-size: 14px;
    cursor: pointer;
    border: none;
    transition: background-color 0.3s, transform 0.1s;
    min-width: 80px;
}

.btn:active {
    transform: scale(0.98);
}

.btn-cancel {
    background-color: var(--primary-grey_5);
    color: var(--primary-grey_1);
}

.btn-cancel:hover {
    background-color: var(--primary-grey_4);
}

.btn-confirm {
    background-color: var(--primary-blue_2);
    color: white;
}

.btn-confirm:hover {
    background-color: var(--primary-blue_1);
}

.fade-enter-active,
.fade-leave-active {
    transition: opacity 0.2s;
}

.fade-enter-from,
.fade-leave-to {
    opacity: 0;
}
</style>
