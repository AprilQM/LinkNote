<template>
    <Loading text="加载帖子数据中" v-if="showLoading"/>
    <div class="bg" v-if="!showLoading">
        <!-- 属性面板 -->
        <div class="attribute-box">
        <h3><b>属性</b></h3>
        <div style="color: var(--primary-grey_2);">
            组件类型: {{ currentComponentTypeLabel }}
        </div>

        <hr v-if="currentComponent.type !== 'document' && Object.keys(currentComponent.component).length > 0">
        <h5 v-if="currentComponent.type !== 'document' && Object.keys(currentComponent.component).length > 0">组件</h5>
        
        <!-- 仅非文档组件显示位置输入框 -->
        <div 
            class="component-index" 
            v-if="currentComponent.type !== 'document'"
        >
            <span>组件位置</span>
            <input 
                type="number" 
                :min="1"
                :max="nonDocCount"
                v-model.number="displayIndex"
            >
            <small>（1 ～ {{ nonDocCount }}）</small>
        </div>

        <hr v-if="Object.keys(currentComponent.style).length > 0">
        <h5 v-if="Object.keys(currentComponent.style).length > 0">样式</h5>
        <div v-if="Object.keys(currentComponent.style).length > 0">
            <div v-if="currentComponent.style['style-width'] !== undefined">
                <span>组件宽度</span>
                <input type="number" min="1" max="100" v-model="currentComponent.style['style-width']"> %
            </div>
            <div v-if="currentComponent.style['style-border_radius'] !== undefined">
                <span>组件圆角</span>
                <input type="number" v-model="currentComponent.style['style-border_radius']"> px
            </div>
            <div v-if="currentComponent.style['style-color'] !== undefined">
                <span>内容颜色</span>
                <input type="color" v-model="currentComponent.style['style-color']">
            </div>
            <div v-if="currentComponent.style['style-font_size'] !== undefined">
                <span>字体大小</span>
                <input type="number" v-model="currentComponent.style['style-font_size']">px
            </div>
            <div v-if="currentComponent.style['style-font_family'] !== undefined">
                <span>字体家族</span>
                <input type="text" v-model="currentComponent.style['style-font_family']">
            </div>
            <div v-if="currentComponent.style['style-font_weight'] !== undefined">
                <span>字体粗细</span>
                <input type="number" v-model="currentComponent.style['style-font_weight']">
            </div>
            <div v-if="currentComponent.style['style-font_style'] !== undefined">
                <span>字体样式</span>
                <select v-model="currentComponent.style['style-font_style']">
                    <option value="normal">正常</option>
                    <option value="italic">斜体</option>
                    <option value="oblique">斜体2</option>
                </select>
            </div>
            <div v-if="currentComponent.style['style-underline'] !== undefined">
                <span>字下划线</span>
                <input type="checkbox" v-model="currentComponent.style['style-underline']">
            </div>
            <div  v-if="currentComponent.style['style-padding'] !== undefined">
                <span>盒子内距</span>
                <input type="text" v-model="currentComponent.style['style-padding']">
            </div>
            <div v-if="currentComponent.style['style-margin'] !== undefined">
                <span>盒子外距</span>
                <input type="text" v-model="currentComponent.style['style-margin']">
            </div>
            <div v-if="currentComponent.style['style-text_shadow'] !== undefined">
                <span>字体阴影</span>
                <input type="checkbox" v-model="currentComponent.style['style-text_shadow']">
            </div>
            <div v-if="currentComponent.style['style-box_shadow'] !== undefined">
                <span>盒子阴影</span>
                <input type="checkbox" v-model="currentComponent.style['style-box_shadow']">
            </div>
        </div>
            
        <hr v-if="Object.keys(currentComponent.effect).length > 0">
        <h5 v-if="Object.keys(currentComponent.effect).length > 0">效果</h5>
        <div v-if="Object.keys(currentComponent.effect).length > 0">
            <div v-if="currentComponent.effect.hover['bigger'] !== undefined">
                <span>组件变大</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['bigger']">
            </div>
            <div v-if="currentComponent.effect.hover['smaller'] !== undefined">
                <span>组件变小</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['smaller']">
            </div>
            <div v-if="currentComponent.effect.hover['upper'] !== undefined">
                <span>组件上移</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['upper']">
            </div>
            <div v-if="currentComponent.effect.hover['downer'] !== undefined">
                <span>组件下移</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['downer']">
            </div>
            <div v-if="currentComponent.effect.hover['lefter'] !== undefined">
                <span>组件左移</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['lefter']">
            </div>
            <div v-if="currentComponent.effect.hover['righter'] !== undefined">
                <span>组件右移</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['righter']">
            </div>
            <div v-if="currentComponent.effect.hover['opacity_50'] !== undefined">
                <span>组件半透</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['opacity_50']">
            </div>
            <div v-if="currentComponent.effect.hover['opacity_0'] !== undefined">
                <span>组件全透</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['opacity_0']">
            </div>
            <div v-if="currentComponent.effect.hover['rotate_45'] !== undefined">
                <span>顺时(45°)</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['rotate_45']">
            </div>
            <div v-if="currentComponent.effect.hover['rotate_45_reverse'] !== undefined">
                <span>逆时(45°)</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['rotate_45_reverse']">
            </div>
            <div v-if="currentComponent.effect.hover['rotate_90'] !== undefined">
                <span>顺时(90°)</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['rotate_90']">
            </div>
            <div v-if="currentComponent.effect.hover['rotate_90_reverse'] !== undefined">
                <span>逆时(90°)</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['rotate_90_reverse']">
            </div>
            <div v-if="currentComponent.effect.hover['rotate_180'] !== undefined">
                <span>顺时(180°)</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['rotate_180']">
            </div>
            <div v-if="currentComponent.effect.hover['rotate_180_reverse'] !== undefined">
                <span>逆时(180°)</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['rotate_180_reverse']">
            </div>
            <div v-if="currentComponent.effect.hover['rotate_360'] !== undefined">
                <span>顺时(360°)</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['rotate_360']">
            </div>
            <div v-if="currentComponent.effect.hover['rotate_360_reverse'] !== undefined">
                <span>逆时(360°)</span>
                <input type="checkbox" v-model="currentComponent.effect.hover['rotate_360_reverse']">
            </div>
            <div v-if="currentComponent.effect['effect-hover_duration'] !== undefined">
                <span>hover时长</span>
                <input type="text" v-model="currentComponent.effect['effect-hover_duration']">s
            </div>
            <div v-if="currentComponent.effect['effect-animation'] !== undefined">
                <span>常驻效果</span><select 
                        v-model="currentComponent.effect['effect-animation']"
                    >
                    <option value="null">无效果</option>
                    <option value="size">变大变小</option>
                    <option value="opacity">透明度</option>
                    <option value="y">上下</option>
                    <option value="x">左右</option>
                    <option value="rotate">顺时针转</option>
                    <option value="rotate_reverse">逆时针转</option>
                    <option value="shake">抖动</option>
                    <option value="jump">蹦跳</option>
                    <option value="cross">穿越</option>
                </select>
            </div>
            <div v-if="currentComponent.effect['effect-animation_duration'] !== undefined">
                <span>常驻时长</span>
                <input type="text" v-model="currentComponent.effect['effect-animation_duration']">s
            </div>
        </div>

        <hr v-if="Object.keys(currentComponent.content).length > 0">
        <h5 v-if="Object.keys(currentComponent.content).length > 0">内容</h5>
        <div v-if="Object.keys(currentComponent.content).length > 0">
            <div v-if="currentComponent.content['content-paragraph'] !== undefined">
                <span>段落内容</span>
                <textarea v-model="currentComponent.content['content-paragraph']"></textarea>
            </div>
            <div v-if="currentComponent.content['content-start_space'] !== undefined">
                <span>开头空格</span>
                <input type="checkbox" v-model="currentComponent.content['content-start_space']">
            </div>
            <div v-if="currentComponent.content['content-link'] !== undefined">
                <span>网络链接</span>
                <input type="text" v-model="currentComponent.content['content-link']">
            </div>
            <div v-if="currentComponent.content['content-file'] !== undefined">
                <span>文件链接</span>
                <button class="choose-file" @click="triggerFileInput('content-file')">选择文件</button>
            </div>
            <div v-if="currentComponent.content['content-filename'] !== undefined">
                <span>文件名称</span>
                <input type="text" v-model="currentComponent.content['content-filename'] ">
            </div>
            <div v-if="currentComponent.content['content-max_length'] !== undefined">
                <span>最大长度</span>
                <input type="number" v-model="currentComponent.content['content-max_length']">
            </div>
            <div v-if="currentComponent.content['content-cover'] !== undefined">
                <span>帖子封面</span>
                <button class="choose-file" @click="triggerFileInput('content-cover')">选择文件</button>
            </div>
            <div v-if="currentComponent.content['content-cover'] && (postData.componentList[0].content['content-cover'] || postData.componentList[0].content['web_id'])" class="cover-preview">
                <img 
                    :src="postData.componentList[0].content['web_id'] ? `/api/file/compressed/${postData.componentList[0].content['web_id']}?max_size_kb=256` : getObjectURL(postData.componentList[0].content['content-cover'])" 
                    class="preview-cover"
                >
            </div>
            <input 
                type="file" 
                ref="sharedFileInput"
                :accept="currentFileAccept"
                @change="onSharedFileSelect"
                style="display: none"
            >
        </div>

        <hr v-if="currentComponent.canDelete">
        <div v-if="currentComponent.canDelete">
            <button class="delete-component-btn" @click="deleteCurrentComponent">删除组件</button>
        </div>
        <div v-if="!currentComponent.canDelete">
            <button class="upload-btn" @click="checkUpload(false)">保存修改</button>
        </div>
        </div>

        <!-- 预览区 -->
        <div class="preview-box">
        <div class="title">
            <input type="text" v-model="postData.postTitle" placeholder="请输入标题" maxlength="24">
            <span class="title-count">{{ postData.postTitle.length }}/24</span>
            <button @click="postData.postTitle = ''" class="iconfont icon-error-filling" v-if="postData.postTitle !== ''"></button>
        </div>
        <div 
            class="display-box" 
            ref="displayBox" 
            @click="focusedComponentId = postData.componentList[0].id"
            :style="{ backgroundColor: postData.componentList[0].style['style-background_color'] }"
        >
            <span v-if="postData.componentList.length === 1" class="no-component-light"></span>

            <!-- 右键菜单 -->
            <div 
                class="menu" 
                :class="{ show: menuState }"
                :style="{ left: menuPos.x + 8 + 'px', top: menuPos.y + 8 + 'px' }"
                ref="menuBox"
            >
            <button @click="addComponent('paragraph')">
                <svg class="icon" aria-hidden="true"><use xlink:href="#icon-paragraphIcon_active"/></svg>
                文末插入段落 
            </button>
            <div></div>
            <button @click="addComponent('link')">
                <svg class="icon" aria-hidden="true"><use xlink:href="#icon-link"/></svg>
                文末插入链接
            </button>
            <div></div>
            <button @click="addComponent('image')">
                <svg class="icon" aria-hidden="true"><use xlink:href="#icon-picture"/></svg>
                文末插入图片
            </button>
            <div></div>
            <button @click="addComponent('video')">
                <svg class="icon" aria-hidden="true"><use xlink:href="#icon-video"/></svg>
                文末插入视频
            </button>
            <div></div>
            <button @click="addComponent('file')">
                <svg class="icon" aria-hidden="true"><use xlink:href="#icon-Files"/></svg>
                文末插入文件
            </button>
            </div>

            <!-- 按 component-index 排序渲染 -->
            <div 
                v-for="(component, index) in sortedComponents" 
                :key="component.id"
                class="component-item"
                draggable="true"
                @dragstart="onDragStart($event, component)"
                @dragover.prevent="onDragOver"
                @drop="onDrop($event, component)"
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
                            focused: focusedComponentId === component.id,
                        },
                    ]"
                    :style="{
                        width: component.style['style-width'] + '%',
                        margin: component.style['style-margin'],
                        padding: component.style['style-padding'],
                        backgroundColor: component.style['style-background_color'],
                        '--hover-duration': component.effect['effect-hover_duration'] + 's',
                    }"
                    @click.prevent.stop="focusedComponentId = component.id"
                >
                    <div
                        :class="[
                            'animation-layer',
                            'animation-' + component.effect['effect-animation']
                        ]"
                        :style="{
                            color: component.style['style-color'],
                            fontSize: component.style['style-font_size'] + 'px',
                            fontStyle: component.style['style-font_style'],
                            fontFamily: component.style['style-font_family'],
                            fontWeight: component.style['style-font_weight'],
                            textShadow: component.style['style-text_shadow'] ? '0 0 5px var(--primary-shadow)' : 'none',
                            textDecoration: component.style['style-underline'] ? 'underline' : 'none',
                            borderRadius: component.style['style-border_radius'] + 'px',
                            '--shadow': component.style['style-box_shadow'] ? '5px' : '0',
                            '--animation-duration': component.effect['effect-animation_duration'] + 's',
                        }"
                    >
                        <p :style="{
                            whiteSpace: 'pre-line',
                            textShadow: component.style['style-text_shadow'] ? '0 0 5px var(--primary-shadow)' : 'none',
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
                            focused: focusedComponentId === component.id,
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
                    @click.prevent.stop="focusedComponentId = component.id"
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
                        <div class="link-component">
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
                        </div>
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
                            focused: focusedComponentId === component.id,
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
                    @click.prevent.stop="focusedComponentId = component.id"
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
                        <div class="file-component">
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
                        </div>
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
                            focused: focusedComponentId === component.id,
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
                    @click.prevent.stop="focusedComponentId = component.id"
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
                            <img src="@/assets/image/create/image.svg">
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
                            focused: focusedComponentId === component.id,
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
                    @click.prevent.stop="focusedComponentId = component.id"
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
                            <img src="@/assets/image/create/video.svg">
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
                        </div>
                    </div>
                </div>

                <span class="line-light">{{ component.component['component-index'] }}</span>
            </div>
        </div>
        </div>
        <Confirm
            title="确认退出"
            content="未保存的修改将丢失，确定要退出吗？"
            :visible="showExitConfirm"
            @update:visible="showExitConfirm = $event"
            :yes-callback="handleExitYes"
            :no-callback="handleExitNo"
        />
        <Confirm
            title="确认提交"
            :content="submitConfirmContent"
            :visible="showUploadConfirm"
            @update:visible="showUploadConfirm = $event"
            :yes-callback="handleUploadYes"
            :no-callback="handleUploadNo"
        />
        <ProcessBar
            v-model:visible="showProgress"
            :percent="uploadPercent"
            :stage-title="uploadStageTitle"
            title="帖子保存中"
        />
    </div>
