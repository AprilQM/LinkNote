<template>
    <Loading text="渲染裁剪页面中" v-if="showLoading"/>
    <div v-if="!showLoading" class="view-content">
        <div class="cut-container">
            <!-- 上传区域 -->
            <div v-if="!imageSrc" class="upload-area" @click="triggerFileInput">
                <input 
                    type="file" 
                    ref="fileInput" 
                    @change="handleFileSelect" 
                    accept="image/*" 
                    style="display: none;"
                />
                <div class="upload-placeholder">
                    <div class="upload-text">点击上传{{ cropType === 'avatar' ? '头像' : '背景' }}图片</div>
                </div>
            </div>

            <!-- 裁剪区域 -->
            <div v-else class="crop-area">
                <div class="crop-wrapper">
                    <!-- 图片容器 -->
                    <div 
                        class="image-container" 
                        ref="imageContainer"
                        @wheel.prevent="handleWheel"
                        @mousedown="startImageDrag"
                        @touchstart="startImageDrag"
                        @mouseup="stopImageDrag"
                        @touchend="stopImageDrag"
                        @mousemove="handleImageDragMove"
                        @touchmove="handleImageDragMove"
                        @mouseleave="stopImageDrag"
                    >
                        <img 
                            :src="imageSrc" 
                            ref="imageElement"
                            class="crop-image"
                            @load="onImageLoad"
                            :style="imageStyle"
                        />
                        <!-- 裁剪框 - 固定在容器中心 -->
                        <div 
                            class="crop-overlay"
                            :style="cropOverlayStyle"
                            v-if="imageLoaded"
                        >
                            <div class="crop-frame">
                                <div class="crop-frame-inner"></div>
                            </div>
                        </div>
                    </div>

                    <!-- 控制区域 -->
                    <div class="control-area">
                        <!-- 缩放控制 -->
                        <div class="zoom-control" v-if="imageLoaded">
                            <div class="zoom-label">缩放: {{ Math.round(scale * 100) }}%</div>
                            <div class="zoom-slider-group">
                                <button class="btn btn-small zoom-btn" @click="zoomOut">-</button>
                                <input 
                                    type="range" 
                                    min="10" 
                                    :max="Math.round(maxScale * 100)" 
                                    step="1"
                                    :value="Math.round(scale * 100)"
                                    @input="handleZoomSlider"
                                    class="zoom-slider"
                                />
                                <button class="btn btn-small zoom-btn" @click="zoomIn">+</button>
                            </div>
                            <button class="btn btn-small" @click="resetTransform">重置</button>
                        </div>

                        <!-- 操作按钮 -->
                        <div class="action-buttons">
                            <button class="btn btn-outline" @click="cancelCrop" :disabled="isUploading">取消</button>
                            <button class="btn btn-secondary" @click="resetImage" :disabled="isUploading">重新选择</button>
                            <button class="btn btn-primary" @click="confirmCrop" :disabled="isUploading">
                                <span v-if="isUploading" class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>
                                <span v-if="isUploading" class="ms-2">上传中...</span>
                                <span v-else>确认裁剪</span>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script setup>
import Loading from "@/components/loading.vue";
import { useUser } from "@/stores/useUserStore"
import { useUrlUtil } from "@/utils/urlUtil.js"
import { useUserUtil } from "@/utils/userUtil.js"
import { ref, reactive, computed, onMounted, onUnmounted } from "vue";
import { useTip } from "@/stores/useTipStore"
import { useRoute, useRouter } from "vue-router";
import SparkMD5 from 'spark-md5';

const user = useUser()
const Tip = useTip()
const showLoading = ref(true)


const route = useRoute()
const router = useRouter()
const { jumpToPage, apiAjax } = useUrlUtil(route, router)


const userUtil = useUserUtil(route, router)

// 裁剪类型
const cropType = ref('avatar')

// 图片相关
const fileInput = ref(null)
const imageSrc = ref(null)
const imageElement = ref(null)
const imageContainer = ref(null)
const imageLoaded = ref(false)
const imageSize = reactive({ width: 0, height: 0 })
const scale = ref(1) // 缩放比例
const maxScale = ref(3) // 最大缩放比例
const minScale = ref(0.1) // 最小缩放比例（动态计算）
const isUploading = ref(false) // 上传状态

// 图片位置
const imagePosition = reactive({
    x: 0,
    y: 0
})

// 图片样式
const imageStyle = computed(() => {
    return {
        transform: `translate(${imagePosition.x}px, ${imagePosition.y}px) scale(${scale.value})`,
        transformOrigin: '0 0'
    }
})

