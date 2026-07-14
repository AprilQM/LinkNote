<template>
    <Loading text="获取论坛帖子中" v-if="showLoading" />
    <div 
        v-show="!showLoading && initialLoadCompleted" 
        :class="['view', {
            'loading': showLoading,
        }]"
        ref="viewRef"
    >
        <div 
            class="container-wrapper"
            :style="{ minHeight: containerHeight + 'px', height: containerHeight + 'px' }"
            ref="containerRef"
        >
            <div
                v-for="(post, index) in postList"
                :key="post.id"
                :class="['post-item', {
                    'set-top': post.is_set_top,
                    'post-show': post.showContent,
                    'post-hide': !post.showContent,
                    'post-transition': post.useTransition
                }]"
                :style="{
                    width: itemWidth + 'px',
                    left: postPositions.get(post.id)?.left + 'px',
                    top: postPositions.get(post.id)?.top + 'px',
                    '--item-width': itemWidth + 'px',
                    '--item-left': (post.showContent ? (postPositions.get(post.id)?.left || -9999) : -9999) + 'px',
                    '--item-top': (post.showContent ? (postPositions.get(post.id)?.top || -9999) : -9999) + 'px'
                }"
                :ref="(el) => setPostRef(post.id, el)"
                @click="jumpToPage('/post/' + post.id)"
            >
                <img
                    :src="'/api/file/compressed/' + post.cover + '?max_size_kb=64'"
                    class="cover"
                    :data-id="post.id"
                    :data-type="'cover'"
                    :data-index="index"
                    ref="coverImages"
                    @load="(e) => onImageLoad(e, post.id)"
                    @error="(e) => onImageError(e, post.id)"
                    loading="lazy"
                />
                <p class="title" v-html="highlightTitle(post.title, post.match_index)"></p>
                <div class="post-info">
                    <div class="author">
                        <img
                            :src="post.authorAvatar"
                            class="author-avatar"
                            :data-id="post.id"
                            :data-type="'avatar'"
                            :data-index="index"
                            ref="avatarImages"
                            @load="(e) => onImageLoad(e, post.id)"
                            @error="(e) => onImageError(e, post.id)"
                            loading="lazy"
                        />
                        <span class="author-name">{{ post.author }}</span>
                    </div>
                    <div class="popularity">
                        <span class="iconfont icon-fire"></span>
                        <span class="popularity-score">{{ handlepopularityScoreOver(Math.floor(post.popularityScore >= 0 ? post.popularityScore : 0)) }}</span>
                    </div>
                </div>
            </div>
        </div>
        <span 
            style="width: 100%;
                    display: block;
                    text-align: center;
                    color: var(--primary-grey_2);
                    font-size: 14px;"
            v-if="!showLoading"
        >
        {{ underTipText }}</span>
    </div>
</template>

<script setup>
import Loading from "@/components/loading.vue";
// 图标
import { loadIconFont } from "@/utils/iconManager"
import "@/assets/icon/forum/iconfont.css";
loadIconFont('forum', '/src/assets/icon/forum/iconfont.css')
import { ref, onMounted, nextTick, watch, reactive, onUnmounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useUrlUtil } from "@/utils/urlUtil";
import { useTip } from "@/stores/useTipStore";
import { useSearch } from "@/stores/useSearchStore";
import { throttle } from "lodash";

const route = useRoute()
const router = useRouter()
const { jumpToPage, apiAjax } = useUrlUtil(route, router);
const Tip = useTip();
const Search = useSearch();

// 加载状态
const showLoading = ref(true);
const initialLoadCompleted = ref(false);
const hasMore = ref(true);
const isLoading = ref(false);
const isInitialLoad = ref(true); // 标记是否为初次加载

// 底部提示
const underTipText = ref("加载更多中");
let underTipTimer = null;

const MAX_COLUMNS = 6;
const MIN_COLUMNS = 2;
const MIN_ITEM_WIDTH = 155;