</template>

<script setup>
// 图标
import { loadIconFont } from "@/utils/iconManager"
import "@/assets/icon/tip/iconfont.css"
import "@/assets/icon/create/iconfont.css"
import "@/assets/icon/create/iconfont.js"
loadIconFont('tip', '/src/assets/icon/tip/iconfont.css')
loadIconFont('create', '/src/assets/icon/create/iconfont.css')

defineOptions({
  inheritAttrs: false
})

import { ref, onUnmounted, onMounted, reactive, computed, watch, nextTick, toRaw } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useJump } from '@/stores/useJumpStore'
import Loading from "@/components/loading.vue";

import Confirm from "@/components/confirm.vue"
import ProcessBar from "@/components/processBar.vue"
import SparkMD5 from 'spark-md5';

import { useTip } from '@/stores/useTipStore'

import { useUrlUtil } from '@/utils/urlUtil'

const sharedFileInput = ref(null)
const currentFileField = ref('')

const Tip = useTip()

const route = useRoute()
const router = useRouter()
const { apiAjax, fileAjax } = useUrlUtil(route, router)

// 获取帖子 ID
const postId = computed(() => parseInt(route.params.post_id));

const showLoading = ref(true);

// 唯一 ID 生成器
let nextId = 1;
function generateId() {
    return nextId++;
}