// 图片拖拽状态
const imageDragState = reactive({
    isDragging: false,
    startX: 0,
    startY: 0,
    startImageX: 0,
    startImageY: 0
})

// 最小裁剪框尺寸
const MIN_CROP_SIZE = 50

// 裁剪框相关
const cropArea = reactive({
    x: 0,
    y: 0,
    width: 0,
    height: 0
})

// 计算裁剪框样式（居中显示）
const cropOverlayStyle = computed(() => {
    if (!imageLoaded.value || !imageContainer.value) return {}
    
    const containerWidth = imageContainer.value.clientWidth
    const containerHeight = imageContainer.value.clientHeight
    
    // 计算居中位置
    cropArea.x = (containerWidth - cropArea.width) / 2
    cropArea.y = (containerHeight - cropArea.height) / 2
    
    return {
        left: `${cropArea.x}px`,
        top: `${cropArea.y}px`,
        width: `${cropArea.width}px`,
        height: `${cropArea.height}px`
    }
})

// 初始化
function init() {
    const type = route.query.type
    cropType.value = type === 'background' ? 'background' : 'avatar'
    showLoading.value = false
}

// 触发文件选择
function triggerFileInput() {
    fileInput.value?.click()
}

// 处理文件选择
function handleFileSelect(event) {
    const file = event.target.files[0]
    if (!file) return
    
    if (!file.type.startsWith('image/')) {
        Tip.addTip('error', '请选择图片文件')
        return
    }
    
    const reader = new FileReader()
    reader.onload = (e) => {
        imageSrc.value = e.target.result
    }
    reader.readAsDataURL(file)
}

// 图片加载完成
function onImageLoad() {
    imageLoaded.value = true
    imageSize.width = imageElement.value.naturalWidth
    imageSize.height = imageElement.value.naturalHeight
    
    // 计算初始状态
    setupInitialState()
}

// 设置初始状态
function setupInitialState() {
    if (!imageContainer.value) return
    
    const containerWidth = imageContainer.value.clientWidth
    const containerHeight = imageContainer.value.clientHeight
    
    // 设置裁剪框（需要先设置才能计算图片位置）
    setupCropArea()
    
    // 计算最大缩放
    calculateMaxScale()
    
    // 初始缩放：让图片正好贴在裁剪框的两边
    // 计算让图片正好覆盖裁剪框所需的最小缩放
    const imageRatio = imageSize.width / imageSize.height
    const cropRatio = cropArea.width / cropArea.height
    
    let minScaleX, minScaleY
    
    if (imageRatio > cropRatio) {
        // 图片比裁剪框更宽，高度是限制因素
        minScaleY = cropArea.height / imageSize.height
        minScaleX = minScaleY
    } else {
        // 图片比裁剪框更高，宽度是限制因素
        minScaleX = cropArea.width / imageSize.width
        minScaleY = minScaleX
    }
    
    // 使用较大的缩放比例，确保图片完全覆盖裁剪框
    const initialScale = Math.max(minScaleX, minScaleY)
    
    // 设置最小缩放为初始缩放的 50%，允许用户缩小
    minScale.value = initialScale * 0.5
    scale.value = initialScale
    
    // 计算图片位置（居中）
    const displayWidth = imageSize.width * scale.value
    const displayHeight = imageSize.height * scale.value
    imagePosition.x = (containerWidth - displayWidth) / 2
    imagePosition.y = (containerHeight - displayHeight) / 2
}

// 计算最大缩放
function calculateMaxScale() {
    if (!imageContainer.value) return
    
    const containerWidth = imageContainer.value.clientWidth
    const containerHeight = imageContainer.value.clientHeight
    const isMobile = containerWidth < 480
    
    // 设置初始裁剪框尺寸
    let initialCropWidth, initialCropHeight
    
    if (cropType.value === 'avatar') {
        const maxSize = Math.min(containerWidth, containerHeight) * (isMobile ? 0.7 : 0.8)
        initialCropWidth = Math.min(maxSize, isMobile ? 200 : 250)
        initialCropHeight = initialCropWidth
    } else {
        const maxWidth = containerWidth * (isMobile ? 0.95 : 0.9)
        const maxHeight = containerHeight * (isMobile ? 0.7 : 0.8)

        if (maxWidth / (5/3) <= maxHeight) {
            initialCropWidth = maxWidth
            initialCropHeight = maxWidth / (5/3)
        } else {
            initialCropHeight = maxHeight
            initialCropWidth = maxHeight * (5/3)
        }
        
        if (isMobile) {
            initialCropWidth = Math.min(initialCropWidth, 320)
            initialCropHeight = Math.min(initialCropHeight, 128)
        } else {
            initialCropWidth = Math.min(initialCropWidth, 400)
            initialCropHeight = Math.min(initialCropHeight, 160)
        }
    }
    
    // 计算最大缩放：图片尺寸除以裁剪框尺寸，取较小的
    const maxScaleByWidth = imageSize.width / initialCropWidth
    const maxScaleByHeight = imageSize.height / initialCropHeight
    
    maxScale.value = Math.min(maxScaleByWidth, maxScaleByHeight)
}