function startUnderTipAnimation() {
    if (underTipTimer) clearInterval(underTipTimer);
    const textList = ['加载更多中', '加载更多中.', '加载更多中..', '加载更多中...'];
    let i = 0;
    underTipTimer = setInterval(() => {
        underTipText.value = textList[i];
        i = (i + 1) % textList.length;
    }, 200);
}

function stopUnderTipAnimation(finalText = "暂无更多帖子") {
    if (underTipTimer) {
        clearInterval(underTipTimer);
        underTipTimer = null;
    }
    underTipText.value = finalText;
}

// 数据
const postList = reactive([]);
const skip = ref(0);
let pageSize = 20;

// refs & layout
const viewRef = ref(null);
const containerRef = ref(null);
const postItemRefs = ref(new Map());
const itemWidth = ref(MIN_ITEM_WIDTH);
const postPositions = ref(new Map());
const containerHeight = ref(0);

// 帖子图片加载状态跟踪
const postImageStatus = reactive(new Map());

let scrollHandler = null;
let resizeObserver = null;

// 清理函数
function cleanup() {
    if (resizeObserver) resizeObserver.disconnect();
    window.removeEventListener("resize", handleResize);
    if (scrollHandler && viewRef.value) {
        viewRef.value.removeEventListener('scroll', scrollHandler);
    }
    stopUnderTipAnimation();
}

// 初始化单个帖子的图片状态
function initPostImageStatus(postId) {
    if (!postImageStatus.has(postId)) {
        postImageStatus.set(postId, {
            coverLoaded: false,
            avatarLoaded: false,
            allImagesLoaded: false,
            loadPromise: null
        });
    }
    return postImageStatus.get(postId);
}

// 处理后续加载帖子的图片显示（带过渡）
function handleLaterPostShow(postId) {
    const status = postImageStatus.get(postId);
    if (!status || !status.coverLoaded || !status.avatarLoaded) return;

    const postIndex = postList.findIndex(p => p.id === postId);
    if (postIndex !== -1) {
        const post = postList[postIndex];
        if (!post.showContent) {
            post.showContent = true;
            post.useTransition = true;

            nextTick(() => {
                const el = postItemRefs.value.get(postId);
                if (el && post.renderedHeight === null) {
                    const height = el.getBoundingClientRect().height;
                    post.renderedHeight = Math.round(height);
                    calculateLayout();
                }
            });
        }
    }
}

function onImageLoad(event, postId) {
    const img = event.target;
    const type = img.dataset.type;
    if (!postId || !type) return;

    const status = initPostImageStatus(postId);
    if (type === 'cover') status.coverLoaded = true;
    else if (type === 'avatar') status.avatarLoaded = true;

    // 如果两张图片都已加载，标记为全部加载完成
    if (status.coverLoaded && status.avatarLoaded) {
        status.allImagesLoaded = true;
        // 如果是初始加载阶段，不需要立即显示，等待所有图片都加载完成
        // 如果是后续加载阶段，可以立即显示
        if (!isInitialLoad.value) {
            handleLaterPostShow(postId);
        }
    }
}

function onImageError(event, postId) {
    const img = event.target;
    const type = img.dataset.type;
    if (!postId || !type) return;

    const status = initPostImageStatus(postId);
    if (type === 'cover') status.coverLoaded = true;
    else if (type === 'avatar') status.avatarLoaded = true;

    // 即使图片加载失败，也标记为已加载状态
    if (status.coverLoaded && status.avatarLoaded) {
        status.allImagesLoaded = true;
        if (!isInitialLoad.value) {
            handleLaterPostShow(postId);
        }
    }
}

