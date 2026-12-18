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
    import ProjectPictureGallery from "../../components/ProjectComponents/ProjectPictureGallery.vue";

    const route = useRoute()
    const project = ref<PublicDetailedProject | null>(null)
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    watch(
        () => (route.params.id),
        () => (loadProject()),
        { immediate: true }
    )

    watch(
        () => project.value?.title,
        (title) => {
            if (title)
                document.title = `${title} · Seven's Workspace`
        }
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
    <div class="detail-layout" :class="{ 'with-gallery': project.pictures.length > 0 }" v-else-if="project">
        <ProjectPictureGallery :project="project"/>

        <div class="project-detail">
            <h2><RouterLink v-bind:to="`/projects/${project.id}`">{{ project.title }}</RouterLink></h2>
            <p v-if="project.summary">{{ `简介：${project.summary}` }}</p>
            <p v-if="project.description">{{ `详细描述：${project.description}` }}</p>
            <a class="project-link" v-if="project.source_url" v-bind:href="project.source_url">{{ `项目源码地址：${project.source_url}` }}</a>
            <a class="project-link" v-if="project.demo_url" v-bind:href="project.demo_url">{{ `项目演示地址：${project.demo_url}` }}</a>
            <p class="project-status">{{ `项目状态：${project.is_completed ? "已完成" : "进行中"}` }}</p>
            <p v-if="project.progress_note">{{ `项目进展说明：${project.progress_note}` }}</p>
            <p class="project-meta" v-if="project.created_at">{{ `项目创建时间：${formatDateTime(project.created_at)}` }}</p>
            <p class="project-meta" v-if="project.updated_at">{{ `项目修改时间：${formatDateTime(project.updated_at)}` }}</p>
            <TechTag v-bind:techtags="project.project_techtags"/>
        </div>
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
        border-left: .25rem solid var(--accent);
        padding-left: .75rem;
        min-width: 0;
        margin: 0;
        overflow-wrap: anywhere;
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
    }

    .page-state {
        margin: 0;
        padding: 1.5rem 1.25rem;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        color: var(--muted);
        text-align: center;
    }
    .page-error {
        border-color: var(--danger-line);
        color: var(--danger);
    }

    /* 有图片时左图右信息 , 窄屏上下排列 ; 没有图片时信息卡片占满整行 */
    .detail-layout {
        display: grid;
        grid-template-columns: minmax(0, 1fr);
        gap: 1.25rem;
        align-items: start;
    }
    @media (min-width: 52rem) {
        .detail-layout.with-gallery {
            grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr);
        }
    }

    .project-detail {
        min-width: 0;
        padding: clamp(1rem, 4vw, 2rem);
        overflow-wrap: anywhere;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
    }
    .project-detail h2 {
        margin: 0 0 1rem;
        padding-bottom: .75rem;
        border-bottom: 1px solid var(--line);
        font-size: 1.5rem;
        line-height: 1.35;
    }
    .project-detail h2 a {
        color: var(--ink);
        text-decoration: none;
    }
    .project-detail p {
        margin: .6rem 0;
        white-space: pre-wrap;
    }
    .project-link {
        display: block;
        margin: .6rem 0;
        color: var(--accent);
        text-underline-offset: .18em;
    }
    .project-detail a:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .project-detail .project-status {
        display: inline-block;
        margin: 0;
        padding: .15rem .65rem;
        border-radius: 999px;
        font-size: .82rem;
        font-weight: 600;
        background: var(--soft);
        color: var(--selected-ink);
    }
    .project-detail .project-meta {
        margin: .15rem 0;
        color: var(--muted);
        font-size: .875rem;
    }
</style>