// 设置裁剪框
function setupCropArea() {
    if (!imageContainer.value) return
    
    const containerWidth = imageContainer.value.clientWidth
    const containerHeight = imageContainer.value.clientHeight
    const isMobile = containerWidth < 480
    
    if (cropType.value === 'avatar') {
        // 头像模式：正方形
        const maxSize = Math.min(containerWidth, containerHeight) * (isMobile ? 0.7 : 0.8)
        cropArea.width = Math.min(maxSize, isMobile ? 200 : 250)
        cropArea.height = cropArea.width
    } else {
        // 背景模式：5:3 比例
        const maxWidth = containerWidth * (isMobile ? 0.95 : 0.9)
        const maxHeight = containerHeight * (isMobile ? 0.7 : 0.8)

        if (maxWidth / (5/3) <= maxHeight) {
            cropArea.width = maxWidth
            cropArea.height = maxWidth / (5/3)
        } else {
            cropArea.height = maxHeight
            cropArea.width = maxHeight * (5/3)
        }
        
        // 根据屏幕尺寸设置最大限制
        if (isMobile) {
            cropArea.width = Math.min(cropArea.width, 320)
            cropArea.height = Math.min(cropArea.height, 192)
        } else {
            cropArea.width = Math.min(cropArea.width, 400)
            cropArea.height = Math.min(cropArea.height, 240)
        }
    }
}

// 开始拖拽图片
function startImageDrag(event) {
    if (!event.target.closest('.crop-image')) return
    
    event.preventDefault()
    event.stopPropagation()
    
    let clientX, clientY
    if (event.type.includes('touch')) {
        clientX = event.touches[0].clientX
        clientY = event.touches[0].clientY
    } else {
        clientX = event.clientX
        clientY = event.clientY
    }
    
    imageDragState.isDragging = true
    imageDragState.startX = clientX
    imageDragState.startY = clientY
    imageDragState.startImageX = imagePosition.x
    imageDragState.startImageY = imagePosition.y
    
    if (imageContainer.value) {
        imageContainer.value.style.cursor = 'grabbing'
    }
}

// 处理图片拖拽移动
function handleImageDragMove(event) {
    if (!imageDragState.isDragging) return
    
    event.preventDefault()
    event.stopPropagation()
    
    let clientX, clientY
    if (event.type.includes('touch')) {
        clientX = event.touches[0].clientX
        clientY = event.touches[0].clientY
    } else {
        clientX = event.clientX
        clientY = event.clientY
    }
    
    const deltaX = clientX - imageDragState.startX
    const deltaY = clientY - imageDragState.startY
    
    let newX = imageDragState.startImageX + deltaX
    let newY = imageDragState.startImageY + deltaY
    
    // 约束：确保裁剪框内完全被图片覆盖
    const displayWidth = imageSize.width * scale.value
    const displayHeight = imageSize.height * scale.value
    
    // 裁剪框位置（居中）
    const containerWidth = imageContainer.value?.clientWidth || 600
    const containerHeight = imageContainer.value?.clientHeight || 400
    const cropX = (containerWidth - cropArea.width) / 2
    const cropY = (containerHeight - cropArea.height) / 2
    const cropRight = cropX + cropArea.width
    const cropBottom = cropY + cropArea.height
    
    // 约束：确保图片覆盖裁剪框
    // 图片左边界 <= 裁剪框左边界
    // 图片右边界 >= 裁剪框右边界
    // 图片上边界 <= 裁剪框上边界
    // 图片下边界 >= 裁剪框下边界
    
    const imageLeft = newX
    const imageRight = newX + displayWidth
    const imageTop = newY
    const imageBottom = newY + displayHeight
    
    // X 方向约束
    if (imageLeft > cropX) {
        newX = cropX
    }
    if (imageRight < cropRight) {
        newX = cropRight - displayWidth
    }
    
    // Y 方向约束
    if (imageTop > cropY) {
        newY = cropY
    }
    if (imageBottom < cropBottom) {
        newY = cropBottom - displayHeight
    }
    
    imagePosition.x = newX
    imagePosition.y = newY
}

