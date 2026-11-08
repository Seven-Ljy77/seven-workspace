<!-- 用于管理员修改项目页 frontend\src\views\ProjectViews\AdminProjectEditView.vue 修改项目信息  -->

<script setup lang="ts">
    import { type PrivateDetailedProject } from '../types/project';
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
    <form v-on:submit.prevent="emit('save' , draft)">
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
            <div>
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
            <div>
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
