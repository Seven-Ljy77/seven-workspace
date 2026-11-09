<script setup lang="ts">
    import { onMounted , ref, useTemplateRef } from 'vue';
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

    const deleteDialog = useTemplateRef<HTMLDialogElement>("deleteDialog")
    const deletedProjectId = ref<number>(0)
    const deletedProjectTitle = ref<string>("")
    function handleDeleteEmit(payload : {id : number , title : string}) {
        deletedProjectId.value = payload.id
        deletedProjectTitle.value = payload.title
        
        deleteDialog.value?.showModal()
    }

    function cancleDeleteProject() {
        deleteDialog.value?.close()
    }

    const deleteLoading = ref<boolean>(false)
    async function deleteProject(id : number) {
        try {
            deleteLoading.value = true
            await request<null>(`/api/project/${id}` , {
                method : "DELETE"
            } , true)

            showToast("删除项目成功" , false)
            PrivateProjectList.value = PrivateProjectList.value.filter(
                project => project.id !== id
            )
            deleteDialog.value?.close()
        } catch (error) {
            let msg : string;
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"

            console.log(msg)
            showToast(msg , true)
        } finally {
            deleteLoading.value = false
        }
    }
</script>

<template>
    <h1>项目列表</h1>
    <RouterLink to="/admin/projects/new">新建项目</RouterLink>
    <p v-if="loading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <p v-else-if="PrivateProjectList.length == 0">暂无项目</p>
    <ol v-else>
        <li v-for="project in PrivateProjectList">
            <AdminProjectList
                v-bind:project="project"
                v-on:delete="handleDeleteEmit"
            />
        </li>
    </ol>

    <dialog ref="deleteDialog">
        <p>确定要删除这个项目吗？</p>
        <p>项目名称：{{ deletedProjectTitle }}</p>
        <button type="button" v-on:click="cancleDeleteProject()" v-bind:disabled="deleteLoading">取消</button>
        <button type="button" v-on:click="deleteProject(deletedProjectId)" v-bind:disabled="deleteLoading">确认删除</button>
    </dialog>
</template>