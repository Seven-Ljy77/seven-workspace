<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { onMounted , ref } from 'vue';
    import { type PublicProject } from '../../types/project';
    import { request } from '../../api/api.ts';
    import ProjectList from '../../components/ProjectComponents/ProjectList.vue';
    import { showToast } from '../../utils/toastTrigger.ts';
    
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
            <ProjectList v-bind:project="project"/>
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