const showExitConfirm = ref(false)
const showUploadConfirm = ref(false)
const isDraftSave = ref(false)
const submitConfirmContent = ref('确定要提交审核吗？')

const showProgress = ref(false)
const uploadPercent = ref(0)
const uploadStageTitle = ref('')

let guardResolve = null

const guard = () => {
    if (JSON.stringify(initialPostData) === JSON.stringify(toRaw(postData))) {
        return true
    }
    showExitConfirm.value = true
    
    return new Promise((resolve) => {
        guardResolve = resolve
    })
}

const handleExitYes = () => {
    if (guardResolve) guardResolve(true)
    showExitConfirm.value = false
}

const handleExitNo = () => {
    if (guardResolve) guardResolve(false)
    showExitConfirm.value = false
}

onMounted(async () => {
    const jump = useJump()
    jump.addJumpTask(guard)
    
    // 加载帖子数据
    await loadPostData();
    showLoading.value = false;
    
    // 等待 DOM 更新后添加事件监听器
    nextTick(() => {
        if (displayBox.value) {
            displayBox.value.addEventListener("contextmenu", (e) => {
                e.preventDefault();
                menuState.value = true;
                const boxWidth = menuBox.value.offsetWidth;
                const boxHeight = menuBox.value.offsetHeight;
                menuPos.x = e.clientX;
                menuPos.y = e.clientY;
                if (e.clientX + boxWidth > window.innerWidth) menuPos.x = window.innerWidth - boxWidth - 16;
                if (e.clientY + boxHeight > window.innerHeight) menuPos.y = window.innerHeight - boxHeight - 16;
            });
            displayBox.value.addEventListener("click", () => menuState.value = false);
        }
    });
})

