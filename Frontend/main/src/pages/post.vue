<template>
    <Loading text="渲染帖子中" v-if="showLoading" />
    <div v-else class="bg" :style="{
        '--bg-color': '#fff'
    }">
        <div class="view">
            <div class="post-info">
                <span class="title">{{ postData.post.content.postTitle }}</span>
                <div class="author">
                <img 
                    :src="postData.author.avatar" 
                    :alt="postData.author.username" 
                    @click="jumpToPage('/user_space/' + postData.author.id)"
                    ref="authorAvatar"
                />
                <span @click="jumpToPage('/user_space/' + postData.author.id)">{{ postData.author.username }}</span>
                <div>
                    <LevelSVG :experience="postData.author.experience"></LevelSVG>
                </div>
                </div>
            </div>
            <div class="content">
                <div 
                    v-for="component in postData.post.content.componentList" 
                    :key="component.id"
                    class="component-item"
                >
                    <div 
                        v-if="component.type === 'paragraph'"
                        :class="[
                            'hover-layer',
                            {
                                'hover-bigger': component.effect.hover['bigger'],
                                'hover-smaller': component.effect.hover['smaller'],
                                'hover-upper': component.effect.hover['upper'],
                                'hover-downer': component.effect.hover['downer'],
                                'hover-lefter': component.effect.hover['lefter'],
                                'hover-righter': component.effect.hover['righter'],
                                'hover-opacity_50': component.effect.hover['opacity_50'],
                                'hover-opacity_0': component.effect.hover['opacity_0'],
                                'hover-rotate_45': component.effect.hover['rotate_45'],
                                'hover-rotate_45_reverse': component.effect.hover['rotate_45_reverse'],
                                'hover-rotate_90': component.effect.hover['rotate_90'],
                                'hover-rotate_90_reverse': component.effect.hover['rotate_90_reverse'],
                                'hover-rotate_180': component.effect.hover['rotate_180'],
                                'hover-rotate_180_reverse': component.effect.hover['rotate_180_reverse'],
                                'hover-rotate_360': component.effect.hover['rotate_360'],
                                'hover-rotate_360_reverse': component.effect.hover['rotate_360_reverse'],
                            },
                        ]"
                        :style="{
                            width: component.style['style-width'] + '%',
                            margin: component.style['style-margin'],
                            padding: component.style['style-padding'],
                            backgroundColor: component.style['style-background_color'],
                            '--hover-duration': component.effect['effect-hover_duration'] + 's',
                        }"
                    >
                        <div
                            :class="[
                                'animation-layer',
                                'animation-' + component.effect['effect-animation']
                            ]"
                            :style="{
                                borderRadius: component.style['style-border_radius'] + 'px',
                                '--shadow': component.style['style-box_shadow'] ? '5px' : '0',
                                '--animation-duration': component.effect['effect-animation_duration'] + 's',
                            }"
                        >
                            <p :style="{
                                whiteSpace: 'pre-line',
                                color: component.style['style-color'],
                                fontSize: component.style['style-font_size'] + 'px',
                                fontStyle: component.style['style-font_style'],
                                fontFamily: component.style['style-font_family'],
                                fontWeight: component.style['style-font_weight'],
                                textShadow: component.style['style-text_shadow'] ? '0 0 5px var(--primary-shadow)' : 'none',
                                textDecoration: component.style['style-underline'] ? 'underline' : 'none',
                            }">
                                {{ (component.content['content-start_space'] ? '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;' : '') + component.content['content-paragraph'].replace(/ /g, '&nbsp;') }}
                            </p>
                        </div>
                    </div>

                    <div 
                        v-else-if="component.type === 'link'"
                        :class="[
                            'hover-layer',
                            {
                                'hover-bigger': component.effect.hover['bigger'],
                                'hover-smaller': component.effect.hover['smaller'],
                                'hover-upper': component.effect.hover['upper'],
                                'hover-downer': component.effect.hover['downer'],
                                'hover-lefter': component.effect.hover['lefter'],
                                'hover-righter': component.effect.hover['righter'],
                                'hover-opacity_50': component.effect.hover['opacity_50'],
                                'hover-opacity_0': component.effect.hover['opacity_0'],
                                'hover-rotate_45': component.effect.hover['rotate_45'],
                                'hover-rotate_45_reverse': component.effect.hover['rotate_45_reverse'],
                                'hover-rotate_90': component.effect.hover['rotate_90'],
                                'hover-rotate_90_reverse': component.effect.hover['rotate_90_reverse'],
                                'hover-rotate_180': component.effect.hover['rotate_180'],
                                'hover-rotate_180_reverse': component.effect.hover['rotate_180_reverse'],
                                'hover-rotate_360': component.effect.hover['rotate_360'],
                                'hover-rotate_360_reverse': component.effect.hover['rotate_360_reverse'],
                            },
                        ]"
                        :style="{
                            width: component.style['style-width'] + '%',
                            margin: component.style['style-margin'],
                            backgroundColor: component.style['style-background_color'],
                            borderRadius: component.style['style-border_radius'] + 'px',
                            '--shadow': component.style['style-box_shadow'] ? '5px' : '0',
                            '--hover-duration': component.effect['effect-hover_duration'] + 's',
                        }"
                    >
                        <div
                            :class="[
                                'animation-layer',
                                'animation-' + component.effect['effect-animation']
                            ]"
                            :style="{
                                borderRadius: component.style['style-border_radius'] + 'px',
                                '--shadow': component.style['style-box_shadow'] ? '5px' : '0',
                                '--animation-duration': component.effect['effect-animation_duration'] + 's',
                            }"
                        >
                            <a 
                                class="link-component",
                                :href="sanitizeUrl(component.content['content-link'])"
                                target="_blank"
                                :style="{
                                    textDecoration: component.style['style-underline'] ? 'underline' : 'none'
                                }"
                            >
                                <img src="@/assets/image/create/link.svg">
                                <p :style="{
                                    color: component.style['style-color'],
                                    fontSize: component.style['style-font_size'] + 'px',
                                    fontStyle: component.style['style-font_style'],
                                    fontFamily: component.style['style-font_family'],
                                    fontWeight: component.style['style-font_weight'],
                                    textShadow: component.style['style-text_shadow'] ? '0 0 5px var(--primary-shadow)' : 'none',
                                    textDecoration: component.style['style-underline'] ? 'underline' : 'none'
                                }">
                                    {{ abbreviate(component.content['content-paragraph'], component.content['content-max_length']) }}
                                </p>
                            </a>
                        </div>
                    </div>

                    <div 
                        v-else-if="component.type === 'file'"
                        :class="[
                            'hover-layer',
                            {
                                'hover-bigger': component.effect.hover['bigger'],
                                'hover-smaller': component.effect.hover['smaller'],
                                'hover-upper': component.effect.hover['upper'],
                                'hover-downer': component.effect.hover['downer'],
                                'hover-lefter': component.effect.hover['lefter'],
                                'hover-righter': component.effect.hover['righter'],
                                'hover-opacity_50': component.effect.hover['opacity_50'],
                                'hover-opacity_0': component.effect.hover['opacity_0'],
                                'hover-rotate_45': component.effect.hover['rotate_45'],
                                'hover-rotate_45_reverse': component.effect.hover['rotate_45_reverse'],
                                'hover-rotate_90': component.effect.hover['rotate_90'],
                                'hover-rotate_90_reverse': component.effect.hover['rotate_90_reverse'],
                                'hover-rotate_180': component.effect.hover['rotate_180'],
                                'hover-rotate_180_reverse': component.effect.hover['rotate_180_reverse'],
                                'hover-rotate_360': component.effect.hover['rotate_360'],
                                'hover-rotate_360_reverse': component.effect.hover['rotate_360_reverse'],
                            },
                        ]"
                        :style="{
                            width: component.style['style-width'] + '%',
                            margin: component.style['style-margin'],
                            backgroundColor: component.style['style-background_color'],
                            borderRadius: component.style['style-border_radius'] + 'px',
                            '--shadow': component.style['style-box_shadow'] ? '5px' : '0',
                            '--hover-duration': component.effect['effect-hover_duration'] + 's',
                        }"
                    >
                        <div
                            :class="[
                                'animation-layer',
                                'animation-' + component.effect['effect-animation']
                            ]"
                            :style="{
                                borderRadius: component.style['style-border_radius'] + 'px',
                                '--shadow': component.style['style-box_shadow'] ? '5px' : '0',
                                '--animation-duration': component.effect['effect-animation_duration'] + 's',
                            }"
                        >
                            <a 
                                class="file-component" 
                                :href="'/api/file/' + component.content['web_id']"
                                target="_blank"
                                :style="{
                                    textDecoration: component.style['style-underline'] ? 'underline' : 'none'
                                }"
                            >
                                <img src="@/assets/image/create/file.svg">
                                <p :style="{
                                    color: component.style['style-color'],
                                    fontSize: component.style['style-font_size'] + 'px',
                                    fontStyle: component.style['style-font_style'],
                                    fontFamily: component.style['style-font_family'],
                                    fontWeight: component.style['style-font_weight'],
                                    textShadow: component.style['style-text_shadow'] ? '0 0 5px var(--primary-shadow)' : 'none',
                                    textDecoration: component.style['style-underline'] ? 'underline' : 'none'
                                }">
                                    {{ abbreviate(component.content['content-filename'], component.content['content-max_length']) }}
                                </p>
                            </a>
                        </div>
                    </div>

                    <div 
                        v-else-if="component.type === 'image'"
                        :class="[
                            'hover-layer',
                            {
                                'hover-bigger': component.effect.hover['bigger'],
                                'hover-smaller': component.effect.hover['smaller'],
                                'hover-upper': component.effect.hover['upper'],
                                'hover-downer': component.effect.hover['downer'],
                                'hover-lefter': component.effect.hover['lefter'],
                                'hover-righter': component.effect.hover['righter'],
                                'hover-opacity_50': component.effect.hover['opacity_50'],
                                'hover-opacity_0': component.effect.hover['opacity_0'],
                                'hover-rotate_45': component.effect.hover['rotate_45'],
                                'hover-rotate_45_reverse': component.effect.hover['rotate_45_reverse'],
                                'hover-rotate_90': component.effect.hover['rotate_90'],
                                'hover-rotate_90_reverse': component.effect.hover['rotate_90_reverse'],
                                'hover-rotate_180': component.effect.hover['rotate_180'],
                                'hover-rotate_180_reverse': component.effect.hover['rotate_180_reverse'],
                                'hover-rotate_360': component.effect.hover['rotate_360'],
                                'hover-rotate_360_reverse': component.effect.hover['rotate_360_reverse'],
                            },
                        ]"
                        :style="{
                            width: component.style['style-width'] + '%',
                            margin: component.style['style-margin'],
                            padding: component.style['style-padding'],
                            backgroundColor: component.style['style-background_color'],
                            borderRadius: component.style['style-border_radius'] + 'px',
                            '--shadow': component.style['style-box_shadow'] ? '5px' : '0',
                            '--hover-duration': component.effect['effect-hover_duration'] + 's',
                        }"
                    >
                        <div
                            :class="[
                                'animation-layer',
                                'animation-' + component.effect['effect-animation']
                            ]"
                            :style="{
                                borderRadius: component.style['style-border_radius'] + 'px',
                                '--shadow': component.style['style-box_shadow'] ? '5px' : '0',
                                '--animation-duration': component.effect['effect-animation_duration'] + 's',
                            }"
                        >
                            <div class="image-component">
                                <img 
                                    :src="'/api/file/' + component.content['web_id']"
                                    :alt="abbreviate(component.content['content-filename'], component.content['content-max_length'])"
                                >
                            </div>
                        </div>
                    </div>

                    <div 
                        v-else-if="component.type === 'video'"
                        :class="[
                            'hover-layer',
                            {
                                'hover-bigger': component.effect.hover['bigger'],
                                'hover-smaller': component.effect.hover['smaller'],
                                'hover-upper': component.effect.hover['upper'],
                                'hover-downer': component.effect.hover['downer'],
                                'hover-lefter': component.effect.hover['lefter'],
                                'hover-righter': component.effect.hover['righter'],
                                'hover-opacity_50': component.effect.hover['opacity_50'],
                                'hover-opacity_0': component.effect.hover['opacity_0'],
                                'hover-rotate_45': component.effect.hover['rotate_45'],
                                'hover-rotate_45_reverse': component.effect.hover['rotate_45_reverse'],
                                'hover-rotate_90': component.effect.hover['rotate_90'],
                                'hover-rotate_90_reverse': component.effect.hover['rotate_90_reverse'],
                                'hover-rotate_180': component.effect.hover['rotate_180'],
                                'hover-rotate_180_reverse': component.effect.hover['rotate_180_reverse'],
                                'hover-rotate_360': component.effect.hover['rotate_360'],
                                'hover-rotate_360_reverse': component.effect.hover['rotate_360_reverse'],
                            },
                        ]"
                        :style="{
                            width: component.style['style-width'] + '%',
                            margin: component.style['style-margin'],
                            padding: component.style['style-padding'],
                            backgroundColor: component.style['style-background_color'],
                            borderRadius: component.style['style-border_radius'] + 'px',
                            '--shadow': component.style['style-box_shadow'] ? '5px' : '0',
                            '--hover-duration': component.effect['effect-hover_duration'] + 's',
                        }"
                    >
                        <div
                            :class="[
                                'animation-layer',
                                'animation-' + component.effect['effect-animation']
                            ]"
                            :style="{
                                borderRadius: component.style['style-border_radius'] + 'px',
                                '--shadow': component.style['style-box_shadow'] ? '5px' : '0',
                                '--animation-duration': component.effect['effect-animation_duration'] + 's',
                            }"
                        >
                            <div class="video-component">
                                <video 
                                    :src="'/api/file/' + component.content['web_id']"
                                    controls
                                ></video>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        <div class="relation">
            <div class="login-tip" v-if="!User.is_authenticated">
                请先登录再操作
            </div>
            <div class="function-btns" v-if="User.is_authenticated">
                <div>
                    <button :class="['iconfont', 'icon-like', {
                        'relation-exist': isLike
                    }]" @click="create_relation(1)"></button>
                    <span class="relation-count" v-show="likeCount !== -1">{{ likeCount }}</span>
                    <div class="spinner-border" role="status" v-show="likeCount === -1"></div>
                </div>
                <div>
                    <button :class="['iconfont', 'icon-dislike', {
                        'relation-exist': isDislike
                    }]" @click="create_relation(2)"></button>
                    <span class="relation-count" v-show="dislikeCount !== -1">{{ dislikeCount }}</span>
                    <div class="spinner-border" role="status" v-show="dislikeCount === -1"></div>
                </div>
                <div>
                    <span :class="['iconfont', 'icon-liulanliang', {
                        'relation-exist': isView
                    }]"></span>
                    <span class="relation-count" v-show="viewCount !== -1">{{ viewCount }}</span>
                    <div class="spinner-border" role="status" v-show="viewCount === -1"></div>
                </div>
                <div>
                    <span :class="['iconfont', 'icon-comment', {
                        'relation-exist': isComment
                    }]"></span>
                    <span class="relation-count" v-show="commentCount !== -1">{{ commentCount }}</span>
                    <div class="spinner-border" role="status" v-show="commentCount === -1"></div>
                </div>
            </div>
            <div class="create-comment" v-if="User.is_authenticated">
                <div class="user-info">
                    <img :src="User.avatar">
                    <span>{{ User.username }}</span>
                </div>
                <div class="write-comment">
                    <textarea placeholder="来点有趣的想法吧！" v-model="commentText"></textarea>
                    <div>
                        <button @click="createComment(0, 0)">发布</button>
                    </div>
                </div>
            </div>
        </div>
        <div class="comment-list">
            <div 
                v-for="(comment, index) in commentList" 
                :key="comment.id"
                class="comment-item"
                :data-comment-id="comment.id"
            >
                <div class="commenter" @click="jumpToPage('/user_space/' + comment.author.id)">
                    <img :src="comment.author.avatar">
                    <span>{{ comment.author.username }}</span>
                    <div class="experience">
                        <LevelSVG :experience="comment.author.experience" />
                    </div>
                    <i v-if="postData.author.username === comment.author.username" class="post-author-tip">帖主</i>
                </div>
                <p>
                    {{ comment.content }}
                </p>
                <div :class="['comment-function', {
                    'can-reply' : User.is_authenticated && !User.is_ban
                }]">
                    <button @click="toggleChildrenComments(comment)" v-if="comment.children.length > 0">
                        {{ comment.showChildren ? '收起回复' : '查看回复' }}
                    </button>
                    <button @click="toggleReplyComment(comment)">
                        {{ comment.showReply ? '回复' : '回复' }}
                    </button>
                    <button v-if="User.username === comment.author.username || User.is_admin" @click="deleteComment(comment.id)">删除</button>
                </div>
                <span class="comment-time">{{ comment.create_at }}</span>
                <div :class="['children-list',
                    {
                        'unfold': comment.showChildren && comment.children.length > 0
                    }
                ]" v-if="comment.children.length > 0">
                    <div 
                        v-for="child in comment.children" 
                        :key="child.id"
                        class="child-comment-item"
                    >
                        <div class="commenter" @click="jumpToPage('/user_space/' + child.author.id)">
                            <img :src="child.author.avatar">
                            <span>{{ child.author.username }}</span>
                            <div class="experience">
                                <LevelSVG :experience="child.author.experience" />
                            </div>
                            <i v-if="postData.author.username === child.author.username" class="post-author-tip">帖主</i>
                        </div>
                        <p>
                            <span v-if="child.reply_to_username" class="reply-to">@{{ child.reply_to_username }} </span>
                            {{ child.content }}
                        </p>
                        <div :class="['comment-function', {
                            'can-reply' : User.is_authenticated && !User.is_ban
                        }]">
                            <button @click="replyToChildComment(comment, child)">
                                {{ comment.replyToChildId === child.id ? '取消回复' : '回复' }}
                            </button>
                            <!-- 添加删除二级评论按钮 -->
                            <button v-if="User.username === child.author.username || User.is_admin" 
                                    @click="deleteChildComment(comment, child)">
                                删除
                            </button>
                        </div>
                        <span class="comment-time">{{ child.create_at }}</span>
                    </div>
                </div>
                <div class="reply-tip" v-if="comment.showReply && comment.replyToUsername">
                    <span>回复 @{{ comment.replyToUsername }}</span>
                </div>
                <div :class="['reply',
                    {
                        'unfold': comment.showReply
                    }
                ]" :id="'reply-' + comment.id">
                    <img :src="User.avatar">
                    <textarea 
                        v-model="comment.commentText"
                        :placeholder="comment.replyToUsername ? '回复 @' + comment.replyToUsername : '输入回复内容...'"
                        :ref="el => setReplyTextareaRef(comment.id, el)"
                    ></textarea>
                    <button @click="submitCommentReply(comment)">发布</button>
                </div>
                <hr>
            </div>
            <span v-show="commentList.length === 0" class="no-comment-tip">此帖子还没有评论</span>
        </div>

        <div class="pagination" v-if="totalPages > 0">
            <button class="page-btn" @click="prevPage" :disabled="currentPage <= 1">上一页</button>
            <div class="page-numbers">
                <button
                    v-for="p in displayPages"
                    :key="p"
                    :class="['page-num', { active: p === currentPage }]"
                    @click="goToPage(p)"
                >{{ p }}</button>
            </div>
            <button class="page-btn" @click="nextPage" :disabled="currentPage >= totalPages">下一页</button>
        </div>

        <Confirm
            title="确认删除"
            content="确定要删除该评论吗？"
            :visible="showDeleteComment"
            @update:visible="showDeleteComment = $event"
            :yes-callback="handleDeleteCommentYes"
            :no-callback="handleDeleteCommentNo"
        />
        <Confirm
            title="确认删除"
            content="确定要删除这条回复吗？"
            :visible="showDeleteChildComment"
            @update:visible="showDeleteChildComment = $event"
            :yes-callback="handleDeleteChildCommentYes"
            :no-callback="handleDeleteChildCommentNo"
        />
    </div>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { onMounted, reactive, ref, nextTick, computed } from 'vue'
