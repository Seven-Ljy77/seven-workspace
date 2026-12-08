<!-- 公开项目列表页 -->

<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { onMounted , ref } from 'vue';
    import { type PublicProject } from '../../types/project';
    import { request } from '../../api/api.ts';
    import { showToast } from '../../utils/toastTrigger.ts';
    import TechTag from "../../components/ProjectComponents/TechTag.vue";
    import { RouterLink } from 'vue-router';

    const publicProjectList = ref<PublicProject[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    onMounted(async() => {
        try {
            err.value = ""
            loading.value = true
            publicProjectList.value = await request<PublicProject[]>("/api/project/public")
        } catch (error : unknown) {
            let msg : string ;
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
    })
</script>

<template>
    <div class="page-heading">
        <h1>项目列表</h1>
        <BackButton />
    </div>
    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <p class="page-state" v-else-if="publicProjectList.length == 0">暂无项目</p>
    <div class="project-grid" v-else>
        <div v-for="project in publicProjectList" class="project">
            <h2><RouterLink v-bind:to="`/projects/${project.id}`">{{ project.title }}</RouterLink></h2>
            <p v-if="project.summary">{{ `简介：${project.summary}` }}</p>
            <p class="project-status">{{ `项目状态：${project.is_completed ? "已完成" : "进行中"}` }}</p>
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
    .project-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(min(100%, 19rem), 1fr));
        gap: 1rem;
    }
    .project {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        min-width: 0;
        padding: clamp(1rem, 3vw, 1.5rem);
    }
    .project h2 {
        margin: 0 0 .6rem;
        font-size: 1.3rem;
        line-height: 1.35;
    }
    .project h2 a {
        color: var(--ink);
        text-decoration: none;
        text-underline-offset: .18em;
    }
    .project h2 a:hover {
        text-decoration: underline;
    }
    .project h2 a:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .project p {
        margin: .4rem 0;
        color: var(--muted);
    }
    .project .project-status {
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
