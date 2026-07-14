<template>
  <div class="select-item" ref="selectRef">
    <label v-if="label" class="select-label" :for="selectId">
      {{ label }}
      <span v-if="required" class="required-mark">*</span>
    </label>
    <div
      class="select-wrapper"
      :class="{
        'select-disabled': disabled,
        'select-open': isOpen,
        'select-error': error
      }"
      @click="handleToggle"
    >
      <div v-if="selectedLabel" class="select-value">{{ selectedLabel }}</div>
      <div v-else class="select-placeholder">{{ placeholder }}</div>
      <div class="select-arrow">
        <svg width="14" height="14" viewBox="0 0 14 14" fill="none" :style="{ transform: isOpen ? 'rotate(180deg)' : 'rotate(0deg)' }">
          <path d="M3 5.5L7 9.5L11 5.5" stroke="#c9c9c9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </div>
      <Teleport to="body">
        <div v-if="isOpen" class="select-dropdown" :style="dropdownStyle">
          <div
            v-for="option in options"
            :key="option.value"
            class="select-option"
            :class="{ 'select-option-selected': modelValue === option.value }"
            @click="handleSelect(option)"
          >
            <span class="select-option-label">{{ option.label }}</span>
            <svg v-if="modelValue === option.value" class="select-option-check" width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M3.5 8L6.5 11L12.5 4" stroke="var(--primary-blue_1)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <div v-if="options.length === 0" class="select-empty">
            {{ emptyText }}
          </div>
        </div>
      </Teleport>
    </div>
    <div v-if="error" class="select-error-text">{{ error }}</div>
    <div v-else-if="hint && !error" class="select-hint">{{ hint }}</div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'

const props = defineProps({
  modelValue: {
    type: [String, Number, null],
    default: null
  },
  options: {
    type: Array,
    default: () => []
  },
  placeholder: {
    type: String,
    default: '请选择'
  },
  label: {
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
  },
  error: {
    type: String,
    default: ''
  },
  hint: {
    type: String,
    default: ''
  },
  emptyText: {
    type: String,
    default: '暂无选项'
  }
})

const emit = defineEmits(['update:modelValue'])

const selectRef = ref(null)
const isOpen = ref(false)
const dropdownPosition = ref({ top: 0, left: 0, width: 0 })

const selectId = ref(`select-${Math.random().toString(36).substr(2, 9)}`)

const selectedLabel = computed(() => {
  const selected = props.options.find(opt => opt.value === props.modelValue)
  return selected ? selected.label : ''
})

const dropdownStyle = computed(() => ({
  position: 'fixed',
  top: `${dropdownPosition.value.top}px`,
  left: `${dropdownPosition.value.left}px`,
  width: `${dropdownPosition.value.width}px`,
  zIndex: 1000
}))

const handleToggle = () => {
  if (props.disabled) return
  
  if (!isOpen.value) {
    openDropdown()
  } else {
    isOpen.value = false
  }
}

const openDropdown = async () => {
  await nextTick()
  const rect = selectRef.value.getBoundingClientRect()
  dropdownPosition.value = {
    top: rect.bottom + 4,
    left: rect.left,
    width: rect.width
  }
  isOpen.value = true
}

const handleSelect = (option) => {
  emit('update:modelValue', option.value)
  isOpen.value = false
}

const handleClickOutside = (event) => {
  if (selectRef.value && !selectRef.value.contains(event.target)) {
    isOpen.value = false
  }
}

const handleScroll = () => {
  if (isOpen.value) {
    isOpen.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
  document.addEventListener('scroll', handleScroll, true)
  window.addEventListener('resize', handleScroll)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
  document.removeEventListener('scroll', handleScroll, true)
  window.removeEventListener('resize', handleScroll)
})
</script>

<style scoped>
.select-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  position: relative;
}

.select-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--primary-grey_1);
}

.required-mark {
  color: #ff4d4f;
  margin-left: 2px;
}

.select-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  font-size: 14px;
  background-color: #fff;
  border: 1px solid var(--primary-grey_4);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  min-height: 44px;
}

.select-wrapper:hover:not(.select-disabled) {
  border-color: var(--primary-blue_3);
}

.select-wrapper.select-open:not(.select-disabled) {
  border-color: var(--primary-blue_1);
  box-shadow: 0 0 0 3px var(--primary-blue_7);
}

.select-wrapper.select-error {
  border-color: #ff4d4f;
}

.select-wrapper.select-error.select-open {
  box-shadow: 0 0 0 3px rgba(255, 77, 79, 0.1);
}

.select-disabled {
  background-color: var(--primary-grey_6);
  cursor: not-allowed;
  opacity: 0.6;
}

.select-value {
  color: var(--primary-grey_1);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.select-placeholder {
  color: var(--primary-grey_3);
  flex: 1;
}

.select-arrow {
  display: flex;
  align-items: center;
  margin-left: 8px;
  flex-shrink: 0;
}

.select-arrow svg {
  transition: transform 0.3s ease;
}

.select-dropdown {
  background-color: #fff;
  border: 1px solid var(--primary-grey_4);
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  max-height: 240px;
  overflow-y: auto;
  animation: slideDown 0.2s ease;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-4px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.select-option {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.select-option:hover {
  background-color: var(--primary-grey_6);
}

.select-option-selected {
  background-color: var(--primary-blue_7);
}

.select-option-label {
  font-size: 14px;
  color: var(--primary-grey_1);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.select-option-check {
  flex-shrink: 0;
  margin-left: 8px;
}

.select-empty {
  padding: 24px 16px;
  text-align: center;
  font-size: 14px;
  color: var(--primary-grey_2);
}

.select-error-text {
  font-size: 12px;
  color: #ff4d4f;
  margin-top: 2px;
}

.select-hint {
  font-size: 12px;
  color: var(--primary-grey_2);
  margin-top: 2px;
}

.select-dropdown::-webkit-scrollbar {
  width: 6px;
}

.select-dropdown::-webkit-scrollbar-track {
  background: transparent;
}

.select-dropdown::-webkit-scrollbar-thumb {
  background: var(--primary-grey_4);
  border-radius: 3px;
}

.select-dropdown::-webkit-scrollbar-thumb:hover {
  background: var(--primary-grey_3);
}

@media screen and (max-width: 768px) {
  .select-label {
    font-size: 13px;
  }

  .select-wrapper {
    padding: 10px 14px;
    font-size: 13px;
    min-height: 40px;
  }

  .select-option {
    padding: 10px 14px;
  }

  .select-option-label {
    font-size: 13px;
  }

  .select-dropdown {
    max-height: 200px;
  }
}
</style>