// 动态计算合适的 pageSize
function calculatePageSize() {
    if (!containerRef.value) return pageSize; // 默认回退

    const containerWidth = containerRef.value.clientWidth;
    if (containerWidth <= 0) return 20;

    // 计算列数（与 layout 逻辑一致）
    let columns = Math.floor(containerWidth / MIN_ITEM_WIDTH);
    columns = Math.max(MIN_COLUMNS, Math.min(MAX_COLUMNS, columns));

    // 估算每项高度（保守估计，含 padding/margin）
    const estimatedItemHeight = 280; // 根据你的 .post-item 实际高度调整

    // 获取视口高度（或父容器高度）
    const viewportHeight = window.innerHeight || document.documentElement.clientHeight;
    const viewPadding = 64; // 预留顶部/底部空间（如 header/footer）
    const availableHeight = viewportHeight - viewPadding;

    // 至少加载 1.5 屏的内容
    const rowsNeeded = Math.ceil((availableHeight * 1.5) / estimatedItemHeight);
    const totalItems = rowsNeeded * columns;

    // 限制最小和最大值
    const finalPageSize = Math.max(12, Math.min(60, totalItems));
    console.log(`🎯 动态 pageSize: ${finalPageSize} (列: ${columns}, 行: ${rowsNeeded})`);
    return finalPageSize;
}

function calculateLayout() {
    if (!containerRef.value || postList.length === 0) return;

    const availableWidth = containerRef.value.clientWidth;
    if (availableWidth <= 0) return;

    let columns = Math.floor(availableWidth / MIN_ITEM_WIDTH);
    columns = Math.max(MIN_COLUMNS, Math.min(MAX_COLUMNS, columns));
    const gap = 16;
    let idealWidth = (availableWidth - gap * (columns - 1)) / columns;
    idealWidth = Math.max(MIN_ITEM_WIDTH, Math.min(300, idealWidth));

    while (columns > 2) {
        const totalUsed = columns * idealWidth + gap * (columns - 1);
        if (totalUsed <= availableWidth + 1) break;
        columns--;
        idealWidth = (availableWidth - gap * (columns - 1)) / columns;
        idealWidth = Math.max(MIN_ITEM_WIDTH, Math.min(300, idealWidth));
    }

    itemWidth.value = idealWidth;
    const columnHeights = new Array(columns).fill(0);
    const positions = new Map();

    const getEstimatedHeight = (post) => {
        if (postItemRefs.value.has(post.id)) {
            const el = postItemRefs.value.get(post.id);
            if (el && el.offsetHeight > 0) return el.offsetHeight;
        }
        return 250;
    };

    for (let i = 0; i < postList.length; i++) {
        const post = postList[i];
        const height = getEstimatedHeight(post);

        let left, top;
        if (i < columns) {
            left = i * (idealWidth + gap);
            top = 0;
            columnHeights[i] = height;
        } else {
            const minIndex = columnHeights.indexOf(Math.min(...columnHeights));
            left = minIndex * (idealWidth + gap);
            top = columnHeights[minIndex] + gap;
            columnHeights[minIndex] = top + height;
        }

        positions.set(post.id, { left: Math.round(left), top: Math.round(top) });
    }

    postPositions.value = positions;
    containerHeight.value = Math.max(...columnHeights);

    if (containerRef.value) {
        containerRef.value.style.minHeight = containerHeight.value + "px";
        containerRef.value.style.height = containerHeight.value + "px";
    }
}

// 滚动与监听
function initResizeObserver() {
    if (!containerRef.value) return;
    if (resizeObserver) resizeObserver.disconnect();
    if (window.ResizeObserver) {
        resizeObserver = new ResizeObserver(() => calculateLayout());
        resizeObserver.observe(containerRef.value);
    }
}

function initScrollListener() {
    if (scrollHandler && viewRef.value) {
        viewRef.value.removeEventListener('scroll', scrollHandler);
    }
    scrollHandler = throttle(() => {
        if (!isLoading.value && viewRef.value) {
            const { scrollTop, clientHeight, scrollHeight } = viewRef.value;
            if (scrollHeight - scrollTop - clientHeight <= 300 && scrollTop > 0) {
                loadMorePosts();
            }
        }
    }, 200);
    if (viewRef.value) {
        viewRef.value.addEventListener('scroll', scrollHandler, { passive: true });
    }
}

// 加载更多
async function loadMorePosts() {
    if (isLoading.value || !hasMore.value) return;
    isLoading.value = true;

    try {
        await getPost();
    } catch (error) {
        console.error('❌ 加载失败:', error);
        stopUnderTipAnimation("加载失败，请重试");
        setTimeout(() => {
            if (hasMore.value) startUnderTipAnimation();
        }, 1500);
    } finally {
        isLoading.value = false;
    }
}