onUnmounted(() => {
    const jump = useJump()
    const index = jump.beforeJumpTask.indexOf(guard)
    if (index > -1) jump.beforeJumpTask.splice(index, 1)
})

// 加载帖子数据
async function loadPostData() {
    try {
        const res = await new Promise((resolve, reject) => {
            apiAjax(
                "GET",
                `/api/post/${postId.value}`,
                {},
                resolve,
                reject
            )
        });

        if (res.data && res.data.post && res.data.post.content) {
            const content = res.data.post.content;
            postData.postTitle = content.postTitle || '';
            postData.componentList = [];
            
            // 重置 ID 生成器，确保从 1 开始
            nextId = 1;
            
            // 为每个组件分配新的 ID
            content.componentList.forEach((comp, index) => {
                postData.componentList.push({
                    ...comp,
                    id: generateId()
                });
            });
            
            // 保存初始数据用于比较
            initialPostData.postTitle = postData.postTitle;
            initialPostData.componentList = JSON.parse(JSON.stringify(postData.componentList));
            
            // 重新索引组件
            reindexComponents();
        } else {
            Tip.addTip("error", "加载帖子数据失败");
            router.push('/post_manage');
        }
    } catch (err) {
        console.error("加载帖子失败:", err);
        Tip.addTip("error", "加载帖子失败，请稍后再试");
        router.push('/post_manage');
    }
}

// 右键菜单
const menuState = ref(false);
const menuPos = reactive({ x: 0, y: 0 });
const displayBox = ref(null);
const menuBox = ref(null);

