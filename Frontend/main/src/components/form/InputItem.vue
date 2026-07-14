<template>
  <div class="input-item">
    <label v-if="label" class="input-label" :for="inputId">
      {{ label }}
      <span v-if="required" class="required-mark">*</span>
    </label>
    <div class="input-wrapper" :class="{ 'input-wrapper-disabled': disabled }">
      <div v-if="prefix" class="input-prefix">{{ prefix }}</div>
      <input
        :id="inputId"
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :maxlength="maxlength"
        :readonly="readonly"
        :class="{ 'input-error': error }"
        @input="handleInput"
        @blur="handleBlur"
        @focus="handleFocus"
        class="input-field"
      />
      <div v-if="suffix" class="input-suffix">{{ suffix }}</div>
      <div v-if="clearable && modelValue && !disabled && !readonly" class="input-clear" @click="handleClear">
        <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
          <path d="M7 13C10.3137 13 13 10.3137 13 7C13 3.68629 10.3137 1 7 1C3.68629 1 1 3.68629 1 7C1 10.3137 3.68629 13 7 13Z" stroke="#c9c9c9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M5 5L9 9M9 5L5 9" stroke="#c9c9c9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </div>
    </div>
    <div v-if="error" class="input-error-text">{{ error }}</div>
    <div v-else-if="hint && !error" class="input-hint">{{ hint }}</div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  modelValue: {
    type: [String, Number],
    default: ''
  },
  type: {
    type: String,
    default: 'text'
  },
  label: {
    type: String,
    default: ''
  },
  placeholder: {
    type: String,
    default: ''
  },
  prefix: {
    type: String,
    default: ''
  },
  suffix: {
    type: String,
    default: ''
  },
  disabled: {
    type: Boolean,
    default: false
  },
  readonly: {
    type: Boolean,
    default: false
  },
  required: {
    type: Boolean,
    default: false
  },
  maxlength: {
    type: Number,
    default: null
  },
  clearable: {
    type: Boolean,
    default: false
  },
  error: {
    type: String,
    default: ''
  },
  hint: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue', 'blur', 'focus'])

const inputId = computed(() => `input-${Math.random().toString(36).substr(2, 9)}`)

const handleInput = (event) => {
  emit('update:modelValue', event.target.value)
}

const handleBlur = (event) => {
  emit('blur', event)
}

const handleFocus = (event) => {
  emit('focus', event)
}

const handleClear = () => {
  emit('update:modelValue', '')
}
</script>

<style scoped>
.input-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.input-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--primary-grey_1);
}

.required-mark {
  color: #ff4d4f;
  margin-left: 2px;
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  border: 1px solid var(--primary-grey_4);
  border-radius: 8px;
  transition: all 0.2s ease;
  background-color: #fff;
}

.input-wrapper:hover {
  border-color: var(--primary-blue_3);
}

.input-wrapper:focus-within {
  border-color: var(--primary-blue_1);
  box-shadow: 0 0 0 3px var(--primary-blue_7);
}

.input-wrapper-disabled {
  background-color: var(--primary-grey_6);
  cursor: not-allowed;
}

.input-wrapper-disabled:hover {
  border-color: var(--primary-grey_4);
}

.input-wrapper-disabled:focus-within {
  box-shadow: none;
}

.input-prefix,
.input-suffix {
  padding: 0 12px;
  font-size: 14px;
  color: var(--primary-grey_2);
  flex-shrink: 0;
}

.input-field {
  flex: 1;
  padding: 12px 12px;
  font-size: 14px;
  color: var(--primary-grey_1);
  border: none;
  outline: none;
  background: transparent;
  min-width: 0;
}

.input-field:disabled {
  cursor: not-allowed;
}

.input-field::placeholder {
  color: var(--primary-grey_3);
}

.input-error {
  border-color: #ff4d4f;
}

.input-wrapper:focus-within.input-error {
  box-shadow: 0 0 0 3px rgba(255, 77, 79, 0.1);
}

.input-clear {
  padding: 8px;
  cursor: pointer;
  color: var(--primary-grey_3);
  transition: color 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.input-clear:hover {
  color: var(--primary-grey_1);
}

.input-error-text {
  font-size: 12px;
  color: #ff4d4f;
  margin-top: 2px;
}

.input-hint {
  font-size: 12px;
  color: var(--primary-grey_2);
  margin-top: 2px;
}

@media screen and (max-width: 768px) {
  .input-label {
    font-size: 13px;
  }

  .input-field {
    padding: 10px 10px;
    font-size: 13px;
  }

  .input-prefix,
  .input-suffix {
    padding: 0 10px;
    font-size: 13px;
  }
}
</style>