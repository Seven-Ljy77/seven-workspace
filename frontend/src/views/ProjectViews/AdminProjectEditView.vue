<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { useRoute } from 'vue-router';
    import { ref , watch } from 'vue';
    import { type PrivateDetailedProject } from '../../types/project';
    import AdminProjectEdit from '../../components/ProjectComponents/AdminProjectEdit.vue';
    import { request } from '../../api/api.ts';
    import { showToast } from '../../utils/toastTrigger.ts';

    const route = useRoute()
    const project = ref<PrivateDetailedProject | null>(null)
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
            project.value = await request<PrivateDetailedProject>(`/api/project/private/${route.params.id}` , {} , true)
        } catch (error) {
            let msg : string;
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

    async function saveEdit(draft : PrivateDetailedProject) {
        try {
            await request<null>(`/api/project/${project.value?.id}` , {
                method : "PUT",
                headers : {
                    "content-type" : "application/json"
                },
                body : JSON.stringify({
                    "title" : draft.title,
                    "summary" : draft.summary,
                    "description" : draft.description,
                    "source_url" : draft.source_url,
                    "demo_url" : draft.demo_url,
                    "is_completed" : draft.is_completed,
                    "is_public" : draft.is_public,
                    "progress_note" : draft.progress_note,
                    "techtags" : [...draft.project_techtags]
                })
            } , true)
            showToast("修改成功" , false)
        } catch (error) {
            let msg : string
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"

            console.log(msg)
            showToast(msg , true)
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
    <div v-else-if="project">
        <AdminProjectEdit
            v-bind:project="project"
            v-on:save="saveEdit"    
        />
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
