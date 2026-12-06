<!-- 用于管理员修改项目页 frontend\src\views\ProjectViews\AdminProjectEditView.vue 修改项目信息  -->

<script setup lang="ts">
    import { type PrivateDetailedProject } from '../../types/project';
    import { ref } from 'vue';
    import TechTagPicker from './TechTagPicker.vue';

    const props = defineProps<{
        project : PrivateDetailedProject
    }>()

    const emit = defineEmits<{
        save: [project : PrivateDetailedProject]
    }>()

    const draft = ref<PrivateDetailedProject>({
        ...props.project,
        project_techtags: [...props.project.project_techtags],
    })

    function handleSelect(tags : string[]) {
        draft.value.project_techtags = [...tags]
    }
</script>

<template>
    <form class="project-form" v-on:submit.prevent="emit('save' , draft)">
        <div>
            <h3>项目标题</h3>
            <input v-model="draft.title">
        </div>

        <div>
            <h3>项目简介</h3>
            <input v-model="draft.summary">
        </div>

        <div>
            <h3>项目描述</h3>
            <input v-model="draft.description">
        </div>

        <div>
            <h3>项目源码地址</h3>
            <input v-model="draft.source_url">
        </div>

        <div>
            <h3>项目演示地址</h3>
            <input v-model="draft.demo_url">
        </div>

        <div>
            <h3>项目状态</h3>
            <div class="status-controls">
                <button
                    v-on:click="draft.is_completed = true"
                    v-bind:disabled="draft.is_completed"
                    type="button"
                >已完成</button>
                <button
                    v-on:click="draft.is_completed = false"
                    v-bind:disabled="!draft.is_completed"
                    type="button"
                >进行中</button>
            </div>
        </div>

        <div>
            <h3>项目进展说明</h3>
            <input v-model="draft.progress_note">
        </div>

        <div>
            <h3>项目创建时间</h3>
            <input v-model="draft.created_at" disabled>
        </div>

        <div>
            <h3>项目修改时间</h3>
            <input v-model="draft.updated_at" disabled>
        </div>

        <div>
            <h3>项目公开状态</h3>
            <div class="status-controls">
                <button
                    v-on:click="draft.is_public = true"
                    v-bind:disabled="draft.is_public"
                    type="button"
                >公开</button>
                <button
                    v-on:click="draft.is_public = false"
                    v-bind:disabled="!draft.is_public"
                    type="button"
                >未公开</button>
            </div>
        </div>

        <div>
            <h3>项目技术栈标签</h3>
            <TechTagPicker
                v-bind:tags="project.project_techtags"
                v-on:select="handleSelect"
            />
        </div>

        <button type="submit">保存修改</button>
    </form>
</template>

<style lang="css" scoped>
    .project-form {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 1rem 1.25rem;
        max-width: 54rem;
        padding: clamp(1rem, 4vw, 2rem);
    }
    .project-form > div:first-child, .project-form > div:nth-child(2), .project-form > div:nth-child(3), .project-form > div:last-of-type {
        grid-column: 1 / -1;
    }
    h3 {
        margin: 0 0 .35rem;
        font-size: .95rem;
    }
    input {
        box-sizing: border-box;
        width: 100%;
        min-width: 0;
        padding: .7rem .8rem;
        border: 1px solid #becddc;
        border-radius: 8px;
        color: var(--ink);
        background: #fff;
        font: inherit;
    }
    input:disabled {
        background: #f2f5fa;
        color: var(--muted);
    }
    input:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .85rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #fff;
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }
    button:hover:not(:disabled) {
        background: #edf5ff;
    }
    button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }
    .project-form .status-controls > button {
        margin: 0 .35rem .25rem 0;
    }
    .project-form .status-controls > button:disabled {
        background: #dbeafe;
        color: #174b87;
        border-color: #93b5de;
        opacity: 1;
        cursor: default;
    }
    .project-form > button[type="submit"] {
        background: var(--accent);
        border-color: var(--accent);
        color: #fff;
        grid-column: 1 / -1;
        justify-self: start;
    }
    .project-form > button[type="submit"]:hover {
        background: #16487f;
    }
    @media (max-width: 38rem) {
        .project-form {
            grid-template-columns: minmax(0, 1fr);
        }
    }
</style>