import { useUrlUtil } from '@/utils/urlUtil'
import { useTip } from "@/stores/useTipStore";
import { useUser } from "@/stores/useUserStore";
import LevelSVG from "@/components/level/levelSVG.vue"
import Loading from "@/components/loading.vue"

// 图标
import { loadIconFont } from "@/utils/iconManager"
import "@/assets/icon/post/iconfont.css"
loadIconFont('post', '/src/assets/icon/post/iconfont.css')

import Confirm from "@/components/confirm.vue"

const route = useRoute()
const router = useRouter()

const Tip = useTip()
const User = useUser()
const postId = route.params.post_id

const { jumpToPage, apiAjax } = useUrlUtil(route, router)

// Loading 控制
const showLoading = ref(true)

// 图片引用
const authorAvatar = ref(null)
const staticImages = ref([])
const dynamicImages = ref([])

// 评论相关
const commentList = reactive([])
const commentText = ref('')
const commentLimit = 10 // 每页数量
const currentPage = ref(1) // 当前页码
const totalPages = ref(0) // 总页数
const loadingComments = ref(false) // 是否正在加载

const postData = reactive({
    author: {
        avatar: "/api/file/default_avatar",
        experience: 0,
        id: 0,
        username: "无效用户名"
    },
    post: {
        content: {
        postTitle: "帖子已被下架",
        componentList: [
            {
                style: {
                    "style-background_color": "#ffffff"
                },
            }
        ]
        },
        create_at: 0,
        id: 0
    }
})