// 停止拖拽
function stopImageDrag() {
    if (!imageDragState.isDragging) return
    
    imageDragState.isDragging = false
    
    if (imageContainer.value) {
        imageContainer.value.style.cursor = 'default'
    }
}

// 开始调整裁剪框大小
function startResize(direction, event) {
    event.preventDefault()
    event.stopPropagation()
    
    let clientX, clientY
    if (event.type.includes('touch')) {
        clientX = event.touches[0].clientX
        clientY = event.touches[0].clientY
    } else {
        clientX = event.clientX
        clientY = event.clientY
    }
    
    cropDragState.isResizing = true
    cropDragState.resizeDirection = direction
    cropDragState.startX = clientX
    cropDragState.startY = clientY
    cropDragState.startCropWidth = cropArea.width
    cropDragState.startCropHeight = cropArea.height
    
    // 监听全局移动和释放事件
    document.addEventListener('mousemove', handleResizeMove)
    document.addEventListener('mouseup', stopResize)
    document.addEventListener('touchmove', handleResizeMove)
    document.addEventListener('touchend', stopResize)
}

// 处理调整大小移动
function handleResizeMove(event) {
    if (!cropDragState.isResizing) return
    
    event.preventDefault()
    
    let clientX, clientY
    if (event.type.includes('touch')) {
        clientX = event.touches[0].clientX
        clientY = event.touches[0].clientY
    } else {
        clientX = event.clientX
        clientY = event.clientY
    }
    
    const containerWidth = imageContainer.value?.clientWidth || 600
    const containerHeight = imageContainer.value?.clientHeight || 400
    
    const deltaX = clientX - cropDragState.startX
    const deltaY = clientY - cropDragState.startY
    
    let newWidth = cropDragState.startCropWidth
    let newHeight = cropDragState.startCropHeight
    
    const dir = cropDragState.resizeDirection
    
    if (dir.includes('w')) {
        newWidth = cropDragState.startCropWidth - deltaX
    }
    if (dir.includes('e')) {
        newWidth = cropDragState.startCropWidth + deltaX
    }
    if (dir.includes('n')) {
        newHeight = cropDragState.startCropHeight - deltaY
    }
    if (dir.includes('s')) {
        newHeight = cropDragState.startCropHeight + deltaY
    }
    
    // 保持比例
    if (cropType.value === 'background') {
        const aspectRatio = 5/3
        if (dir.includes('w') || dir.includes('e')) {
            newHeight = newWidth / aspectRatio
        } else {
            newWidth = newHeight * aspectRatio
        }
    } else {
        if (dir.includes('w') || dir.includes('e')) {
            newHeight = newWidth
        } else {
            newWidth = newHeight
        }
    }
    
    // 最小尺寸限制
    if (newWidth < MIN_CROP_SIZE || newHeight < MIN_CROP_SIZE) {
        return
    }
    
    // 容器边界限制
    newWidth = Math.min(newWidth, containerWidth * 0.95)
    newHeight = Math.min(newHeight, containerHeight * 0.95)
    
    if (cropType.value === 'background') {
        // 重新应用比例
        if (dir.includes('w') || dir.includes('e')) {
            newHeight = newWidth / (5/3)
        } else {
            newWidth = newHeight * (5/3)
        }
    } else {
        if (dir.includes('w') || dir.includes('e')) {
            newHeight = newWidth
        } else {
            newWidth = newHeight
        }
    }
    
    // 最大尺寸限制
    if (cropType.value === 'avatar') {
        newWidth = Math.min(newWidth, 250)
        newHeight = newWidth
    } else {
        newWidth = Math.min(newWidth, 400)
        newHeight = Math.min(newHeight, 240)
    }
    
    if (newWidth < MIN_CROP_SIZE || newHeight < MIN_CROP_SIZE) {
        return
    }
    
    cropArea.width = newWidth
    cropArea.height = newHeight
}

// 停止调整大小
function stopResize() {
    if (!cropDragState.isResizing) return
    
    cropDragState.isResizing = false
    cropDragState.resizeDirection = ''
    
    // 移除全局监听
    document.removeEventListener('mousemove', handleResizeMove)
    document.removeEventListener('mouseup', stopResize)
    document.removeEventListener('touchmove', handleResizeMove)
    document.removeEventListener('touchend', stopResize)
}

