<template>
  <div class="form-component">
    <div v-if="title" class="form-header">
      <h3 class="form-title">{{ title }}</h3>
      <p v-if="description" class="form-description">{{ description }}</p>
    </div>

    <form class="form-content" @submit.prevent="handleSubmit">
      <div class="form-items">
        <div 
          v-for="(field, index) in fields" 
          :key="index"
          class="form-item"
          :class="{ 'form-item-error': errors[field.name] }"
        >
          <label v-if="field.label" class="form-label" :for="field.name">
            {{ field.label }}
            <span v-if="field.required" class="required-mark">*</span>
          </label>

          <div class="form-input-wrapper">
            <input
              v-if="field.type === 'text' || field.type === 'email' || field.type === 'password' || field.type === 'tel' || field.type === 'url'"
              :id="field.name"
              :type="field.type"
              :name="field.name"
              :placeholder="field.placeholder"
              :value="formData[field.name]"
              :disabled="field.disabled"
              :maxlength="field.maxlength"
              @input="handleInput(field.name, $event.target.value)"
              @blur="handleBlur(field.name)"
              class="form-input"
            />

            <textarea
              v-else-if="field.type === 'textarea'"
              :id="field.name"
              :name="field.name"
              :placeholder="field.placeholder"
              :value="formData[field.name]"
              :disabled="field.disabled"
              :rows="field.rows || 4"
              :maxlength="field.maxlength"
              @input="handleInput(field.name, $event.target.value)"
              @blur="handleBlur(field.name)"
              class="form-textarea"
            />

            <SelectItem
              v-else-if="field.type === 'select'"
              :id="field.name"
              :name="field.name"
              :options="field.options"
              :placeholder="field.placeholder"
              :model-value="formData[field.name]"
              :disabled="field.disabled"
              @update:model-value="(val) => handleInput(field.name, val)"
            />

            <SwitchItem
              v-else-if="field.type === 'switch'"
              :model-value="formData[field.name]"
              :disabled="field.disabled"
              @update:model-value="(val) => handleInput(field.name, val)"
            />

            <div v-else-if="field.type === 'radio'" class="form-radio-group">
              <label 
                v-for="option in field.options" 
                :key="option.value"
                class="form-radio-label"
              >
                <input
                  type="radio"
                  :name="field.name"
                  :value="option.value"
                  :checked="formData[field.name] === option.value"
                  :disabled="field.disabled"
                  @change="handleInput(field.name, option.value)"
                  class="form-radio-input"
                />
                <span class="form-radio-text">{{ option.label }}</span>
              </label>
            </div>

            <div v-else-if="field.type === 'checkbox'" class="form-checkbox-group">
              <label 
                v-for="option in field.options" 
                :key="option.value"
                class="form-checkbox-label"
              >
                <input
                  type="checkbox"
                  :name="field.name"
                  :value="option.value"
                  :checked="formData[field.name]?.includes(option.value)"
                  :disabled="field.disabled"
                  @change="handleCheckboxChange(field.name, option.value, $event.target.checked)"
                  class="form-checkbox-input"
                />
                <span class="form-checkbox-text">{{ option.label }}</span>
              </label>
            </div>

            <div v-else-if="field.type === 'file'" class="form-file-wrapper">
              <input
                :id="field.name"
                :name="field.name"
                type="file"
                :accept="field.accept"
                :disabled="field.disabled"
                :multiple="field.multiple"
                @change="handleFileChange(field.name, $event)"
                class="form-file-input"
              />
              <div class="form-file-label">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                  <path d="M12 16V8M12 8L9 11M12 8L15 11" stroke="#c9c9c9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                  <path d="M3 15V18C3 19.1046 3.89543 20 5 20H19C20.1046 20 21 19.1046 21 18V15" stroke="#c9c9c9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <span>{{ field.placeholder || '点击上传文件' }}</span>
              </div>
            </div>
          </div>

          <div v-if="errors[field.name]" class="form-error">
            {{ errors[field.name] }}
          </div>

          <div v-if="field.hint && !errors[field.name]" class="form-hint">
            {{ field.hint }}
          </div>
        </div>
      </div>

      <div v-if="showActions" class="form-actions">
        <button 
          v-if="showCancel"
          type="button"
          class="form-button form-button-cancel"
          @click="handleCancel"
        >
          {{ cancelText }}
        </button>
        <button 
          type="submit"
          class="form-button form-button-submit"
          :disabled="isSubmitting || !isFormValid"
        >
          <span v-if="isSubmitting" class="button-spinner"></span>
          {{ submitText }}
        </button>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import SelectItem from './SelectItem.vue'
