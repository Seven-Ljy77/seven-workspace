<script setup lang="ts">
    import { useRoute } from 'vue-router';
    import { ref , watch } from 'vue';
    import { type PrivateDetailedProject } from '../../types/project';
    import AdminProject from '../../components/AdminProject.vue';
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
</script>

<template>
    <h1>项目详情</h1>
    <p v-if="loading">加载中</p>
    <p v-else-if="err != ``">{{ err }}</p>
    <div v-else-if="project">
        <AdminProject v-bind:project="project"/>
    </div>
</template>