// 应用缩放（以容器中心为中心）
function applyScale(newScale) {
    const oldScale = scale.value
    const containerWidth = imageContainer.value?.clientWidth || 600
    const containerHeight = imageContainer.value?.clientHeight || 400
    
    const centerX = containerWidth / 2
    const centerY = containerHeight / 2
    
    // 计算新的位置（保持中心点不变）
    const scaleRatio = newScale / oldScale
    let newX = centerX - (centerX - imagePosition.x) * scaleRatio
    let newY = centerY - (centerY - imagePosition.y) * scaleRatio
    
    // 约束：确保裁剪框内完全被图片覆盖
    const displayWidth = imageSize.width * newScale
    const displayHeight = imageSize.height * newScale
    
    // 裁剪框位置（居中）
    const cropX = (containerWidth - cropArea.width) / 2
    const cropY = (containerHeight - cropArea.height) / 2
    const cropRight = cropX + cropArea.width
    const cropBottom = cropY + cropArea.height
    
    // 尝试移动图片以保持裁剪框被覆盖
    // X 方向约束
    if (newX > cropX) {
        // 图片左边超过裁剪框左边，向右移动
        newX = cropX
    }
    if (newX + displayWidth < cropRight) {
        // 图片右边小于裁剪框右边，向左移动
        newX = cropRight - displayWidth
    }
    
    // Y 方向约束
    if (newY > cropY) {
        // 图片上边超过裁剪框上边，向下移动
        newY = cropY
    }
    if (newY + displayHeight < cropBottom) {
        // 图片下边小于裁剪框下边，向上移动
        newY = cropBottom - displayHeight
    }
    
    // 检查是否满足约束
    // 如果图片尺寸小于裁剪框，则无法满足约束
    const imageLeft = newX
    const imageRight = newX + displayWidth
    const imageTop = newY
    const imageBottom = newY + displayHeight
    
    // 检查 X 方向
    const xValid = imageLeft <= cropX && imageRight >= cropRight
    // 检查 Y 方向
    const yValid = imageTop <= cropY && imageBottom >= cropBottom
    
    // 如果两个方向都有效，则允许缩放
    if (xValid && yValid) {
        scale.value = newScale
        imagePosition.x = newX
        imagePosition.y = newY
        return true
    }
    
    // 如果缩放后图片尺寸小于裁剪框，则不允许缩放
    if (displayWidth < cropArea.width || displayHeight < cropArea.height) {
        return false
    }
    
    // 如果只有一个方向无效，检查是否可以通过调整另一个方向来满足
    if (!xValid && !yValid) {
        // 两个方向都无效，无法通过移动来满足
        return false
    }
    
    // 尝试进一步调整
    if (!xValid) {
        // X 方向无效，说明图片宽度小于裁剪框宽度
        return false
    }
    if (!yValid) {
        // Y 方向无效，说明图片高度小于裁剪框高度
        return false
    }
    
    // 如果到这里，说明可以通过移动来满足约束
    scale.value = newScale
    imagePosition.x = newX
    imagePosition.y = newY
    return true
}

// 处理滚轮缩放
function handleWheel(event) {
    event.preventDefault()
    
    const isZoomOut = event.deltaY > 0
    const direction = isZoomOut ? -1 : 1
    
    if (isZoomOut) {
        // 缩小：直接应用，因为缩小不会超出约束
        const delta = 0.05
        const newScale = Math.max(minScale.value, scale.value - delta)
        if (newScale !== scale.value) {
            applyScale(newScale)
        }
    } else {
        // 放大：逐步尝试 5%、4%、3%...直到找到最大可缩放值
        let success = false
        
        // 尝试从 5% 递减到 0.1%
        for (let percent = 5; percent >= 0.1; percent -= 1) {
            const delta = percent / 100
            const newScale = Math.min(maxScale.value, scale.value + delta)
            
            if (newScale === scale.value) {
                // 已经达到最大缩放
                break
            }
            
            if (applyScale(newScale)) {
                // 缩放成功
                success = true
                break
            }
            // 如果失败，继续尝试更小的增量
        }
        
        // 如果所有的整数百分比都失败了，尝试小数
        if (!success) {
            for (let percent = 0.9; percent >= 0.1; percent -= 0.1) {
                const delta = percent / 100
                const newScale = Math.min(maxScale.value, scale.value + delta)
                
                if (newScale === scale.value) {
                    break
                }
                
                if (applyScale(newScale)) {
                    success = true
                    break
                }
            }
        }
    }
}

// 放大
function zoomIn() {
    const newScale = Math.min(scale.value + 0.1, maxScale.value)
    if (newScale !== scale.value) {
        const success = applyScale(newScale)
        if (!success) {
            // 缩放被取消，不执行任何操作
        }
    }
}

// 缩小
function zoomOut() {
    const newScale = Math.max(scale.value - 0.1, minScale.value)
    if (newScale !== scale.value) {
        const success = applyScale(newScale)
        if (!success) {
            // 缩放被取消，不执行任何操作
        }
    }
}

