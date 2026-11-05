<script setup lang="ts">
    import { onMounted , ref } from 'vue';
    import { type PublicProject } from '../../types/project';
    import { server_url } from '../../api/api';
    import Project from '../../components/Project.vue';
    
    const publicProjectList = ref<PublicProject[]>([])
    const loading = ref<boolean>(true)
    const err = ref<string>("")

    onMounted(async() => {
        try {
            const response = await fetch(server_url + "/api/project/public")
            if (!response.ok){
                const data : { detail: string } = await response.json()
                throw new Error(`${response.status} : ${data.detail}`)
            }
            publicProjectList.value = await response.json()
            err.value = ""
        } catch (error : unknown) {
            let msg : string ;
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"

            console.log(msg)
            err.value = msg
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
            <Project v-bind:project="project"/>
        </li>
    </ol>
</template>