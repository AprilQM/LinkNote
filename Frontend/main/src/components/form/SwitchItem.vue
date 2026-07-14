<template>
  <div class="switch-item">
    <label v-if="label" class="switch-label" :for="switchId">
      {{ label }}
      <span v-if="required" class="required-mark">*</span>
    </label>
    <div class="switch-wrapper">
      <div
        :id="switchId"
        class="switch"
        :class="{
          'switch-checked': modelValue,
          'switch-disabled': disabled
        }"
        @click="handleToggle"
      >
        <div class="switch-handle"></div>
      </div>
      <span v-if="description" class="switch-description">{{ description }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  label: {
    type: String,
    default: ''
  },
  description: {
    type: String,
    default: ''
  },
  disabled: {
    type: Boolean,
    default: false
  },
  required: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue'])

const switchId = computed(() => `switch-${Math.random().toString(36).substr(2, 9)}`)

const handleToggle = () => {
  if (!props.disabled) {
    emit('update:modelValue', !props.modelValue)
  }
}
</script>

<style scoped>
.switch-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.switch-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--primary-grey_1);
}

.required-mark {
  color: #ff4d4f;
  margin-left: 2px;
}

.switch-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
}

.switch {
  position: relative;
  width: 44px;
  height: 24px;
  background-color: var(--primary-grey_4);
  border-radius: 12px;
  cursor: pointer;
  transition: background-color 0.3s ease;
  flex-shrink: 0;
}

.switch:hover {
  background-color: var(--primary-grey_3);
}

.switch-checked {
  background-color: var(--primary-blue_1);
}

.switch-checked:hover {
  background-color: var(--primary-blue_2);
}

.switch-disabled {
  background-color: var(--primary-grey_5);
  cursor: not-allowed;
  opacity: 0.6;
}

.switch-handle {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 20px;
  height: 20px;
  background-color: #fff;
  border-radius: 50%;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.switch-checked .switch-handle {
  transform: translateX(20px);
}

.switch-disabled .switch-handle {
  background-color: var(--primary-grey_6);
}

.switch-description {
  font-size: 13px;
  color: var(--primary-grey_2);
}

@media screen and (max-width: 768px) {
  .switch-label {
    font-size: 13px;
  }

  .switch-description {
    font-size: 12px;
  }

  .switch {
    width: 40px;
    height: 22px;
  }

  .switch-handle {
    width: 18px;
    height: 18px;
  }

  .switch-checked .switch-handle {
    transform: translateX(18px);
  }
}
</style>