// 获取帖子
async function getPost() {
    return new Promise((resolve, reject) => {
        // 首次加载时使用更大的limit，确保能获取所有帖子
        const requestLimit = isInitialLoad.value ? 100 : pageSize;
        
        apiAjax(
            "GET",
            "/api/post/list",
            { skip: skip.value, limit: requestLimit, query: Search.query },
            async function (res) {
                const newPosts = res.data.posts || [];
                console.log(`📥 收到帖子: ${newPosts.length} 个, total: ${res.data.total}, skip: ${skip.value}, limit: ${requestLimit}`);

                if (newPosts.length === 0) {
                    hasMore.value = false;
                    stopUnderTipAnimation("暂无更多帖子");
                    console.log(`📊 当前 postList 数量: ${postList.length}`);
                    resolve();
                    return;
                }

                const existingIds = new Set(postList.map(p => p.id));
                const uniqueNewPosts = newPosts.filter(post => !existingIds.has(post.id));
                console.log(`📊 去重后新增: ${uniqueNewPosts.length} 个 (原有: ${postList.length})`);
                const postsWithStatus = uniqueNewPosts.map(post => ({
                    ...post,
                    showContent: false,
                    useTransition: !isInitialLoad.value,
                    renderedHeight: null
                }));

                if (postsWithStatus.length === 0) {
                    resolve();
                    return;
                }

                postList.push(...postsWithStatus);
                skip.value += newPosts.length;

                const total = res.data.total || 0;
                if (skip.value >= total) {
                    hasMore.value = false;
                    stopUnderTipAnimation("暂无更多帖子");
                } else {
                    hasMore.value = true;
                    startUnderTipAnimation();
                }

                if (postList.length > newPosts.length) {
                    await nextTick();
                    await nextTick();

                    await new Promise(resolve => setTimeout(resolve, 100));

                    for (const post of newPosts) {
                        initPostImageStatus(post.id);
                    }

                    for (const post of newPosts) {
                        post.showContent = true;
                    }

                    await nextTick();
                    await nextTick();

                    updateLayout().then(() => {
                        setTimeout(() => resolve(), 50);
                    }).catch(reject);
                } else {
                    renderUI().then(resolve).catch(reject);
                }
            },
            function (err) {
                console.error('❌ API请求失败:', err);
                Tip.addTip("error", "获取帖子失败，请稍后再试");
                reject(err);
            }
        );
    });
}

