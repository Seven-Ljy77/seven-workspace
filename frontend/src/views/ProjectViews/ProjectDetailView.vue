<script setup lang="ts">
    import { ref, watch } from 'vue';
    import { useRoute } from 'vue-router';
    import { server_url } from '../../api/api';
    import  { type PublicDetailedProject } from '../../types/project';
    import Project from '../../components/Project.vue';

    const route = useRoute()
    const project = ref<PublicDetailedProject | null>(null)
    const loading = ref<boolean>(true)
    const err = ref<string>("")

    watch(
        () => (route.params.id),
        () => (loadProject()),
        { immediate: true }
    )

    async function loadProject() {
        project.value = null
        loading.value = true
        err.value = ""

        try {
            const response = await fetch(server_url + `/api/project/public/${route.params.id}`)
            if (!response.ok){
                const data : { detail: string } = await response.json()
                throw new Error(`${response.status} : ${data.detail}`)
            }
            project.value = await response.json()
            err.value = ""
        } catch (error) {
            let msg : string = ""
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"

            console.log(msg)
            err.value = msg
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
        <Project v-bind:project="project"/>
    </div>

</template>