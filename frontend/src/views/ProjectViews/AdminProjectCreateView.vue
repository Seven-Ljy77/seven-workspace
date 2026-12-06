<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { type PrivateDetailedProject } from '../../types/project';
    import AdminProjectCreate from '../../components/ProjectComponents/AdminProjectCreate.vue';
    import { request } from '../../api/api.ts';
    import { showToast } from '../../utils/toastTrigger.ts';
    import { useRouter } from 'vue-router';

    const router = useRouter()

    // 新建项目的类不需要 created_at 和 updated_at 两个字段
    async function createProject(draft : Omit<PrivateDetailedProject, 'id' | 'created_at' | 'updated_at'>) {
        try {
            await request<null>(`/api/project` , {
                method : "POST",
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
            showToast("创建项目成功" , false)
            router.push("/admin/projects")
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
        <h1>新建项目</h1>
        <BackButton />
    </div>
    <AdminProjectCreate
        v-on:create="createProject"    
    />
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
</style>
