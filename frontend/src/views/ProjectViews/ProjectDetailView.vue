<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { ref, watch } from 'vue';
    import { useRoute } from 'vue-router';
    import { request } from '../../api/api.ts';
    import { type PublicDetailedProject } from '../../types/project';
    import TechTag from '../../components/ProjectComponents/TechTag.vue';
    import { RouterLink } from 'vue-router';
    import { showToast } from '../../utils/toastTrigger.ts';
    import { formatDateTime } from '../../utils/formatTime';

    const route = useRoute()
    const project = ref<PublicDetailedProject | null>(null)
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    watch(
        () => (route.params.id),
        () => (loadProject()),
        { immediate: true }
    )

    async function loadProject() {
        project.value = null
        try {
            err.value = ""
            loading.value = true
            project.value = await request<PublicDetailedProject>(`/api/project/public/${route.params.id}`)
        } catch (error) {
            let msg : string = ""
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"

            console.log(msg)
            err.value = msg
            showToast(msg , true)
        } finally {
            loading.value = false
        }
    }
</script>

<template>
    <div class="page-heading">
        <h1>项目详情</h1>
        <BackButton />
    </div>
    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ``">{{ err }}</p>
    <div class="project-detail" v-else-if="project">
        <h2><RouterLink v-bind:to="`/projects/${project.id}`">{{ project.title }}</RouterLink></h2>
        <p v-if="project.summary">{{ `简介：${project.summary}` }}</p>
        <p v-if="project.description">{{ `详细描述：${project.description}` }}</p>
        <a v-if="project.source_url" v-bind:href="project.source_url">{{ `项目源码地址：${project.source_url}` }}</a>
        <a v-if="project.demo_url" v-bind:href="project.demo_url">{{ `项目演示地址：${project.demo_url}` }}</a>
        <p class="project-status">{{ `项目状态：${project.is_completed ? "已完成" : "进行中"}` }}</p>
        <p v-if="project.progress_note">{{ `项目进展说明：${project.progress_note}` }}</p>
        <p v-if="project.created_at">{{ `项目创建时间：${formatDateTime(project.created_at)}` }}</p>
        <p v-if="project.updated_at">{{ `项目修改时间：${formatDateTime(project.updated_at)}` }}</p>
        <TechTag v-bind:techtags="project.project_techtags"/>
    </div>
</template>

<style lang="css" scoped>
    .page-heading {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        margin-bottom: 1.25rem;
    }
    .page-heading h1 {
        min-width: 0;
        margin: 0;
        overflow-wrap: anywhere;
    }

    h1 {
        margin: 0 0 1.25rem;
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
    }
    .project-detail {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        max-width: 54rem;
        padding: clamp(1rem, 4vw, 2rem);
    }
    .project-detail h2 {
        margin: 0 0 .6rem;
        font-size: 1.3rem;
        line-height: 1.35;
    }
    .project-detail h2 a {
        color: var(--ink);
        text-decoration: none;
    }
    .project-detail a {
        color: var(--accent);
        text-underline-offset: .18em;
    }
    .project-detail a:hover {
        text-decoration: underline;
    }
    .project-detail a:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .project-detail a:not(h2 a) {
        display: block;
    }
    .project-detail p {
        margin: .4rem 0;
        color: var(--muted);
    }
    .project-detail .project-status {
        display: inline-block;
        margin: .45rem .45rem .45rem 0;
        padding: .18rem .6rem;
        border-radius: 99px;
        color: #25486e;
        background: #eaf3ff;
        font-size: .875rem;
    }
    .page-state {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        padding: 1rem 1.25rem;
        color: var(--muted);
    }
    .page-error {
        color: #a22235;
    }
</style>