const likeCount = ref(0)
const dislikeCount = ref(0)
const viewCount = ref(0)
const commentCount = ref(0)

const isLike = ref(false)
const isDislike = ref(false)
const isView = ref(false)
const isComment = ref(false)

// 存储textarea引用
const replyTextareaRefs = ref({})

onMounted(() => {
    // 加载初始数据
    apiAjax(
        'GET',
        '/api/post/' + postId,
        {},
        async function (res) {
            // 更新数据
            Object.assign(postData.author, res.data.author)
            Object.assign(postData.post, res.data.post)
            renderUI()

            // 等待 DOM 更新后再监听图片
            await nextTick()
            waitForImagesLoad()
        },
        function (err) {
            Tip.addTip('error', '获取帖子失败，请稍后再试')
            showLoading.value = false // 即使失败也关闭 loading
        }
    )
    updateCount()
    if (User.is_authenticated) { 
        apiAjax(
            'POST',
            '/api/post/relation',
            {
                post_id: postId,
                relation_type: 0
            },
            function (res) {
            },
            function (err) {
                console.log(err);
            }
        )
        getMyRelation()
    }
    
    // 初始加载评论
    renderComment()
})

// 不需要清理 Observer，因为不存在定时器或事件监听

// 按页码加载评论
async function loadCommentsByPage(page) {
    if (loadingComments.value) return

    loadingComments.value = true

    const skip = (page - 1) * commentLimit

    try {
        await apiAjax(
            'GET',
            '/api/comment/list',
            {
                post_id: parseInt(postId),
                skip: skip,
                limit: commentLimit,
            },
            function (res) {
                // 处理评论数据
                const formattedList = res.data.comment_list.map(comment => {
                    comment.create_at = new Date(comment.create_at * 1000).toLocaleString()
                    comment.showChildren = false
                    comment.showReply = false
                    comment.commentText = ''
                    comment.replyToUsername = ''
                    comment.replyToChildId = null

                    if (comment.children && comment.children.length > 0) {
                        comment.children.forEach(child => {
                            child.create_at = new Date(child.create_at * 1000).toLocaleString()
                        })
                    }

                    return comment
                })

                commentList.splice(0, commentList.length, ...formattedList)
                currentPage.value = page

                // 计算总页数
                if (res.data.total !== undefined) {
                    totalPages.value = Math.ceil(res.data.total / commentLimit)
                } else {
                    totalPages.value = formattedList.length < commentLimit ? page : page + 1
                }
            },
            function (error) {
                Tip.addTip('error', '评论获取失败，请重试')
            }
        )
    } finally {
        loadingComments.value = false
    }
}

