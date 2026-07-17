<template>
    <img src="@/assets/image/level/lv1.svg" v-if="showSVG === 1">
    <img src="@/assets/image/level/lv2.svg" v-if="showSVG === 2">
    <img src="@/assets/image/level/lv3.svg" v-if="showSVG === 3">
    <img src="@/assets/image/level/lv4.svg" v-if="showSVG === 4">
    <img src="@/assets/image/level/lv5.svg" v-if="showSVG === 5">
    <img src="@/assets/image/level/lv6.svg" v-if="showSVG === 6">
    <img src="@/assets/image/level/lv7.svg" v-if="showSVG === 7">
    <img src="@/assets/image/level/lv8.svg" v-if="showSVG === 8">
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
    }
})


const showSVG = computed(() => {
    for (let i = 0; i < experienceList.length; i++) {
        if (props.experience >= experienceList[i] && props.experience < experienceList[i + 1]) {
            return i + 1
        }
    }
    return experienceList.length
})


</script>