// 组件模板
const componentEditableProperties = {
    "paragraph": {
        component: {},
        style: {
            "style-width": 60,
            "style-color": "#000000",
            "style-background_color": "#ffffff",
            "style-font_size": 16,
            "style-font_family": "",
            "style-font_weight": 400,
            "style-font_style": "normal",
            "style-text_shadow": false,
            "style-underline": false,
            "style-box_shadow": false,
            "style-border_radius": 8,
            "style-padding": "2px",
            "style-margin": "0 0 16px 0",
        },
        effect: {
            hover: {
                "bigger": false,
                "smaller": false,
                "upper": false,
                "downer": false,
                "lefter": false,
                "righter": false,
                "opacity_50": false,
                "opacity_0": false,
                "rotate_45": false,
                "rotate_45_reverse": false,
                "rotate_90": false,
                "rotate_90_reverse": false,
                "rotate_180": false,
                "rotate_180_reverse": false,
                "rotate_360": false,
                "rotate_360_reverse": false
            },
            "effect-hover_duration": 0.3,
            "effect-animation": 'null',
            "effect-animation_duration": 1
        },
        content: {
            "content-paragraph": "段落内容",
            "content-start_space": true,
        },
        canDelete: true
    },
    "link": {
        component: {},
        style: {
            "style-width": 40,
            "style-border_radius": 8,
            "style-box_shadow": true,
            "style-margin": "0 0 16px 0",
            "style-color": "#000000",
            "style-background_color": "#ffffff",
            "style-font_size": 16,
            "style-font_family": "",
            "style-font_weight": 400,
            "style-font_style": "normal",
            "style-text_shadow": false,
            "style-underline": false,
        },
        effect: {
            hover: {
                "bigger": false,
                "smaller": false,
                "upper": false,
                "downer": false,
                "lefter": false,
                "righter": false,
                "opacity_50": false,
                "opacity_0": false,
                "rotate_45": false,
                "rotate_45_reverse": false,
                "rotate_90": false,
                "rotate_90_reverse": false,
                "rotate_180": false,
                "rotate_180_reverse": false,
                "rotate_360": false,
                "rotate_360_reverse": false
            },
            "effect-hover_duration": 0.3,
            "effect-animation": 'null',
            "effect-animation_duration": 1
        },
        content: {
            "content-paragraph": "链接显示内容",
            "content-link": "",
            "content-max_length": 16,
        },
        canDelete: true
    },
    "image": {
        component: {},
        style: {
            "style-width": 60,
            "style-border_radius": 8,
            "style-box_shadow": false,
            "style-padding": "2px",
            "style-color": "#000000",
            "style-margin": "0 0 16px 0",
        },
        effect: {
            hover: {
                "bigger": false,
                "smaller": false,
                "upper": false,
                "downer": false,
                "lefter": false,
                "righter": false,
                "opacity_50": false,
                "opacity_0": false,
                "rotate_45": false,
                "rotate_45_reverse": false,
                "rotate_90": false,
                "rotate_90_reverse": false,
                "rotate_180": false,
                "rotate_180_reverse": false,
                "rotate_360": false,
                "rotate_360_reverse": false
            },
            "effect-hover_duration": 0.3,
            "effect-animation": 'null',
            "effect-animation_duration": 1
        },
        content: {
            "content-file": null,
            "content-filename": "图片名称",
            "content-max_length": 16
        },
        canDelete: true
    },
    "video": {
        component: {},
        style: {
            "style-width": 60,
            "style-border_radius": 8,
            "style-box_shadow": false,
            "style-padding": "2px",
            "style-color": "#000000",
            "style-margin": "0 0 16px 0",
        },
        effect: {
            hover: {
                "bigger": false,
                "smaller": false,
                "upper": false,
                "downer": false,
                "lefter": false,
                "righter": false,
                "opacity_50": false,
                "opacity_0": false,
                "rotate_45": false,
                "rotate_45_reverse": false,
                "rotate_90": false,
                "rotate_90_reverse": false,
                "rotate_180": false,
                "rotate_180_reverse": false,
                "rotate_360": false,
                "rotate_360_reverse": false
            },
            "effect-hover_duration": 0.3,
            "effect-animation": 'null',
            "effect-animation_duration": 1
        },
        content: {
            "content-file": null,
            "content-filename": "视频名称",
            "content-max_length": 16
        },
        canDelete: true
    },
    "file": {
        component: {},
        style: {
            "style-width": 40,
            "style-border_radius": 8,
            "style-box_shadow": true,
            "style-color": "#000000",
            "style-background_color": "#ffffff",
            "style-margin": "0 0 16px 0",
            "style-font_size": 16,
            "style-font_family": "",
            "style-font_weight": 400,
            "style-font_style": "normal",
            "style-text_shadow": false,
            "style-underline": false,
        },
        effect: {
            hover: {
                "bigger": false,
                "smaller": false,
                "upper": false,
                "downer": false,
                "lefter": false,
                "righter": false,
                "opacity_50": false,
                "opacity_0": false,
                "rotate_45": false,
                "rotate_45_reverse": false,
                "rotate_90": false,
                "rotate_90_reverse": false,
                "rotate_180": false,
                "rotate_180_reverse": false,
                "rotate_360": false,
                "rotate_360_reverse": false
            },
            "effect-hover_duration": 0.3,
            "effect-animation": 'null',
            "effect-animation_duration": 1
        },
        content: {
            "content-file": null,
            "content-filename": "文件名",
            "content-max_length": 16,
        },
        canDelete: true
    }
};

// 初始化数据
const postData = reactive({
    postTitle: "",
    componentList: [{
        id: generateId(),
        type: "document",
        component: {},
        style: { },
        effect:{},
        content: { "content-cover": "" },
        canDelete: false
    }]
});

const initialPostData = structuredClone(toRaw(postData));

// 聚焦管理
const focusedComponentId = ref(postData.componentList[0].id);

// 当前组件（用于属性面板）
const currentComponent = computed(() => {
    return postData.componentList.find(comp => comp.id === focusedComponentId.value) || postData.componentList[0];
});

// 组件类型标签
const currentComponentTypeLabel = computed(() => {
    const comp = postData.componentList.find(c => c.id === focusedComponentId.value);
    if (!comp) return '无组件';
    const map = { document: "文档", paragraph: "段落", link: "链接", image: "图片", video: "视频", file: "文件" };
    return map[comp.type] || '未知类型';
});

// 非文档组件数量
const nonDocCount = computed(() => 
    postData.componentList.filter(c => c.type !== 'document').length
);

// 排序渲染
const sortedComponents = computed(() => {
    return [...postData.componentList].sort((a, b) => {
        if (a.type === 'document') return -1;
        if (b.type === 'document') return 1;
        return (a.component['component-index'] || 0) - (b.component['component-index'] || 0);
    });
});

// 确保所有组件索引连续且从1开始
function reindexComponents() {
    const nonDocComponents = postData.componentList.filter(c => c.type !== 'document');
    nonDocComponents.forEach((comp, index) => {
        comp.component['component-index'] = index + 1;
    });
}

// 监听组件列表变化，自动重新索引
watch(() => postData.componentList.length, () => {
    reindexComponents();
});

// 修改组件位置
const displayIndex = computed({
    get() {
        const comp = currentComponent.value;
        if (comp.type === 'document') return null;
        const nonDocs = postData.componentList.filter(c => c.type !== 'document');
        const idx = nonDocs.findIndex(c => c.id === comp.id);
        return idx === -1 ? 1 : idx + 1;
    },
    set(newPos) {
        const comp = currentComponent.value;
        if (comp.type === 'document') return;

        const nonDocs = postData.componentList.filter(c => c.type !== 'document');
        const oldIdx = nonDocs.findIndex(c => c.id === comp.id);
        const newIdx = Math.max(0, Math.min(nonDocs.length - 1, newPos - 1));

        if (oldIdx === newIdx) return;

        const fullIndexOld = postData.componentList.findIndex(c => c.id === comp.id);
        const [moved] = postData.componentList.splice(fullIndexOld, 1);

        const nonDocsAfterRemove = postData.componentList.filter(c => c.type !== 'document');
        let insertAt = 0;
        if (newIdx < nonDocsAfterRemove.length) {
            const targetComp = nonDocsAfterRemove[newIdx];
            insertAt = postData.componentList.findIndex(c => c.id === targetComp.id);
        } else {
            insertAt = postData.componentList.length;
        }

        postData.componentList.splice(insertAt, 0, moved);
        reindexComponents();
    }
});