async function renderUI() {

    if (postList.length === 0) {
        showLoading.value = false;
        initialLoadCompleted.value = true;
        return;
    }

    console.log(`🎨 renderUI 开始: postList.length=${postList.length}, pageSize=${pageSize}`);

    await nextTick();

    // 首次加载时，处理所有已加载的帖子，而不是只处理 pageSize 个
    const initialPosts = postList.slice(0, postList.length);

    console.log(`🎨 initialPosts 数量: ${initialPosts.length}`);

    await nextTick();


    // 步骤1: 使用Image对象预加载所有图片
    const preloadPromises = [];
    const loadedImages = new Map(); // 缓存已加载的图片

    for (const post of initialPosts) {
        const status = initPostImageStatus(post.id);
        
        // 封面图片预加载
        if (post.cover) {
            const coverPromise = new Promise((resolve) => {
                const img = new Image();
                img.onload = () => {
                    status.coverLoaded = true;
                    loadedImages.set(`cover-${post.id}`, img); // 缓存
                    resolve();
                };
                img.onerror = () => {
                    console.warn(`❌ 封面加载失败: ${post.id}`);
                    status.coverLoaded = true; // 即使失败也标记为已加载
                    resolve();
                };
                img.src = `/api/file/compressed/${post.cover}?max_size_kb=64`;
            });
            preloadPromises.push(coverPromise);
        }
        
        // 头像图片预加载
        if (post.authorAvatar) {
            const avatarPromise = new Promise((resolve) => {
                const img = new Image();
                img.onload = () => {
                    status.avatarLoaded = true;
                    loadedImages.set(`avatar-${post.id}`, img); // 缓存
                    resolve();
                };
                img.onerror = () => {
                    console.warn(`❌ 头像加载失败: ${post.id}`);
                    status.avatarLoaded = true; // 即使失败也标记为已加载
                    resolve();
                };
                img.src = post.authorAvatar;
            });
            preloadPromises.push(avatarPromise);
        }
    }

    // 步骤3: 等待所有图片预加载完成
    try {
        await Promise.allSettled(preloadPromises);
        
        // 添加额外延迟确保浏览器完成处理
        await new Promise(resolve => setTimeout(resolve, 100));
    } catch (e) {
        console.warn('⚠️ 图片预加载异常:', e);
    }

    // 步骤4: 现在可以安全地显示帖子内容
    console.log(`🎨 步骤4: 开始显示帖子内容`);
    for (const post of initialPosts) {
        console.log(`🎨 帖子 ${post.id}: showContent=${post.showContent} -> true`);
        post.showContent = true;
        post.useTransition = false;
    }

    await nextTick(); // 确保DOM更新
    
    // 步骤5: 获取真实高度
    const realHeights = new Map();
    let allHaveHeight = true;
    
    for (const post of initialPosts) {
        const el = postItemRefs.value.get(post.id);
        if (el) {
            // 强制触发重排
            const height = el.offsetHeight || 250;
            realHeights.set(post.id, height);
            post.renderedHeight = height;
            
            // 立即设置图片src（预加载的图片现在应该很快显示）
            const coverImg = el.querySelector('img[data-type="cover"]');
            const avatarImg = el.querySelector('img[data-type="avatar"]');
            
            if (coverImg && loadedImages.has(`cover-${post.id}`)) {
                // 如果已经预加载，直接设置src
                const img = loadedImages.get(`cover-${post.id}`);
                if (img.complete) {
                    coverImg.src = img.src;
                }
            }
            
            if (avatarImg && loadedImages.has(`avatar-${post.id}`)) {
                // 如果已经预加载，直接设置src
                const img = loadedImages.get(`avatar-${post.id}`);
                if (img.complete) {
                    avatarImg.src = img.src;
                }
            }
        } else {
            realHeights.set(post.id, 250);
            allHaveHeight = false;
        }
    }

    if (!allHaveHeight) {
        console.warn('⚠️ 部分帖子元素未找到，使用默认高度');
    }

    // 步骤6: 计算最终布局
    await nextTick();
    calculateLayoutWithRealHeights(realHeights);
    
    // 步骤7: 再次等待一小段时间确保布局稳定
    await new Promise(resolve => setTimeout(resolve, 100));

    // 步骤8: 检查所有图片是否都已加载完成
    const allInitialImagesLoaded = initialPosts.every(post => {
        const status = postImageStatus.get(post.id);
        return status && status.allImagesLoaded;
    });

    console.log(`📊 renderUI 完成: 处理了 ${initialPosts.length} 个帖子, 总共 ${postList.length} 个帖子`);

    if (allInitialImagesLoaded && !initialLoadCompleted.value) {
        showLoading.value = false;
        initialLoadCompleted.value = true;
        isInitialLoad.value = false;

        // 设置监听器
        setTimeout(() => {
            window.addEventListener("resize", handleResize);
            initResizeObserver();
            initScrollListener();
        }, 100);
    } else {
        
        // 设置超时机制，防止无限等待
        const timeoutPromise = new Promise(resolve => {
            setTimeout(() => {
                console.log('⏰ 图片加载超时，强制显示内容');
                showLoading.value = false;
                initialLoadCompleted.value = true;
                isInitialLoad.value = false;
                resolve();
            }, 8000); // 8秒超时
        });

        // 等待图片加载完成或超时
        await Promise.race([
            new Promise(resolve => {
                // 监听图片加载完成
                const checkInterval = setInterval(() => {
                    const allLoaded = initialPosts.every(post => {
                        const status = postImageStatus.get(post.id);
                        return status && status.allImagesLoaded;
                    });
                    if (allLoaded) {
                        clearInterval(checkInterval);
                        showLoading.value = false;
                        initialLoadCompleted.value = true;
                        isInitialLoad.value = false;
                        resolve();
                    }
                }, 100);
            }),
            timeoutPromise
        ]);

        // 设置监听器
        setTimeout(() => {
            window.addEventListener("resize", handleResize);
            initResizeObserver();
            initScrollListener();
        }, 100);
    }
}