import SwitchItem from './SwitchItem.vue'

const props = defineProps({
  title: {
    type: String,
    default: ''
  },
  description: {
    type: String,
    default: ''
  },
  fields: {
    type: Array,
    required: true,
    default: () => []
  },
  initialValues: {
    type: Object,
    default: () => ({})
  },
  submitText: {
    type: String,
    default: '提交'
  },
  cancelText: {
    type: String,
    default: '取消'
  },
  showActions: {
    type: Boolean,
    default: true
  },
  showCancel: {
    type: Boolean,
    default: true
  },
  validateOnBlur: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['submit', 'cancel', 'change'])

const formData = reactive({})
const errors = reactive({})
const isSubmitting = ref(false)

const isFormValid = computed(() => {
  return props.fields.every(field => {
    if (field.required && !formData[field.name]) {
      return false
    }
    return !errors[field.name]
  })
})

const initializeFormData = () => {
  props.fields.forEach(field => {
    if (props.initialValues[field.name] !== undefined) {
      formData[field.name] = props.initialValues[field.name]
    } else {
      switch (field.type) {
        case 'checkbox':
          formData[field.name] = []
          break
        case 'switch':
          formData[field.name] = field.defaultValue || false
          break
        default:
          formData[field.name] = field.defaultValue || ''
      }
    }
  })
}

const validateField = (fieldName) => {
  const field = props.fields.find(f => f.name === fieldName)
  if (!field) return true

  let error = ''

  if (field.required && !formData[fieldName]) {
    error = `${field.label || fieldName}不能为空`
  } else if (field.type === 'email' && formData[fieldName]) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(formData[fieldName])) {
      error = '请输入有效的邮箱地址'
    }
  } else if (field.type === 'tel' && formData[fieldName]) {
    const phoneRegex = /^1[3-9]\d{9}$/
    if (!phoneRegex.test(formData[fieldName])) {
      error = '请输入有效的手机号码'
    }
  } else if (field.minlength && formData[fieldName]?.length < field.minlength) {
    error = `${field.label || fieldName}至少需要${field.minlength}个字符`
  } else if (field.pattern && formData[fieldName]) {
    const regex = new RegExp(field.pattern)
    if (!regex.test(formData[fieldName])) {
      error = field.patternError || `${field.label || fieldName}格式不正确`
    }
  }

  if (error) {
    errors[fieldName] = error
    return false
  } else {
    delete errors[fieldName]
    return true
  }
}

const handleInput = (fieldName, value) => {
  formData[fieldName] = value
  if (!props.validateOnBlur) {
    validateField(fieldName)
  }
  emit('change', { [fieldName]: value })
}

const handleCheckboxChange = (fieldName, value, checked) => {
  if (!Array.isArray(formData[fieldName])) {
    formData[fieldName] = []
  }
  if (checked) {
    formData[fieldName].push(value)
  } else {
    const index = formData[fieldName].indexOf(value)
    if (index > -1) {
      formData[fieldName].splice(index, 1)
    }
  }
  emit('change', { [fieldName]: formData[fieldName] })
}

const handleFileChange = (fieldName, event) => {
  const files = Array.from(event.target.files)
  formData[fieldName] = files
  emit('change', { [fieldName]: files })
}

const handleBlur = (fieldName) => {
  if (props.validateOnBlur) {
    validateField(fieldName)
  }
}

const validateForm = () => {
  let isValid = true
  props.fields.forEach(field => {
    if (!validateField(field.name)) {
      isValid = false
    }
  })
  return isValid
}

const handleSubmit = () => {
  if (validateForm()) {
    isSubmitting.value = true
    emit('submit', { ...formData })
    setTimeout(() => {
      isSubmitting.value = false
    }, 500)
  }
}

const handleCancel = () => {
  emit('cancel')
}

const resetForm = () => {
  Object.keys(formData).forEach(key => {
    delete formData[key]
  })
  Object.keys(errors).forEach(key => {
    delete errors[key]
  })
  initializeFormData()
}

watch(() => props.initialValues, () => {
  initializeFormData()
}, { deep: true })

initializeFormData()

defineExpose({
  resetForm,
  validateForm,
  formData
})
</script>