// 处理滑块缩放
function handleZoomSlider(event) {
    const newScale = parseInt(event.target.value) / 100
    if (!Number.isFinite(newScale) || newScale < minScale.value || newScale > maxScale.value) return
    
    if (newScale !== scale.value) {
        const success = applyScale(newScale)
        if (!success) {
            // 缩放被取消，恢复滑块到当前值
            event.target.value = Math.round(scale.value * 100)
        }
    }
}

// 重置缩放
function resetTransform() {
    setupInitialState()
}

// 重新选择图片
function resetImage() {
    imageSrc.value = null
    imageLoaded.value = false
    fileInput.value.value = ''
}

// 计算文件哈希值（包含文件名）
async function calculateFileHashWithFilename(file) {
    // 确保SparkMD5已加载
    if (typeof SparkMD5 === 'undefined') {
        throw new Error('SparkMD5未加载，请确保已引入该库');
    }

    return new Promise((resolve, reject) => {
        try {
            const spark = new SparkMD5.ArrayBuffer();
            const reader = new FileReader();
            const CHUNK_SIZE = 2 * 1024 * 1024; // 2MB
            let offset = 0;

            // 1. 先计算文件名的哈希
            const fileNameBuffer = new TextEncoder().encode(file.name).buffer;
            spark.append(fileNameBuffer);

            const readChunk = () => {
                if (offset >= file.size) {
                    // 所有块都已读取完成
                    const hash = spark.end();
                    console.log(`文件 "${file.name}" 的MD5哈希: ${hash} (${hash.length}位)`);
                    resolve(hash);
                    return;
                }

                const chunk = file.slice(offset, Math.min(offset + CHUNK_SIZE, file.size));
                reader.readAsArrayBuffer(chunk);
            };

            reader.onload = (e) => {
                try {
                    spark.append(e.target.result);
                    offset += e.target.result.byteLength;
                    
                    // 更新进度（可选）
                    const progress = Math.min(100, Math.round((offset / file.size) * 100));
                    console.log(`计算哈希进度: ${progress}%`);
                    
                    // 读取下一个块
                    readChunk();
                } catch (error) {
                    reject(new Error(`处理文件块时出错: ${error.message}`));
                }
            };

            reader.onerror = (error) => {
                reject(new Error(`读取文件失败: ${error.target.error}`));
            };

            reader.onabort = () => {
                reject(new Error('文件读取被中止'));
            };

            // 开始读取第一个块
            readChunk();
        } catch (error) {
            reject(new Error(`初始化哈希计算失败: ${error.message}`));
        }
    });
}