// 渲染评论（初始加载或重新加载）
async function renderComment() {
    commentList.length = 0
    currentPage.value = 1
    totalPages.value = 0
    await loadCommentsByPage(1)
}

// 分页控制
function goToPage(page) {
    if (page < 1 || page > totalPages.value || loadingComments.value) return
    loadCommentsByPage(page)
}

function nextPage() {
    goToPage(currentPage.value + 1)
}

function prevPage() {
    goToPage(currentPage.value - 1)
}

// 显示的页码按钮（最多显示5个）
const displayPages = computed(() => {
    const pages = []
    const maxVisible = 5
    const total = totalPages.value
    if (total <= maxVisible) {
        for (let i = 1; i <= total; i++) pages.push(i)
        return pages
    }
    let start = Math.max(1, currentPage.value - 2)
    let end = Math.min(total, start + maxVisible - 1)
    if (end - start < maxVisible - 1) {
        start = Math.max(1, end - maxVisible + 1)
    }
    for (let i = start; i <= end; i++) pages.push(i)
    return pages
})

function updateCount(needUpdate = [0, 1, 2, 3]) { 
    function handleOver(num) {
        if (num < 99) {
            return num
        } else {
            return '99+'
        }
    }
    if (needUpdate.includes(0)) {
        viewCount.value = -1
    }
    if (needUpdate.includes(1)) {
        likeCount.value = -1
    }
    if (needUpdate.includes(2)) {
        dislikeCount.value = -1
    }
    if (needUpdate.includes(3)) {
        commentCount.value = -1
    }
    apiAjax(
        'GET',
        '/api/post/relation/' + postId,
        {},
        function (res) {
            if (needUpdate.includes(0)) {
                viewCount.value = handleOver(res.data.view)
            }
            if (needUpdate.includes(1)) {
                likeCount.value = handleOver(res.data.like)
            }
            if (needUpdate.includes(2)) {
                dislikeCount.value = handleOver(res.data.dislike)
            }
            if (needUpdate.includes(3)) {
                commentCount.value = handleOver(res.data.comment)
            }
        },
        function (err) {
            console.log(err);
        }
    )
}

