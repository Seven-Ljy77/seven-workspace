<script setup lang="ts">
    import { onMounted , ref } from 'vue';
    import { type PrivateProject } from '../../types/project';
    import { request } from '../../api/api';
    import { showToast } from '../../utils/toastTrigger';
    import AdminProjectList from '../../components/AdminProjectList.vue';
    import { RouterLink } from 'vue-router';
    
    const PrivateProjectList = ref<PrivateProject[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    onMounted(async() => {
        try {
            loading.value = true
            err.value = ""
            PrivateProjectList.value = await request<PrivateProject[]>("/api/project/private" , {} , true)
        } catch (error) {
            let msg : string
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"

            console.log(msg)
            showToast(msg , true)
            err.value = msg
        } finally {
            loading.value = false
        }
    })
</script>

<template>
    <h1>项目列表</h1>
    <RouterLink to="/admin/projects/new">新建项目</RouterLink>
    <p v-if="loading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <p v-else-if="PrivateProjectList.length == 0">暂无项目</p>
    <ol v-else>
        <li v-for="project in PrivateProjectList">
            <AdminProjectList v-bind:project="project"/>
        </li>
    </ol>
</template>