// 确认裁剪
async function confirmCrop() {
    if (!imageElement.value) return
    
    const canvas = document.createElement('canvas')
    const ctx = canvas.getContext('2d')
    
    // 根据裁剪类型设置输出尺寸
    let outputWidth, outputHeight
    if (cropType.value === 'avatar') {
        outputWidth = 200
        outputHeight = 200
    } else {
        outputWidth = 600
        outputHeight = 360
    }
    
    canvas.width = outputWidth
    canvas.height = outputHeight
    
    // 获取容器和图片的实际尺寸
    const containerRect = imageContainer.value.getBoundingClientRect()
    
    // 计算图片在容器中的实际位置
    const displayWidth = imageSize.width * scale.value
    const displayHeight = imageSize.height * scale.value
    const imageLeft = imagePosition.x
    const imageTop = imagePosition.y
    
    // 裁剪框位置（居中）
    const cropX = (containerRect.width - cropArea.width) / 2
    const cropY = (containerRect.height - cropArea.height) / 2
    
    // 计算裁剪框相对于图片的位置
    const cropLeftInImage = (cropX - imageLeft) / scale.value
    const cropTopInImage = (cropY - imageTop) / scale.value
    
    // 计算裁剪框在原始图片中的尺寸
    const cropWidthInImage = cropArea.width / scale.value
    const cropHeightInImage = cropArea.height / scale.value
    
    // 确保裁剪区域在图片范围内
    const safeCropLeft = Math.max(0, Math.min(cropLeftInImage, imageSize.width - 1))
    const safeCropTop = Math.max(0, Math.min(cropTopInImage, imageSize.height - 1))
    const safeCropWidth = Math.min(cropWidthInImage, imageSize.width - safeCropLeft)
    const safeCropHeight = Math.min(cropHeightInImage, imageSize.height - safeCropTop)
    
    if (safeCropWidth <= 0 || safeCropHeight <= 0) {
        Tip.addTip('error', '裁剪区域超出图片范围，请调整图片位置或缩放')
        return
    }
    
    // 绘制裁剪后的图片
    ctx.drawImage(
        imageElement.value,
        safeCropLeft, safeCropTop, safeCropWidth, safeCropHeight,
        0, 0, outputWidth, outputHeight
    )
    
    // 获取裁剪后的图片数据
    canvas.toBlob(async (blob) => {
        if (!blob) {
            Tip.addTip('error', '裁剪失败，请重试')
            return
        }
        
        try {
            isUploading.value = true
            
            // 创建文件对象
            const fileName = cropType.value === 'avatar' ? 'avatar.png' : 'background.png'
            const file = new File([blob], fileName, { type: 'image/png' })
            
            // 计算哈希值
            const fileHash = await calculateFileHashWithFilename(file)
            
            // 使用 fileAjax 上传
            const { fileAjax, apiAjax } = useUrlUtil(route, router)
            
            fileAjax(
                file,
                {
                    file_hash: fileHash
                },
                async (response) => {
                    if (response.message === 'success') {
                        
                        try {
                            const updateResponse = await new Promise((resolve, reject) => {
                                apiAjax(
                                    'PUT',
                                    '/api/user/space_image',
                                    {
                                        image_type: cropType.value,
                                        web_id: response.web_id
                                    },
                                    resolve,
                                    reject
                                )
                            })
                            
                            if (updateResponse.message === 'success') {
                                // 根据 cropType 更新用户信息
                                if (cropType.value === 'avatar') {
                                    user.avatar = '/api/file/' + response.web_id
                                } else {
                                    user.background = '/api/file/' + response.web_id
                                }
                                
                                setTimeout(() => {
                                    Tip.addTip('success', `${cropType.value === 'avatar' ? '头像' : '背景'}上传成功`)
                                    isUploading.value = false
                                    router.back()
                                }, 1000)
                            } else {
                                isUploading.value = false
                                Tip.addTip('error', updateResponse.message || '更新失败')
                            }
                        } catch (error) {
                            isUploading.value = false
                            console.error('更新失败:', error)
                            Tip.addTip('error', '更新失败，请重试')
                        }
                    } else {
                        isUploading.value = false
                        Tip.addTip('error', response.message || '上传失败')
                    }
                },
                (error) => {
                    isUploading.value = false
                    console.error('上传失败:', error)
                    Tip.addTip('error', '上传失败，请检查网络连接')
                }
            )
        } catch (error) {
            isUploading.value = false
            console.error('上传失败:', error)
            Tip.addTip('error', '上传失败，请检查网络连接')
        }
    }, 'image/png', 0.95)
}

// 取消裁剪
function cancelCrop() {
    router.back()
}

// 窗口大小变化时重新调整
function handleResize() {
    if (imageLoaded.value) {
        setupCropArea()
    }
}

