<script setup lang="ts">
    import { onMounted , ref } from 'vue';
    import { type PublicProject } from '../../types/project';
    import { request } from '../../api/api.ts';
    import ProjectList from '../../components/ProjectList.vue';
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
    <h1>项目列表</h1>
    <p v-if="loading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <p v-else-if="publicProjectList.length == 0">暂无项目</p>
    <ol v-else>
        <li v-for="project in publicProjectList">
            <ProjectList v-bind:project="project"/>
        </li>
    </ol>
</template>