function calculateLayoutWithRealHeights(realHeights) {
    if (!containerRef.value || postList.length === 0) return;

    const availableWidth = containerRef.value.clientWidth;
    if (availableWidth <= 0) return;

    let columns = Math.floor(availableWidth / MIN_ITEM_WIDTH);
    columns = Math.max(MIN_COLUMNS, Math.min(MAX_COLUMNS, columns));
    const gap = 16;
    let idealWidth = (availableWidth - gap * (columns - 1)) / columns;
    idealWidth = Math.max(MIN_ITEM_WIDTH, Math.min(300, idealWidth));

    while (columns > 2) {
        const totalUsed = columns * idealWidth + gap * (columns - 1);
        if (totalUsed <= availableWidth + 1) break;
        columns--;
        idealWidth = (availableWidth - gap * (columns - 1)) / columns;
        idealWidth = Math.max(MIN_ITEM_WIDTH, Math.min(300, idealWidth));
    }

    itemWidth.value = idealWidth;
    const columnHeights = new Array(columns).fill(0);
    const positions = new Map();

    for (let i = 0; i < postList.length; i++) {
        const post = postList[i];
        // 使用真实高度（优先）或默认 250
        const height = realHeights?.get(post.id) || post.renderedHeight || 250;

        let left, top;
        if (i < columns) {
            left = i * (idealWidth + gap);
            top = 0;
            columnHeights[i] = height;
        } else {
            const minIndex = columnHeights.indexOf(Math.min(...columnHeights));
            left = minIndex * (idealWidth + gap);
            top = columnHeights[minIndex] + gap;
            columnHeights[minIndex] = top + height;
        }

        positions.set(post.id, { left: Math.round(left), top: Math.round(top) });
    }

    postPositions.value = positions;
    containerHeight.value = Math.max(...columnHeights);

    if (containerRef.value) {
        containerRef.value.style.minHeight = containerHeight.value + "px";
        containerRef.value.style.height = containerHeight.value + "px";
    }
}

async function updateLayout() {
    await nextTick();
    await new Promise(resolve => setTimeout(resolve, 0));
    calculateLayout();
}

function handleResize() {
    calculateLayout();
}

// 生命周期
onMounted(async () => {
    try {
        pageSize = calculatePageSize() + 5;
        await getPost();
    } catch (error) {
        console.error('❌ 组件初始化失败:', error);
        // 即使失败也要显示内容
        showLoading.value = false;
        initialLoadCompleted.value = true;
    }
});

onUnmounted(() => cleanup());

watch(() => viewRef.value, (newView) => {
    if (newView && initialLoadCompleted.value) initScrollListener();
}, { flush: 'post' });

function setPostRef(postId, el) {
    if (el) {
        postItemRefs.value.set(postId, el);
    }
}

defineExpose({
    testLoadMore() {
        console.log('测试加载更多', { hasMore: hasMore.value, isLoading: isLoading.value });
        if (hasMore.value && !isLoading.value) loadMorePosts();
    },
});

function handlepopularityScoreOver(popularityScore) {
    if (popularityScore <= 99) {
        return popularityScore
    }
    return '99+';
}

const highlightTitle = (title, matchIndex) => {
    if (!matchIndex || !Array.isArray(matchIndex) || matchIndex.length === 0) {
        return title;
    }

    // 合并重叠或相邻的区间
    const merged = matchIndex.sort((a, b) => a[0] - b[0]).reduce((acc, [start, end]) => {
        if (acc.length === 0) {
            return [[start, end]];
        }
        const last = acc[acc.length - 1];
        if (start <= last[1]) {
            // 重叠或相邻，合并
            last[1] = Math.max(last[1], end);
        } else {
            acc.push([start, end]);
        }
        return acc;
    }, []);

    let result = title;
    // 从后往前处理，避免索引变化影响
    merged.sort((a, b) => b[0] - a[0]).forEach(([start, end]) => {
        const before = result.slice(0, start);
        const matched = result.slice(start, end);
        const after = result.slice(end);
        result = `${before}<span class="highlight-keyword">${matched}</span>${after}`;
    });

    return result;
};

