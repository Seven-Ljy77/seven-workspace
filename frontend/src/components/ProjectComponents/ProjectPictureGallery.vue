<script setup lang="ts">
    import { server_url } from '../../api/api';
    import { type PublicDetailedProject } from '../../types/project';
    import { ref, useTemplateRef } from 'vue';

    const props = defineProps<{
        project : PublicDetailedProject
    }>()

    const current_picture_index = ref<number>(0)


    const lightbox = useTemplateRef<HTMLDialogElement>("lightbox")

    function step(d : number) {
        const n = props.project.pictures.length
        current_picture_index.value = (current_picture_index.value + d + n) % n
    }
</script>

<template>
    <div class="gallery" v-if="project.pictures.length > 0">
        <div class="stage">
            <img
                class="stage-image"
                :src="`${server_url}/api/project/${project.id}/picture/${project.pictures[current_picture_index].id}`"
                :alt="`${project.title} 图片 ${current_picture_index + 1}`"
                @click="lightbox?.showModal()"
            >

            <template v-if="project.pictures.length > 1">
                <button
                    class="arrow prev"
                    type="button"
                    aria-label="上一张"
                    @click="step(-1)"
                >{{ '<' }}</button>
                <button
                    class="arrow next"
                    type="button"
                    aria-label="下一张"
                    @click="step(1)"
                >{{ '>' }}</button>
                <span class="position">{{ current_picture_index + 1 }} / {{ project.pictures.length }}</span>
            </template>
        </div>

        <div class="thumbs" v-if="project.pictures.length > 1">
            <button
                v-for="(picture , index) in project.pictures"
                :key="picture.id"
                class="thumb"
                :class="{ active: index == current_picture_index }"
                type="button"
                @click="current_picture_index = index"
            >
                <img
                    :src="`${server_url}/api/project/${project.id}/picture/${picture.id}/thumbnail`"
                    :alt="`项目缩略图 ${index + 1}`"
                >
            </button>
        </div>

        <dialog
            class="lightbox"
            ref="lightbox"
            @click.self="lightbox?.close()"
            @keydown.left="step(-1)"
            @keydown.right="step(1)"
        >
            <img
                :src="`${server_url}/api/project/${project.id}/picture/${project.pictures[current_picture_index].id}`"
                :alt="`${project.title} 图片 ${current_picture_index + 1}`"
            >
            <button class="close" type="button" aria-label="关闭" @click="lightbox?.close()">✕</button>
            <template v-if="project.pictures.length > 1">
                <button class="arrow prev" type="button" aria-label="上一张" @click="step(-1)">&lt;</button>
                <button class="arrow next" type="button" aria-label="下一张" @click="step(1)">&gt;</button>
            </template>
        </dialog>
    </div>    
</template>

<style lang="css" scoped>
    .gallery {
        min-width: 0;
        padding: .8rem;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
    }

    /* 大图 : 固定 16:9 , 其他比例的截图完整显示 , 不裁剪 */
    .stage {
        position: relative;
        aspect-ratio: 16 / 9;
        overflow: hidden;
        border-radius: 10px;
        background: var(--soft);
    }
    .stage-image {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        object-fit: contain;
    }

    .arrow {
        position: absolute;
        top: 50%;
        transform: translateY(-50%);
        width: 2.3rem;
        height: 2.3rem;
        border: 0;
        border-radius: 8px;
        background: #0007;
        color: #fff;
        font: 600 1.1rem Consolas, monospace;
        cursor: pointer;
        transition: opacity .15s;
    }
    .prev { left: .6rem; }
    .next { right: .6rem; }
    /* 有鼠标时悬停才显示箭头 ; 触屏设备一直显示 */
    @media (hover: hover) {
        .arrow { opacity: 0; }
        .stage:hover .arrow,
        .arrow:focus-visible { opacity: 1; }
    }

    .position {
        position: absolute;
        right: .7rem;
        bottom: .7rem;
        padding: .1rem .7rem;
        border-radius: 999px;
        background: #000a;
        color: #fff;
        font-size: .8rem;
    }

    /* 缩略图条 : 放不下时横向滚动 */
    .thumbs {
        display: flex;
        gap: .55rem;
        margin-top: .7rem;
        padding-bottom: .2rem;
        overflow-x: auto;
    }
    .thumb {
        flex: none;
        width: 5.6rem;
        aspect-ratio: 16 / 9;
        padding: 0;
        overflow: hidden;
        border: 2px solid transparent;
        border-radius: 7px;
        background: var(--soft);
        opacity: .6;
        cursor: pointer;
    }
    .thumb img {
        display: block;
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    .thumb:hover { opacity: 1; }
    .thumb.active {
        border-color: var(--accent);
        opacity: 1;
    }
    .arrow:focus-visible,
    .thumb:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: -2px;
    }

    .stage-image { cursor: zoom-in; }

    /* 铺满屏幕 ; 只在打开时设置 display , 否则关闭状态也会显示 */
    .lightbox {
        width: 100%;
        height: 100%;
        max-width: none;
        max-height: none;
        padding: 2rem;
        border: 0;
        background: #000d;
        box-sizing: border-box;
    }
    .lightbox[open] {
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .lightbox img {
        max-width: 100%;
        max-height: 100%;
    }
    .close {
        position: absolute;
        top: 1rem;
        right: 1rem;
        width: 2.5rem;
        height: 2.5rem;
        border: 0;
        border-radius: 8px;
        background: #fff2;
        color: #fff;
        cursor: pointer;
    }
    .lightbox .arrow { opacity: 1; }
</style>