// 添加组件
function addComponent(type) {
    const template = componentEditableProperties[type];
    if (!template) return;

    const newComponent = {
        id: generateId(),
        type: type,
        component: { ...template.component, "component-index": nonDocCount.value + 1 },
        style: { ...template.style },
        effect: { ...template.effect },
        content: { ...template.content },
        canDelete: template.canDelete
    };

    postData.componentList.push(newComponent);
    focusedComponentId.value = newComponent.id;
    menuState.value = false;
}

// 删除组件
function deleteCurrentComponent() {
    const index = postData.componentList.findIndex(c => c.id === focusedComponentId.value);
    if (index !== -1 && postData.componentList[index].canDelete) {
        postData.componentList.splice(index, 1);
        focusedComponentId.value = postData.componentList[0].id;
        reindexComponents();
    }
}

// 文件选择
const currentFileAccept = computed(() => {
    const comp = currentComponent.value;
    if (!comp || !currentFileField.value) return '*/*';
    
    const field = currentFileField.value;
    if (field === 'content-cover') return 'image/*';
    if (comp.type === 'image') return 'image/*';
    if (comp.type === 'video') return 'video/*';
    return '*/*';
});

function triggerFileInput(field) {
    currentFileField.value = field;
    nextTick(() => {
        sharedFileInput.value?.click();
    });
}

function onSharedFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    const comp = currentComponent.value;
    const field = currentFileField.value;

    if (field && comp.content[field] !== undefined) {
        comp.content[field] = file;
        // 如果选择的是封面，删除原有的 web_id
        if (field === 'content-cover' && comp.content['web_id'] !== undefined) {
            delete comp.content['web_id'];
        }
        if (field !== 'content-cover' && comp.content['content-filename'] !== undefined) {
            comp.content['content-filename'] = file.name;
        }
    }

    event.target.value = '';
}

function getObjectURL(file) {
    if (file instanceof File) {
        return URL.createObjectURL(file);
    }
    if (typeof file === 'string' && file.startsWith('/api/file/')) {
        return file;
    }
    return null;
}

// 缩写文本
function abbreviate(text, maxLength) {
    if (!text) return '';
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}

// 拖拽功能
let draggedItem = null;

function onDragStart(event, component) {
    if (component.type === 'document') {
        event.preventDefault();
        return;
    }
    draggedItem = component;
    event.dataTransfer.effectAllowed = 'move';
}

function onDragOver(event) {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'move';
}

function onDrop(event, targetComponent) {
    event.preventDefault();
    if (!draggedItem || draggedItem.id === targetComponent.id || targetComponent.type === 'document') {
        draggedItem = null;
        return;
    }

    const fromIndex = postData.componentList.findIndex(c => c.id === draggedItem.id);
    const toIndex = postData.componentList.findIndex(c => c.id === targetComponent.id);

    if (fromIndex !== -1 && toIndex !== -1) {
        const [item] = postData.componentList.splice(fromIndex, 1);
        postData.componentList.splice(toIndex, 0, item);
        reindexComponents();
    }

    draggedItem = null;
}

// 计算文件哈希
async function calculateFileHash(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = async (e) => {
            try {
                const spark = new SparkMD5.ArrayBuffer();
                spark.append(e.target.result);
                resolve(spark.end());
            } catch (err) {
                reject(err);
            }
        };
        reader.onerror = reject;
        reader.readAsArrayBuffer(file);
    });
}

// 检查上传
function checkUpload(isDraft = false) {
    // 检查标题
    if (postData.postTitle === '') {
        Tip.addTip('error', '缺少帖子标题');
        return;
    }

    // 检查标题长度（限制为最多 24 个字符）
    if (postData.postTitle.length > 24) {
        Tip.addTip('error', '帖子标题过长，最多 24 个字符');
        return;
    }

    // 检查是否有内容组件
    if (postData.componentList.length <= 1) {
        Tip.addTip('error', '缺少帖子内容');
        return;
    }
    
    // 检查封面
    const documentComponent = postData.componentList.find(c => c.type === 'document');
    if (documentComponent) {
        const hasCoverFile = documentComponent.content['content-cover'] instanceof File;
        const hasCoverWebId = documentComponent.content['web_id'];
        if (!hasCoverFile && !hasCoverWebId) {
            Tip.addTip('error', '缺少封面图片');
            focusedComponentId.value = documentComponent.id;
            return;
        }
    }
    
    // 检查其他组件
    for (let component of postData.componentList) {
        if (component.type === 'link') {
            const hasLink = component.content['content-link'] && component.content['content-link'].trim() !== '';
            if (!hasLink) {
                focusedComponentId.value = component.id;
                Tip.addTip('error', '缺少链接');
                return;
            }
        } else if (component.type === 'image') {
            const hasFile = component.content['content-file'] instanceof File;
            const hasWebId = component.content['web_id'];
            if (!hasFile && !hasWebId) {
                Tip.addTip('error', '缺少选择图片');
                focusedComponentId.value = component.id;
                return;
            }
        } else if (component.type === 'video') {
            const hasFile = component.content['content-file'] instanceof File;
            const hasWebId = component.content['web_id'];
            if (!hasFile && !hasWebId) {
                Tip.addTip('error', '缺少选择视频');
                focusedComponentId.value = component.id;
                return;
            }
        } else if (component.type === 'file') {
            const hasFile = component.content['content-file'] instanceof File;
            const hasWebId = component.content['web_id'];
            if (!hasFile && !hasWebId) {
                Tip.addTip('error', '缺少选择文件');
                focusedComponentId.value = component.id;
                return;
            }
        }
    }
    
    isDraftSave.value = isDraft;
    submitConfirmContent.value = '确定要保存修改吗？';
    showUploadConfirm.value = true;
}