<style scoped>
.form-component {
  width: 100%;
  animation: fadeIn 0.3s ease-in-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.form-header {
  margin-bottom: 24px;
  text-align: center;
}

.form-title {
  font-size: 24px;
  font-weight: bold;
  color: var(--primary-grey_1);
  margin: 0 0 8px 0;
}

.form-description {
  font-size: 14px;
  color: var(--primary-grey_2);
  margin: 0;
}

.form-content {
  display: flex;
  flex-direction: column;
}

.form-items {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-bottom: 24px;
}

.form-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--primary-grey_1);
}

.required-mark {
  color: #ff4d4f;
  margin-left: 2px;
}

.form-input-wrapper {
  position: relative;
}

.form-input,
.form-textarea {
  width: 100%;
  padding: 12px 16px;
  font-size: 14px;
  color: var(--primary-grey_1);
  background-color: #fff;
  border: 1px solid var(--primary-grey_4);
  border-radius: 8px;
  transition: all 0.2s ease;
  outline: none;
  box-sizing: border-box;
  resize: none;
}

.form-input:hover,
.form-textarea:hover {
  border-color: var(--primary-blue_3);
}

.form-input:focus,
.form-textarea:focus {
  border-color: var(--primary-blue_1);
  box-shadow: 0 0 0 3px var(--primary-blue_7);
}

.form-input:disabled,
.form-textarea:disabled {
  background-color: var(--primary-grey_6);
  cursor: not-allowed;
}

.form-textarea {
  resize: vertical;
  min-height: 80px;
  font-family: inherit;
  resize: none;
}

.form-item-error .form-input,
.form-item-error .form-textarea {
  border-color: #ff4d4f;
}

.form-item-error .form-input:focus,
.form-item-error .form-textarea:focus {
  box-shadow: 0 0 0 3px rgba(255, 77, 79, 0.1);
}

.form-radio-group,
.form-checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.form-radio-label,
.form-checkbox-label {
  display: flex;
  align-items: center;
  cursor: pointer;
  user-select: none;
}

.form-radio-input,
.form-checkbox-input {
  width: 18px;
  height: 18px;
  margin-right: 8px;
  cursor: pointer;
  accent-color: var(--primary-blue_1);
}

.form-radio-text,
.form-checkbox-text {
  font-size: 14px;
  color: var(--primary-grey_1);
}

.form-file-wrapper {
  position: relative;
}

.form-file-input {
  position: absolute;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}

.form-file-label {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 32px 16px;
  border: 2px dashed var(--primary-grey_4);
  border-radius: 8px;
  background-color: var(--primary-grey_7);
  transition: all 0.2s ease;
}

.form-file-label:hover {
  border-color: var(--primary-blue_3);
  background-color: var(--primary-blue_7);
}

.form-file-label span {
  font-size: 14px;
  color: var(--primary-grey_2);
  margin-top: 8px;
}

.form-error {
  font-size: 12px;
  color: #ff4d4f;
  margin-top: 2px;
}

.form-hint {
  font-size: 12px;
  color: var(--primary-grey_2);
  margin-top: 2px;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.form-button {
  padding: 12px 24px;
  font-size: 14px;
  font-weight: 500;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.form-button-cancel {
  background-color: var(--primary-grey_5);
  color: var(--primary-grey_1);
}

.form-button-cancel:hover {
  background-color: var(--primary-grey_4);
}

.form-button-submit {
  background-color: var(--primary-blue_1);
  color: #fff;
}

.form-button-submit:hover:not(:disabled) {
  background-color: var(--primary-blue_2);
}

.form-button-submit:disabled {
  background-color: var(--primary-blue_5);
  cursor: not-allowed;
}

.button-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media screen and (max-width: 768px) {
  .form-title {
    font-size: 20px;
  }

  .form-description {
    font-size: 13px;
  }

  .form-items {
    gap: 16px;
  }

  .form-input,
  .form-textarea {
    padding: 10px 14px;
    font-size: 13px;
  }

  .form-actions {
    flex-direction: column-reverse;
  }

  .form-button {
    width: 100%;
    padding: 12px;
  }
}

@media screen and (max-width: 480px) {
  .form-header {
    margin-bottom: 16px;
  }

  .form-title {
    font-size: 18px;
  }

  .form-items {
    gap: 12px;
    margin-bottom: 16px;
  }

  .form-label {
    font-size: 13px;
  }

  .form-input,
  .form-textarea {
    padding: 10px 12px;
  }

  .form-file-label {
    padding: 24px 12px;
  }
}
</style>