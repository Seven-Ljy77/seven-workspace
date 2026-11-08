<script setup lang="ts">
    import { ref, watch } from 'vue';
    import { useRoute } from 'vue-router';
    import { request } from '../../api/api.ts';
    import { type PublicDetailedProject } from '../../types/project';
    import ProjectList from '../../components/ProjectList.vue';
    import { showToast } from '../../utils/toastTrigger.ts';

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
    <h1>项目详情</h1>
    <p v-if="loading">加载中</p>
    <p v-else-if="err != ``">{{ err }}</p>
    <div v-else-if="project">
        <ProjectList v-bind:project="project"/>
    </div>
</template>