const handleUploadYes = () => {
    handleUploadYesCallback();
    showUploadConfirm.value = false;
}

const handleUploadNo = () => {
    showUploadConfirm.value = false;
}

// 上传帖子
async function handleUploadYesCallback() {
    try {
        showProgress.value = true;
        uploadPercent.value = 0;
        uploadStageTitle.value = "准备上传...";

        // 收集需要上传的文件
        const files = {};
        let totalSize = 0;

        for (let comp of postData.componentList) {
            if (comp.content['content-file'] instanceof File) {
                const id = comp.id.toString();
                const file = comp.content['content-file'];
                const file_hash = await calculateFileHash(file);
                files[id] = { file, file_hash };
                totalSize += file.size;
            }
            if (comp.content['content-cover'] instanceof File) {
                const id = comp.id.toString();
                const file = comp.content['content-cover'];
                const file_hash = await calculateFileHash(file);
                files[id] = { file, file_hash };
                totalSize += file.size;
            }
        }

        if (Object.keys(files).length === 0) {
            // 没有新文件需要上传，直接更新帖子
            await updatePost();
            return;
        }

        uploadPercent.value = 15;
        uploadStageTitle.value = "上传文件中...";

        const fileProgress = {};
        Object.keys(files).forEach(id => {
            fileProgress[id] = 0;
        });

        const updateProgress = () => {
            const totalLoaded = Object.values(fileProgress).reduce((sum, loaded) => sum + loaded, 0);
            const percent = totalSize > 0 ? Math.min(100, Math.round((totalLoaded / totalSize) * 100)) : 0;
            uploadPercent.value = 15 + percent * 0.75;
        };

        const uploadPromises = Object.entries(files).map(([id, entry]) => {
            return new Promise((resolve, reject) => {
                fileAjax(
                    entry.file,
                    { file_hash: entry.file_hash },
                    (data) => {
                        if (data?.web_id) {
                            files[id].web_id = data.web_id;
                            fileProgress[id] = entry.file.size;
                            updateProgress();
                            resolve();
                        } else {
                            reject(new Error(`文件 ${id} 未返回 web_id`));
                        }
                    },
                    (error) => {
                        console.error(`文件 ${id} 上传失败:`, error);
                        reject(error);
                    },
                    (progressEvent) => {
                        if (progressEvent.total > 0) {
                            fileProgress[id] = progressEvent.loaded;
                            updateProgress();
                        }
                    }
                );
            });
        });

        await Promise.all(uploadPromises);

        uploadPercent.value = 95;
        uploadStageTitle.value = "更新帖子中...";

        // 更新组件中的 web_id
        const file_ids = Object.keys(files);
        for (let comp of postData.componentList) {
            if (file_ids.includes(comp.id.toString())) {
                if (comp.content['content-file'] !== undefined) {
                    comp.content.web_id = files[comp.id].web_id;
                }
                if (comp.content['content-cover'] !== undefined) {
                    comp.content.web_id = files[comp.id].web_id;
                }
            }
        }

        await updatePost();

    } catch (error) {
        console.error('上传流程中断:', error);
        showProgress.value = false;
        Tip.addTip('error', '文件上传失败，请重试');
    }
}

// 更新帖子
async function updatePost() {
    return new Promise((resolve, reject) => {
        apiAjax(
            "PUT",
            `/api/post/${postId.value}`,
            {
                "content": postData
            },
            function (res) { 
                uploadPercent.value = 100;
                showProgress.value = false;
                
                Tip.addTip('success', '修改保存成功');
                
                // 更新初始数据
                initialPostData.postTitle = postData.postTitle;
                initialPostData.componentList = JSON.parse(JSON.stringify(postData.componentList));
                
                resolve();
            },
            function (error) { 
                showProgress.value = false;
                Tip.addTip('error', error.response?.data?.detail || '更新失败');
                reject(error);
            },
        )
    });
}
</script>