// 组件挂载和卸载
onMounted(() => {
    init()
    window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
    stopImageDrag()
    window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.view-content {
    padding: 8px;
    width: 100%;
    height: 100%;
    position: relative;
    animation: show-content 0.3s ease-in-out;
    display: flex;
    flex-direction: column;
}

@keyframes show-content {
    0% {
        opacity: 0;
        transform: translateY(12px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
    }
}

.cut-container {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 20px;
}

/* 上传区域样式 */
.upload-area {
    width: 100%;
    max-width: 500px;
    height: 300px;
    border: 2px dashed #ccc;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.3s ease;
    background-color: #fafafa;
}

.upload-area:hover {
    border-color: #007bff;
    background-color: #f0f8ff;
}

.upload-placeholder {
    text-align: center;
    color: #666;
}

.upload-text {
    font-size: 16px;
    font-weight: 500;
}

/* 裁剪区域样式 */
.crop-area {
    width: 100%;
    max-width: 800px;
}

/* 包装容器 */
.crop-wrapper {
    display: flex;
    flex-direction: column;
    gap: 20px;
    max-height: calc(100vh - 100px);
    overflow-y: auto;
    padding-right: 10px;
}

/* 自定义滚动条 */
.crop-wrapper::-webkit-scrollbar {
    width: 6px;
}

.crop-wrapper::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 3px;
}

.crop-wrapper::-webkit-scrollbar-thumb {
    background: #888;
    border-radius: 3px;
}

.crop-wrapper::-webkit-scrollbar-thumb:hover {
    background: #555;
}

/* 图片容器 */
.image-container {
    position: relative;
    width: 100%;
    height: 450px;
    display: flex;
    align-items: center;
    justify-content: center;
    background-color: #f5f5f5;
    border-radius: 8px;
    overflow: hidden;
    cursor: default;
    user-select: none;
    touch-action: none;
    border: 1px solid #ddd;
}

.crop-image {
    max-width: none;
    max-height: none;
    width: auto;
    height: auto;
    display: block;
    z-index: 200;
    position: absolute;
    top: 0;
    left: 0;
    cursor: grab;
}

.crop-image:active {
    cursor: grabbing;
}

/* 裁剪框样式 */
.crop-overlay {
    position: absolute;
    border: 3px solid #007bff;
    box-shadow: 0 0 0 10000px rgba(0, 0, 0, 0.6);
    z-index: 500;
    pointer-events: none;
}

.crop-frame {
    width: 100%;
    height: 100%;
    position: relative;
}

.crop-frame-inner {
    width: 100%;
    height: 100%;
    border: 1px dashed rgba(255, 255, 255, 0.9);
}

/* 控制区域 */
.control-area {
    background-color: #fff;
    border-radius: 8px;
    border: 1px solid #ddd;
    padding: 12px 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    max-width: 600px;
    margin: 0 auto;
}

/* 缩放控制 */
.zoom-control {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-bottom: 12px;
    padding-bottom: 12px;
    border-bottom: 1px solid #eee;
}

.zoom-label {
    font-size: 13px;
    color: #333;
    font-weight: 500;
    text-align: center;
}

.zoom-slider-group {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: nowrap;
}

.zoom-slider {
    flex: 1;
    height: 5px;
    -webkit-appearance: none;
    background: #ddd;
    border-radius: 3px;
    outline: none;
    min-width: 50px;
}

.zoom-slider::-webkit-slider-thumb {
    -webkit-appearance: none;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #007bff;
    cursor: pointer;
    border: 2px solid white;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
}

.zoom-slider::-moz-range-thumb {
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #007bff;
    cursor: pointer;
    border: 2px solid white;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
}

.zoom-btn {
    width: 32px;
    height: 32px;
    padding: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    font-size: 16px;
    background: #f8f9fa;
    color: #333;
    border: 1px solid #ccc;
    border-radius: 4px;
    flex-shrink: 0;
}

.zoom-btn:hover {
    background: #e9ecef;
}

/* 操作按钮 */
.action-buttons {
    display: flex;
    gap: 8px;
    justify-content: center;
}

.btn {
    padding: 8px 16px;
    border: none;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s ease;
    flex: 1;
    max-width: 140px;
}

.btn-small {
    padding: 6px 12px;
    font-size: 12px;
    flex: 0 1 auto;
    max-width: none;
}

.btn-primary {
    background-color: #007bff;
    color: white;
    white-space: nowrap;
}

.btn-primary:hover {
    background-color: #0056b3;
}

.btn-secondary {
    background-color: #6c757d;
    color: white;
    white-space: nowrap;
}

.btn-secondary:hover {
    background-color: #545b62;
}

.btn-outline {
    background-color: transparent;
    color: #6c757d;
    border: 1px solid #6c757d;
    white-space: nowrap;
}

.btn-outline:hover {
    background-color: #6c757d;
    color: white;
}

/* 响应式调整 */
@media (max-width: 768px) {
    .image-container {
        height: 350px;
    }
    
    .crop-wrapper {
        max-height: calc(100vh - 80px);
    }
    
    .control-area {
        padding: 10px 12px;
        max-width: 100%;
    }
    
    .zoom-slider-group {
        flex-wrap: nowrap;
        gap: 6px;
    }
    
    .zoom-slider {
        flex: 1;
        margin: 0;
        min-width: 80px;
    }
    
    .zoom-btn {
        width: 32px;
        height: 32px;
    }
    
    .action-buttons {
        gap: 8px;
    }
    
    .btn {
        width: 100%;
        max-width: none;
    }
}

@media (max-width: 480px) {
    .image-container {
        height: 300px;
    }
    
    .crop-overlay {
        border-width: 2px;
    }
    
    .control-area {
        padding: 8px 10px;
    }
    
    .zoom-slider-group {
        gap: 5px;
    }
    
    .zoom-btn {
        width: 28px;
        height: 28px;
        font-size: 14px;
    }
    
    .zoom-slider {
        min-width: 70px;
    }
}

@media (max-width: 360px) {
    .zoom-slider-group {
        gap: 4px;
    }
    
    .zoom-btn {
        width: 26px;
        height: 26px;
        font-size: 12px;
    }
    
    .zoom-slider {
        min-width: 50px;
    }
    
    .btn {
        padding: 6px 12px;
        font-size: 12px;
    }
}
</style>