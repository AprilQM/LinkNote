<template>
    <div class="experience-progress">
        <span class="progress-text" v-if="endIndex != 'over'">{{ experience }} / {{ experienceList[endIndex] }}</span>
        <span class="progress-text" v-if="endIndex === 'over'">{{ experience }} / ∞</span>
        <div class="bar-bg">
            <div 
                class="bar" 
                :style="{
                    backgroundColor: color,
                    width: endIndex !== 'over' ? `${(experience / experienceList[endIndex]) * 100}%` : '100%',
                }"
            ></div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed } from "vue"

const experienceList = [
    0, 20, 150, 250, 400, 600, 850, 1150
]

const props = defineProps({
    experience: {
        type: Number,
        required: true
    },
    color: {
        type: String,
        default: "#f3cb85"
    }
})

const endIndex = computed(() => {
    for (let i = 0; i < experienceList.length; i++) {
        if (props.experience >= experienceList[i] && props.experience < experienceList[i + 1]) {
            return i + 1
        }
    }
    return "over"
})
</script>

<style scoped>
.experience-progress {
    display: flex;
    align-items: center;
    width: 100%;
}

.bar-bg {
    width: 100%;
    height: 3px;
    display: flex;
    align-items: center;
    justify-content: flex-start;
    background-color: var(--primary-grey_2);
    border-radius: 2px;
    position: relative;
    overflow: hidden;
    margin-left: 8px;
}

.bar {
    height: 3px;
}

.progress-text {
    font-size: 11px;
    color: var(--primary-grey_1);
    white-space: nowrap;
}
</style>