function getMyRelation() { 
    apiAjax(
        'GET',
        '/api/post/relation/' + postId + '/me',
        {},
        function (res) {
            
            isLike.value = res.data.is_like
            isDislike.value = res.data.is_dislike
            isView.value = res.data.is_view
            isComment.value = res.data.is_comment
        },
        function (err) {
            console.log(err);
        }
    )
}

function renderUI() {
    postData.post.create_at = new Date(postData.post.create_at * 1000).toLocaleString()
    delete postData.post.is_set_top
}

function abbreviate(str, len) {
    if (!str) return ''
    return str.length > len ? str.substring(0, len - 3) + '...' : str
}

function sanitizeUrl(url) {
    if (!url) return '#'
    if (/^https?:\/\//.test(url)) return url
    if (url.startsWith('//')) return 'https:' + url
    return 'https://' + url
}

// 监听所有非视频图片加载
async function waitForImagesLoad() {
    const images = []

    // 作者头像
    if (authorAvatar.value) images.push(authorAvatar.value)

    // 静态图标（link/file 的 svg）
    staticImages.value.forEach(img => images.push(img))

    // 动态图片（image 类型）
    dynamicImages.value.forEach(img => images.push(img))

    if (images.length === 0) {
        showLoading.value = false
        return
    }

    let loadedCount = 0
    const total = images.length

    const onLoadOrError = () => {
        loadedCount++
        if (loadedCount >= total) {
            showLoading.value = false
        }
    }

    images.forEach(img => {
        if (img.complete && img.naturalHeight !== 0) {
            // 已缓存，立即触发
            onLoadOrError()
        } else {
            img.addEventListener('load', onLoadOrError, { once: true })
            img.addEventListener('error', onLoadOrError, { once: true })
        }
    })
}

function createComment(parent_id, target_id) { 
    if (!commentText.value) {
        Tip.addTip('error', '请输入评论内容')
        return
    }

    apiAjax(
        'POST',
        '/api/comment/create',
        {
            content: commentText.value,
            post_id: parseInt(postId),
            parent_id: parent_id,
            target_id: target_id,
        },
        function (res) { 
            commentText.value = ''
            Tip.addTip('success', '评论成功')
            
            // 重新加载评论列表（从头开始）
            renderComment()
            
            // 更新评论计数
            updateCount([3])
        },
        function (err) { 
            Tip.addTip('error', '评论失败')
        }
    )
}

function create_relation(ty) {
    apiAjax(
        'POST',
        '/api/post/relation',
        {
            post_id: postId,
            relation_type: parseInt(ty)
        },
        function (res) {
            updateCount([1, 2])
            getMyRelation()
        },
        function (err) {
            console.log(err);
        }
    )
}

const showDeleteComment = ref(false)
const deleteCommentId = ref(0)

function deleteComment(commentId) {
    showDeleteComment.value = true
    deleteCommentId.value = commentId
}

function handleDeleteCommentNo() {
    showDeleteComment.value = false
    deleteCommentId.value = 0
}

function handleDeleteCommentYes() {
    apiAjax(
        'DELETE',
        '/api/comment',
        {
            comment_id: deleteCommentId.value,
        },
        function (res) {
            Tip.addTip('success', '删除成功')
            
            // 重新加载评论列表（从头开始）
            renderComment()
            
            // 更新评论计数
            updateCount([3])
            
            // 关闭确认弹窗
            showDeleteComment.value = false
            deleteCommentId.value = 0
        },
        function (err) {
            Tip.addTip('error', err.response?.data?.detail)
        }
    )
}

// 设置textarea引用
function setReplyTextareaRef(commentId, el) {
    if (el) {
        replyTextareaRefs.value[commentId] = el
    } else {
        delete replyTextareaRefs.value[commentId]
    }
}

// 切换子评论显示/隐藏
function toggleChildrenComments(comment) {
    comment.showChildren = !comment.showChildren
    // 如果展开子评论，则收起回复框
    if (comment.showChildren) {
        comment.showReply = false
        comment.replyToUsername = ''
        comment.replyToChildId = null
    }
}

// 切换回复父评论
async function toggleReplyComment(comment) {
    comment.showReply = !comment.showReply
    
    if (comment.showReply) {
        // 设置回复目标为父评论作者
        comment.replyToUsername = comment.author.username
        comment.replyToChildId = null
        
        // 等待DOM更新后聚焦
        await nextTick()
        
        const textarea = replyTextareaRefs.value[comment.id]
        if (textarea) {
            textarea.focus()
            setTimeout(() => {
                textarea.setSelectionRange(
                    textarea.value.length,
                    textarea.value.length
                )
            }, 0)
        }
    } else {
        // 取消回复时清空
        comment.commentText = ''
        comment.replyToUsername = ''
        comment.replyToChildId = null
    }
    
    // 如果展开回复框，则收起子评论
    if (comment.showReply) {
        comment.showChildren = false
    }
}

// 回复子评论
async function replyToChildComment(parentComment, childComment) {
    if (parentComment.replyToChildId === childComment.id) {
        // 取消回复子评论
        parentComment.replyToChildId = null
        parentComment.replyToUsername = ''
    } else {
        // 回复子评论
        parentComment.replyToChildId = childComment.id
        parentComment.replyToUsername = childComment.author.username
        
        // 确保回复框展开
        if (!parentComment.showReply) {
            parentComment.showReply = true
        }
        
        // 等待DOM更新后聚焦
        await nextTick()
        
        const textarea = replyTextareaRefs.value[parentComment.id]
        if (textarea) {
            textarea.focus()
            setTimeout(() => {
                textarea.setSelectionRange(
                    textarea.value.length,
                    textarea.value.length
                )
            }, 0)
        }
    }
}

// 提交评论回复
function submitCommentReply(comment) {
    if (!comment.commentText.trim()) {
        Tip.addTip('error', '请输入回复内容')
        return
    }
    
    let parentId = comment.id
    let targetId = comment.id
    
    // 如果是回复子评论
    if (comment.replyToChildId) {
        targetId = comment.replyToChildId
    }

    apiAjax(
        'POST',
        '/api/comment/create',
        {
            content: comment.commentText,
            post_id: parseInt(postId),
            parent_id: parentId,
            target_id: targetId,
        },
        function (res) { 
            Tip.addTip('success', '回复成功')
            
            // 清空输入框并关闭回复框
            comment.commentText = ''
            comment.showReply = false
            comment.replyToUsername = ''
            comment.replyToChildId = null
            
            // 重新加载评论列表（从头开始）
            renderComment()
            
            // 更新评论计数
            updateCount([3])
        },
        function (err) { 
            Tip.addTip('error', '回复失败')
        }
    )
}

// 添加新的数据
const showDeleteChildComment = ref(false)
const deleteChildCommentData = ref({
    parentId: 0,
    childId: 0
})

// 删除二级评论
function deleteChildComment(parentComment, childComment) {
    showDeleteChildComment.value = true
    deleteChildCommentData.value = {
        parentId: parentComment.id,
        childId: childComment.id
    }
}

// 确认删除二级评论
function handleDeleteChildCommentYes() {
    apiAjax(
        'DELETE',
        '/api/comment',
        {
            comment_id: deleteChildCommentData.value.childId,
        },
        function (res) {
            Tip.addTip('success', '删除成功')
            
            // 从父评论的children中移除该子评论
            const parentComment = commentList.find(c => c.id === deleteChildCommentData.value.parentId)
            if (parentComment) {
                const childIndex = parentComment.children.findIndex(child => child.id === deleteChildCommentData.value.childId)
                if (childIndex !== -1) {
                    parentComment.children.splice(childIndex, 1)
                }
            }
            
            // 重置数据
            showDeleteChildComment.value = false
            deleteChildCommentData.value = {
                parentId: 0,
                childId: 0
            }
            
            // 更新评论计数
            updateCount([3])
        },
        function (err) {
            Tip.addTip('error', err.response?.data?.detail || '删除失败')
        }
    )
}

function handleDeleteChildCommentNo() {
    showDeleteChildComment.value = false
    deleteChildCommentData.value = {
        parentId: 0,
        childId: 0
    }
}
</script>

<!-- 帖子 -->
<style scoped>
.bg {
    width: 100%;
    height: 100%;
    padding: 8px;
    overflow: auto;
    animation: show-content 0.3s ease-in-out;
    overscroll-behavior: contain;
    -webkit-overflow-scrolling: touch;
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
.view {
    width: 100%;
    border-radius: 8px;
    box-shadow: 0 0 5px var(--primary-shadow);
    background-color: var(--bg-color);
    transition: 0.3s all ease;
    overflow-x: hidden;
    scrollbar-width: none;
    -ms-overflow-style: none;
}
.view::-webkit-scrollbar {
    display: none;
    width: 0;
    height: 0;
}
.post-info {
    width: 100%;
    display: flex;
    align-items: center;
    flex-direction: column;
    padding: 8px 0;
}
.title {
    font-size: 24px;
    font-weight: bold;
}
.author {
    margin-top: 8px;
    width: 100%;
    display: flex;
    justify-content: center;
    align-items: center;
}
.author img {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    cursor: pointer;
}
.author span {
    margin-left: 8px;
    color: var(--primary-grey_1);
    cursor: pointer;
    font-size: 13px;
}
.author span:hover {
    text-decoration: underline;
}
.author div {
    margin-left: 8px;
    width: 32px;
}
.content {
    margin-top: 16px;
    width: 100%;
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
}
.component-item {
    width: 100%;
    display: flex;
    justify-content: center;
    overscroll-behavior: contain;
    display: flex;
    align-items: center;
    justify-content: center;
}
.component-item img {
    width: 80px;
}
.component-item p {
    margin-left: 16px;
    margin-bottom: 0;
    font-size: 16px;
    font-weight: bold;
    color: var(--primary-grey_1);
}
.link-component,
.file-component{
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 128px;
    padding: 16px;
}
.link-component>img,
.file-component>img{
    width: 64px;
}
.video-component video{
    width: 100%;
    height: 100%;
}
.image-component img{
    width: 100%;
}
.link-component>p,
.file-component>p{
    margin-bottom: 0;
    margin-left: 8px;
}
.hover-layer,
.animation-layer{
    display: flex;
    justify-content: center;
    transition: 0.3s all ease;
    transform: translateZ(0);
    backface-visibility: hidden;
    perspective: 1000px;
}
.animation-layer{
    width: 100%;
    box-shadow: 0 0 var(--shadow) var(--primary-shadow);
    border: 2px dashed;
    border-color: transparent;
    overflow: hidden;
}
.animation-layer>*{
    width: 100%;
}
</style>

<!-- 评论 -->
<style scoped>
.create-comment{
    width: 100%;
    background-color: #fff;
    margin-top: 8px;
    box-shadow: 0 0 5px var(--primary-shadow);
    border-radius: 8px;
    overflow: hidden;
    height: 150px;
    transition: 0.3s all ease;
}
.create-comment:focus-within {
    height: 200px;
}

.user-info{
    width: 100%;
    height: 64px;
    padding: 8px;
}
.user-info>img{
    width: 48px;
    height: 48px;
    border-radius: 50%;
}
.user-info>span{
    margin-left: 8px;
    color: var(--primary-blue_2);
}
.write-comment{
    width: 100%;
    padding: 8px 8px 0 8px;
}
.write-comment>textarea{
    height: 72px;
    width: 100%;
    resize: none;
    border-radius: 8px;
    border: none;
    padding: 8px;
    outline: none;
    background-color: var(--primary-grey_5);
    transition: 0.3s all ease;
}
.write-comment>div{
    width: 100%;
    display: flex;
    justify-content: flex-end;
    position: relative;
}
.write-comment>div>button{
    margin-left: 8px;
    width: 96px;
    height: 40px;
    background-color: var(--primary-blue_2);
    border-radius: 6px;
    margin-bottom: 8px;
    color: #fff;
    border: none;
    transition: 0.3s all ease;
}
.write-comment>div>button:hover{
    background-color: var(--primary-blue_1);
}
.comment-list{
    width: 100%;
    min-height: 48px;
    border-radius: 8px;
    box-shadow: 0 0 5px var(--primary-shadow);
    background-color: #fff;
    margin-top: 8px;
    position: relative;
    transition: 0.3s all ease;
}
.no-comment-tip{
    display: flex;
    width: 100%;
    height: 48px;
    color: var(--primary-grey_2);
    align-items: center;
    justify-content: center;
    font-size: 14px;
}
.commenter{
    width: 100%;
    height: 56px;
    padding: 8px 16px;
    position: relative;
    display: flex;
    align-items: center;
    padding-bottom: 0;
    overflow: hidden;
    cursor: pointer;
}
.commenter:hover span{
    color: var(--primary-blue_2);
}
.commenter>img{
    width: 40px;
    height: 40px;
    border-radius: 50%;
}
.commenter>span{
    margin-left: 8px;
    font-size: 14px;
    color: var(--primary-grey_1);
    transition: 0.3s all ease;
}
.commenter .experience{
    margin-left: 8px;
    width: 40px;
}
.commenter .experience>*{
    box-shadow: 0 0 5px var(--primary-shadow);
}
.post-author-tip{
    background-color: var(--primary-blue_3);
    font-size: 11px;
    color: #fff;
    margin-left: 12px;
    border-radius: 4px;
    padding: 1px 4px;
    font-style: normal;
    font-weight: bold;
    white-space: nowrap;
}
.comment-list p{
    white-space: pre-line;
    padding: 8px;
    font-size: 14px;
    margin-left: 56px;
    color: var(--primary-grey_1);
    margin-bottom: 8px;
    padding-top: 0;
}
.reply-to {
    color: var(--primary-blue_3);
    font-weight: bold;
    margin-right: 4px;
}
.child-comment-item {
    margin-bottom: 16px;
    padding: 8px;
    border-left: 2px solid var(--primary-grey_4);
    background-color: var(--primary-grey_6);
    border-radius: 0 8px 8px 0;
}
.child-comment-item .commenter {
    height: 40px;
    padding: 0;
}
.child-comment-item .commenter > img {
    width: 32px;
    height: 32px;
}
.child-comment-item .commenter > span {
    font-size: 13px;
}
.child-comment-item p {
    margin-left: 40px;
    font-size: 13px;
    margin-bottom: 4px;
}
.child-comment-item .comment-function {
    margin-left: 40px;
    height: 20px;
}
.child-comment-item .comment-time {
    margin-left: 40px;
    font-size: 10px;
}
.child-comment-item hr {
    margin: 8px 0;
}
.comment-list hr{
    width: 96%;
    margin: auto;
    color: var(--primary-blue_3);
}
.comment-time{
    display: block;
    color: var(--primary-grey_4);
    font-size: 11px;
    margin-left: 56px;
    margin-bottom: 4px;
}
.comment-function{
    display: flex;
    height: 0;
    overflow: hidden;
    align-items: center;
    margin-left: 56px;
    transition: 0.3s all ease;
}
.comment-item .can-reply{
    height: 24px;
    margin-bottom: 8px;
}
.comment-function>button{
    margin-left: 8px;
    color: var(--primary-grey_2);
    font-size: 12px;
    border: none;
    padding: 0;
    background-color: transparent;
    transition: 0.3s all ease;
}
.comment-function>button:hover{
    color: var(--primary-blue_3);
}
.relation{
    width: 100%;
}
.function-btns{
    width: 100%;
    height: 64px;
    background-color: #fff;
    box-shadow: 0 0 5px var(--primary-shadow);
    border-radius: 8px;
    margin-top: 8px;
    display: flex;
    align-items: center;
    padding: 8px 16px;
    overflow: hidden;
}
.function-btns>div{
    display: flex;
    align-items: center;
    margin-right: 12px;
}
.relation-count{
    width: 31px;
    text-align: center;
}
.function-btns .iconfont{
    background-color: transparent;
    border: none;
    font-size: 28px;
    color: var(--primary-grey_1);
    transition: 0.3s all ease;
    padding: 0 8px;
}
.function-btns span{
    color: var(--primary-grey_1);
}
.function-btns button:hover{
    color: var(--primary-blue_2);
}
.function-btns .spinner-border{
    height: 31px;
    width: 31px;
    color: var(--primary-blue_6);
}
.login-tip{
    width: 100%;
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
    background-color: #fff;
    box-shadow: 0 0 5px var(--primary-shadow);
    border-radius: 8px;
    margin-top: 8px;
    color: var(--primary-grey_2);
    font-size: 15px;
}
.function-btns .relation-exist{
    color: var(--primary-blue_3);
}
</style>

<!-- 评论2 -->
<style scoped>
.children-list{
    width: 100%;
    overflow: hidden;
    padding: 8px 16px 0 64px;
    transition: all 0.3s ease;
}
.children-list:not(.unfold){
    height: 0;
}
.children-list.unfold{
    min-height: 64px;
}
.reply{
    margin-top: 16px;
    width: 100%;
    overflow: hidden;
    padding: 0 32px 0 64px;
    display: flex;
    align-items: center;
    transition: all 0.3s ease;
}
.reply:not(.unfold){
    height: 0;
}
.reply.unfold{
    min-height: 64px;
}
.reply img{
    width: 40px;
    height: 40px;
    border-radius: 50%;
    margin-right: 8px;
}
.reply textarea{
    background-color: var(--primary-grey_5);
    resize: none;
    outline: none;
    border: none;
    margin-right: 8px;
    border-radius: 8px;
    flex: 1;
    height: 40px;
    padding: 4px 16px;
    font-size: 14px;
}
.reply button{
    background-color: var(--primary-blue_2);
    color: #fff;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    transition: 0.3s all ease;
    cursor: pointer;
}
.reply button:hover{
    background-color: var(--primary-blue_1);
}
.reply-tip{
    margin-left: 56px;
    margin-top: 8px;
    color: var(--primary-blue_2);
    font-size: 12px;
    font-weight: bold;
}
.pagination {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 8px;
    padding: 16px 0;
    background-color: #fff;
    box-shadow: 0 0 5px var(--primary-shadow);
    border-radius: 8px;
    margin-top: 8px;
}
.page-btn {
    border: none;
    background-color: var(--primary-blue_3);
    color: #fff;
    padding: 6px 16px;
    border-radius: 6px;
    font-size: 13px;
    cursor: pointer;
    transition: 0.3s all ease;
}
.page-btn:hover:not(:disabled) {
    background-color: var(--primary-blue_1);
}
.page-btn:disabled {
    background-color: var(--primary-grey_4);
    cursor: not-allowed;
}
.page-numbers {
    display: flex;
    gap: 4px;
}
.page-num {
    width: 32px;
    height: 32px;
    border: none;
    border-radius: 6px;
    background-color: transparent;
    color: var(--primary-grey_1);
    font-size: 14px;
    cursor: pointer;
    transition: 0.3s all ease;
}
.page-num:hover {
    background-color: var(--primary-grey_5);
}
.page-num.active {
    background-color: var(--primary-blue_2);
    color: #fff;
    font-weight: bold;
}
</style>

<!--效果 -->
<style scoped>
/* ================HOVER================ */
.hover-layer{
    --scale: 1;
    --x: 0;
    --y: 0;
    --rotate: 0;
    --opacity: 1;
    transform: scale(var(--scale)) translateX(var(--x)) translateY(var(--y)) rotate(var(--rotate));
    opacity: var(--opacity);
    transition: all var(--hover-duration) ease;
}

/* 变大 / 变小 */
.hover-bigger:hover {
    --scale: 1.03;
}
.hover-smaller:hover {
    --scale: 0.97;
}

/* 阴影 */
.hover-shadow:hover {
    --shadow: 8px;
}

/* 移动 */
.hover-upper:hover {
    --y: -4px;
}
.hover-downer:hover {
    --y: 4px;
}
.hover-lefter:hover {
    --x: -4px;
}
.hover-righter:hover {
    --x: 4px;
}

/* 旋转 */
.hover-rotate_45:hover {
    --rotate: 45deg;
}
.hover-rotate_45_reverse:hover {
    --rotate: -45deg;
}
.hover-rotate_90:hover {
    --rotate: 90deg;
}
.hover-rotate_90_reverse:hover {
    --rotate: -90deg;
}
.hover-rotate_180:hover {
    --rotate: 180deg;
}
.hover-rotate_180_reverse:hover {
    --rotate: -180deg;
}
.hover-rotate_360:hover {
    --rotate: 360deg;
}
.hover-rotate_360_reverse:hover {
    --rotate: -360deg;
}

/* 透明度 */
.hover-opacity_50:hover {
    --opacity: 0.5;
}
.hover-opacity_0:hover {
    --opacity: 0;
}
/* ================ANIMATION================ */
/* 变大变小 */
.animation-size{
    animation: size var(--animation-duration) linear infinite;
}
@keyframes size {
    0%{
        transform: scale(1);
    }
    25%{
        transform: scale(1.05);
    }
    50%{
        transform: scale(1);
    }
    70%{
        transform: scale(0.95);
    }
    100%{
        transform: scale(1);
    }
}
/* 变透明 */
.animation-opacity{
    animation: opacity var(--animation-duration) linear infinite;
}
@keyframes opacity {
    0%{
        opacity: 1;
    }
    25%{
        opacity: 0.1;
    }
    50%{
        opacity: 1;
    }
    70%{
        opacity: 0.1;
    }
    100%{
        opacity: 1;
    }
}
/* 上下 */
.animation-y{
    animation: y_ var(--animation-duration) linear infinite;
}
@keyframes y_ {
    0%{
        transform: translateY(0);
    }
    25%{
        transform: translateY(-8px);
    }
    50%{
        transform: translateY(0);
    }
    70%{
        transform: translateY(8px);
    }
    100%{
        transform: translateY(0);
    }
}
/* 左右 */
.animation-x{
    animation: x_ var(--animation-duration) linear infinite;
}
@keyframes x_ {
    0%{
        transform: translateX(0);
    }
    25%{
        transform: translateX(-8px);
    }
    50%{
        transform: translateX(0);
    }
    70%{
        transform: translateX(8px);
    }
    100%{
        transform: translateX(0);
    }
}
/* 顺时针 */
.animation-rotate{
    animation: rotate var(--animation-duration) linear infinite;
}
@keyframes rotate {
    0%{
        transform: rotate(0);
    }
    100%{
        transform: rotate(360deg);
    }
}
/* 逆时针 */
.animation-rotate_reverse{
    animation: rotate_reverse var(--animation-duration) linear infinite;
}
@keyframes rotate_reverse {
    0%{
        transform: rotate(0);
    }
    100%{
        transform: rotate(-360deg);
    }
}
/* 抖动 */
.animation-shake{
    animation: shake var(--animation-duration) linear infinite;
}
@keyframes shake {
    0%{
        transform: rotate(0);
    }
    25%{
        transform: rotate(-2deg);
    }
    50%{
        transform: rotate(0);
    }
    70%{
        transform: rotate(2deg);
    }
    100%{
        transform: rotate(0);
    }
}
/* 蹦跳 */
.animation-jump{
    animation: jump var(--animation-duration) linear infinite;
}
@keyframes jump {
    0%{
        transform: translateY(0);
    }
    10%{
        transform: translateY(-12px);
    }
    13%{
        transform: translateY(-12px);
    }
    20%{
        transform: translateY(0);
    }
    30%{
        transform: translateY(-4px);
    }
    33%{
        transform: translateY(-4px);
    }
    40%{
        transform: translateY(0);
    }
    50%{
        transform: translateY(-1px);
    }
    53%{
        transform: translateY(-1px);
    }
    60%{
        transform: translateY(0);
    }
    100%{
        transform: translateY(0);
    }
}
.animation-cross {
    animation: cross var(--animation-duration) ease-in-out infinite;
}
@keyframes cross {
    0%{
        transform: translateX(64px);
        opacity: 0;
    }
    10%{
        transform: translateX(64px);
        opacity: 0;
    }
    35%{
        transform: translateX(0) scale(1);
        opacity: 1;
    }
    65%{
        transform: translateX(0) scale(1);
        opacity: 1;
    }
    90%{
        transform: translateX(-64px);
        opacity: 0;
    }
    100%{
        transform: translateX(-64px);
        opacity: 0;
    }
}
</style>