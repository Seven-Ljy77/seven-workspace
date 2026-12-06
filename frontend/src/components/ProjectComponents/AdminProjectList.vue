<!-- 用于管理员项目列表页 frontend\src\views\ProjectViews\AdminProjectListView.vue -->

<script setup lang="ts">
    import { type PrivateProject , type PrivateDetailedProject } from '../../types/project.ts';
    import { RouterLink } from 'vue-router';
    import TechTag from './TechTag.vue';

    defineProps<{
        project : PrivateProject | PrivateDetailedProject
    }>()

    const emit = defineEmits<{
        delete : [payload : {id : number , title : string}]
    }>()
</script>

<template>
    <h2><RouterLink v-bind:to="`/admin/projects/${project.id}`">{{ `项目标题：${project.title}` }}</RouterLink></h2>
    <p v-if="project.summary">{{ `项目简介：${project.summary}` }}</p>
    <p v-if="'description' in project && project.description">{{ `项目描述：${project.description}` }}</p>
    <a v-if="'source_url' in project && project.source_url" v-bind:href="project.source_url">{{ `项目源码地址：${project.source_url}` }}</a>
    <a v-if="'demo_url' in project && project.demo_url" v-bind:href="project.demo_url">{{ `项目演示地址：${project.demo_url}` }}</a>
    <p class="project-status">{{ `项目状态：${project.is_completed ? "已完成" : "进行中"}` }}</p>
    <p v-if="'progress_note' in project && project.progress_note">{{ `项目进展说明：${project.progress_note}` }}</p>
    <p v-if="'created_at' in project && project.created_at">{{ `项目创建时间：${project.created_at}` }}</p>
    <p v-if="'updated_at' in project && project.updated_at">{{ `项目修改时间：${project.updated_at}` }}</p>
    <p class="project-status" v-if="'is_public' in project">{{ `项目公开状态：${project.is_public ? '公开' : '未公开'}` }}</p>
    <TechTag v-bind:techtags="project.project_techtags"/>
    <button class="danger"
        type="button"
        v-on:click="emit('delete' , {
            id : project.id,
            title : project.title
        })"
    >删除项目</button>
</template>

<style lang="css" scoped>
    h2 {
        margin: 0 0 .6rem;
        font-size: 1.3rem;
        line-height: 1.35;
    }
    h2 a {
        color: var(--ink);
        text-decoration: none;
    }
    a {
        color: var(--accent);
        text-underline-offset: .18em;
    }
    a:hover {
        text-decoration: underline;
    }
    a:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    a:not(h2 a) {
        display: block;
    }
    p {
        margin: .4rem 0;
        color: var(--muted);
    }
    .project-status {
        display: inline-block;
        margin: .45rem .45rem .45rem 0;
        padding: .18rem .6rem;
        border-radius: 99px;
        color: #25486e;
        background: #eaf3ff;
        font-size: .875rem;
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
    button.danger {
        margin-top: .8rem;
    }
    button.danger {
        color: #a22235;
        background: #fff2f3;
        border-color: #efc3ca;
    }
    button.danger:hover:not(:disabled) {
        background: #ffe4e8;
    }
</style>