<style scoped>
.bg{
    width: 100%;
    height: 100%;
    padding: 8px;
    display: flex;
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
.title{
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 0 8px var(--primary-shadow);
    margin-bottom: 8px;
    padding: 8px 16px;
}
.title input{
    width: 100%;
    height: 40px;
    border: none;
    outline: none;
    background-color: transparent;
    font-size: 16px;
    font-size: 22px;
    font-weight: bold;
    padding: 0 16px;
}
.title button{
    height: 40px;
    aspect-ratio: 1;
    border: none;
    outline: none;
    background-color: transparent;
    font-size: 16px;
    color: var(--primary-grey_2);
    padding: 0 16px;
    transition: 0.3s all ease;
    font-size: 20px;
}
.title button:hover{
    color: var(--primary-grey_1);
}
.display-box{
    flex: 1;
    height: 100%;
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 0 8px var(--primary-shadow);
    overflow-x: hidden;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
    padding: 8px;
}
.preview-box{
    width: calc(100% - 200px);
    height: 100%;
    display: flex;
    flex-direction: column;
    margin-left: 8px;
}
@media screen and (max-width: 768px) {
    .preview-box{
        width: 100%;
    }
}
.no-component-light{
    margin-top: 8px;
    display: flex;
    justify-content: center;
}
.no-component-light::after{
    content: "这里还没有组件，快右键点击添加吧！";
    font-size: 14px;
    color: var(--primary-grey_2);
}
@media screen and (max-width: 768px) {
    .no-component-light::after{
        content: "这里还没有组件，快长按点击添加吧！";
    }
}
.menu{
    position: fixed;
    background-color: #fff;
    box-shadow: 0 0 8px var(--primary-shadow);
    border-radius: 8px;
    overflow: hidden;
    opacity: 0;
    visibility: hidden;
    transform: translateY(4px);
    transition: 0.3s opacity ease, 0.3s transform ease;
    z-index: 500;
}
.menu.show{
    opacity: 1;
    visibility: visible;
    transform: translateY(0);
}
.menu button{
    width: 100%;
    height: 40px;
    border: none;
    background-color: transparent;
    transition: 0.3s all ease;
    font-size: 14px;
    padding: 4px 8px;
    white-space: nowrap;
}
.menu button svg{
    margin-right: 8px;
    font-size: 20px;
}
.menu button:hover{
    background-color: var(--primary-hover);
}
.menu div{
    margin: 4px 0;
}
.attribute-box{
    width: 200px;
    height: 100%;
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 0 8px var(--primary-shadow);
    padding: 8px;
    overflow-x: hidden;
    overflow-y: auto;
    scrollbar-width: none;
    -ms-overflow-style: none;
}
.attribute-box::-webkit-scrollbar {
    display: none;
    width: 0;
    height: 0;
}
.attribute-box>h5{
    font-weight: bold;
}
.attribute-box>div{
    width: 100%;
    display: flex;
    justify-content: center;
    flex-direction: column;
    margin-bottom: 16PX;
}
.attribute-box>div>div{
    display: flex;
    align-items: center;
    margin-bottom: 8px;
}
.attribute-box>div>div>input,
.attribute-box>div>div>select{
    width: 64px;
    margin: 0 8px;
}
.attribute-box>div>div>input[type="checkbox"]{
    width: 20px;
    height: 20px;
    width: 64px;
    cursor: pointer;
}
.attribute-box>div>div>textarea{
    width: 100%;
    height: 88px;
    resize: none;
}
@media screen and (max-width: 768px) {
    .attribute-box{
        position: absolute;
        z-index: 200;
        height: calc(100% - 80px);
        bottom: 8px;
        transition: 0.3s all ease;
        transform: translateX(calc(-100% + 4px));
    }
    .attribute-box:hover{
        transform: translateX(0);
    }
}
.delete-component-btn{
    width: 90%;
    height: 48px;
    border-radius: 8px;
    background-color: #f64343;
    color: #fff;
    border: none;
    transition: 0.3s all ease;
    margin: auto;
}
.delete-component-btn:hover{
    background-color: #e52f2f;
}
.upload-btn{
    width: 90%;
    height: 48px;
    border-radius: 8px;
    background-color: var(--primary-blue_2);
    color: #fff;
    border: none;
    transition: 0.3s all ease;
    margin: auto;
}
.upload-btn:hover{
    background-color: var(--primary-blue_1);
}
.attribute-box>div>div .choose-file{
    margin-left: 8px;
    background-color: var(--primary-blue_3);
    color: #fff;
    border: none;
    padding: 4px 8px;
    border-radius: 4px;
    box-shadow: 0 0 5px var(--primary-shadow);
    transition: 0.3s all ease;
    font-size: 14px;
}
.attribute-box>div>div .choose-file:hover{
    background-color: var(--primary-blue_2);
}
.component-item{
    width: 100%;
    display: flex;
    justify-content: center;
    cursor: pointer;
    position: relative;
    transition: 0.3s all ease;
    overscroll-behavior: contain
}
.link-component,
.image-component,
.video-component,
.file-component{
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 128px;
    padding: 16px;
}
.link-component>img,
.image-component>img,
.video-component>img,
.file-component>img{
    width: 64px;
}
.link-component>p,
.image-component>p,
.video-component>p,
.file-component>p{
    margin-bottom: 0;
    margin-left: 8px;
}
.line-light{
    content: var(--index);
    background-color: #666;
    position: absolute;
    top: 4px;
    left: 0;
    width: 16px;
    height: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    color: #fff;
    border: none;
    font-size: 11px;
}
.preview-cover{
    width: 100%;
    border-radius: 2px;
    box-shadow: 0 0 5px var(--primary-shadow);
    max-height: 320px;
}
.hover-layer,
.animation-layer{
    display: flex;
    justify-content: center;
    transition: 0.3s all ease;
    border: 2px dashed transparent;
}
.animation-layer{
    width: 100%;
    box-shadow: 0 0 var(--shadow) var(--primary-shadow);
}
.animation-layer:hover{
    border-color: var(--primary-blue_2);
}
.focused .animation-layer{
    border-color: var(--primary-blue_4);
}
.animation-layer>*{
    width: 100%;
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
.title-count{
    color: var(--primary-grey_1);
}
</style>