</script>

<style scoped>
*,
*::before,
*::after {
    box-sizing: border-box;
}


.view {
    width: 100%;
    height: 100%;
    overflow: auto;
    position: relative;
}
.view:not(.loading){
    animation: show-content 0.3s ease-in-out;
}
@keyframes show-content {
    0%{
        opacity: 0;
        transform: translateY(12px);
    }
    100%{
        opacity: 1;
        transform: translateY(0);
    }
}
.container-wrapper {
    width: calc(100% - 16px);
    margin: 8px;
    position: relative;
    padding: 0;
    overflow: visible;
}

.post-item {
    position: absolute;
    border-radius: 8px;
    background-color: #fff;
    box-shadow: 0 0 8px var(--primary-shadow);
    display: flex;
    flex-direction: column;
    padding: 6px;
    overflow: hidden;
    cursor: pointer;
    transition: opacity 0.5s ease, visibility 0.5s ease, transform 0.5s ease, box-shadow 0.2s ease;
}

.post-item:hover {
    transform: translateY(-4px);
    box-shadow: 0 4px 12px var(--primary-shadow);
}

.cover {
    width: 100%;
    height: auto;
    border-radius: 4px;
    margin-bottom: 8px;
    display: block;
    background-color: #f5f5f5;
    max-height: 480px;
}

.title {
    width: 100%;
    font-size: 13px;
    margin: 0 0 12px 0;
    word-break: break-word;
    line-height: 1.4;
    min-height: 2.2em;
    overflow: hidden;
    display: -webkit-box;
    -webkit-box-orient: vertical;
}

.post-info {
    display: flex;
    align-items: center;
    height: 24px;
    position: relative;
}

.author {
    display: flex;
    align-items: center;
    position: absolute;
    left: 0;
}

.author-avatar {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    border: 1px solid var(--primary-grey_4);
    background-color: #f5f5f5;
}

.author-name {
    font-size: 14px;
    margin-left: 8px;
    color: var(--primary-grey_2);
}

.popularity {
    display: flex;
    align-items: center;
    position: absolute;
    right: 4px;
    color: #ff6b6b;
}

.popularity-score {
    margin-left: 2px;
    font-weight: bold;
}

.set-top::after{
    content: "置顶";
    font-size: 12px;
    position: absolute;
    top: 12px;
    right: 12px;
    color: #fff;
    background-color: var(--primary-grey_2);
    border-radius: 3px;
    padding: 2px 4px;
    display: block;
    box-shadow: 0 0 1px var(--primary-shadow);
}

/* 初始加载的帖子：直接显示/隐藏，不使用过渡 */
.post-item:not(.post-transition).post-show {
    opacity: 1;
    visibility: visible;
}

.post-item:not(.post-transition).post-hide {
    opacity: 0;
    visibility: hidden;
    pointer-events: none;
}

/* 后续加载的帖子：使用过渡动画 */
.post-item.post-transition.post-show {
    opacity: 1;
    visibility: visible;
    transition: opacity 0.5s ease, visibility 0.5s ease, transform 0.5s ease, box-shadow 0.2s ease;
}

.post-item.post-transition.post-hide {
    opacity: 0;
    transition: opacity 0.5s ease, visibility 0.5s ease;
}

/* 初始加载时，整个容器隐藏 */
.container-wrapper:has(.post-item:not(.post-transition).post-hide:first-child) {
    opacity: 0.01;
}

.container-wrapper:not(:has(.post-item:not(.post-transition).post-hide:first-child)) {
    opacity: 1;
    transition: opacity 0.3s ease;
}

:deep(.highlight-keyword) {
    transform: scale(1.1);
    color: var(--primary-blue_2);
}

</style>