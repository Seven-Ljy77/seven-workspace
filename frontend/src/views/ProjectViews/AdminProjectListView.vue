<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { onMounted , ref, useTemplateRef , computed } from 'vue';
    import { type PrivateProject } from '../../types/project';
    import { request } from '../../api/api';
    import { showToast } from '../../utils/toastTrigger';
    import TechTag from '../../components/ProjectComponents/TechTag.vue';
    import { RouterLink } from 'vue-router';
    import listHandle from "../../utils/listHandle.ts";
    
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
    function openDeleteDialog(id : number , title : string) {
        deletedProjectId.value = id
        deletedProjectTitle.value = title
        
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

    const searchText = ref<string>("")
    const sortBy = ref<"created-desc" | "created-asc" | "updated-desc" | "updated-asc">("updated-desc")
    const status = ref<"public" | "private" | "all">("all")
    const shownList = computed(() => {
        return listHandle<PrivateProject>(
            PrivateProjectList.value,
            (x : PrivateProject) => {
                return (
                    (
                        x.title.toLowerCase().includes(searchText.value.trim().toLowerCase()) || 
                        x.summary.toLowerCase().includes(searchText.value.trim().toLowerCase())
                    ) &&
                    (
                        status.value == "all" ? true : (
                            status.value == "public" ? x.is_public == true : x.is_public == false
                        )
                    )
                )
            },
            (a : PrivateProject , b : PrivateProject) => {
                if (sortBy.value == "created-desc") // 最新创建
                    return new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
                if (sortBy.value == "created-asc") // 最早创建
                    return new Date(a.created_at).getTime() - new Date(b.created_at).getTime()
                if (sortBy.value == "updated-desc") // 最近修改
                    return new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
                if (sortBy.value == "updated-asc") // 最早修改
                    return new Date(a.updated_at).getTime() - new Date(b.updated_at).getTime()

                //其实用不到这一行
                return 0;
            }
        )
    })
</script>

<template>
    <div class="page-heading">
        <h1>项目列表</h1>
        <BackButton />
    </div>
    <RouterLink class="create-link" to="/admin/projects/new">新建项目</RouterLink>
    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <p class="page-state" v-else-if="PrivateProjectList.length == 0">暂无项目</p>
    <div v-else>
        <input placeholder="搜索项目标题或简介" v-model="searchText">

        <select v-model="status">
            <option value="all">全部状态</option>
            <option value="public">公开</option>
            <option value="private">未公开</option>
        </select>

        <select v-model="sortBy">
            <option value="created-desc">最新创建</option>
            <option value="created-asc">最早创建</option>
            <option value="updated-desc">最近修改</option>
            <option value="updated-asc">最早修改</option>
        </select>

        <p class="page-state" v-if="shownList.length == 0">没有符合条件的项目</p>
        
        <ol v-else>
            <li v-for="project in shownList">
                <h2><RouterLink v-bind:to="`/admin/projects/${project.id}`">{{ `项目标题：${project.title}` }}</RouterLink></h2>
                <p v-if="project.summary">{{ `项目简介：${project.summary}` }}</p>
                <p class="project-status">{{ `项目状态：${project.is_completed ? "已完成" : "进行中"}` }}</p>
                <p class="project-status">{{ `项目公开状态：${project.is_public ? '公开' : '未公开'}` }}</p>
                <TechTag v-bind:techtags="project.project_techtags"/>
                <button class="danger"
                    type="button"
                    v-on:click="openDeleteDialog(project.id , project.title)"
                >删除项目</button>
            </li>
        </ol>
    </div>

    
    <dialog ref="deleteDialog">
        <p>确定要删除这个项目吗？</p>
        <p>项目名称：{{ deletedProjectTitle }}</p>
        <button type="button" v-on:click="cancleDeleteProject()" v-bind:disabled="deleteLoading">取消</button>
        <button class="danger" type="button" v-on:click="deleteProject(deletedProjectId)" v-bind:disabled="deleteLoading">确认删除</button>
    </dialog>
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
    .create-link {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .85rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #fff;
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
        background: var(--accent);
        border-color: var(--accent);
        color: #fff;
    }
    .create-link:hover {
        background: #16487f;
    }
    .create-link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    ol {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr));
        gap: 1rem;
        margin: 1rem 0 0;
        padding: 0;
        list-style: none;
    }
    li {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        min-width: 0;
        padding: clamp(1rem, 3vw, 1.5rem);
    }
    li h2 {
        margin: 0 0 .6rem;
        font-size: 1.3rem;
        line-height: 1.35;
    }
    li h2 a {
        color: var(--ink);
        text-decoration: none;
        text-underline-offset: .18em;
    }
    li h2 a:hover {
        text-decoration: underline;
    }
    li h2 a:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    li p {
        margin: .4rem 0;
        color: var(--muted);
    }
    li .project-status {
        display: inline-block;
        margin: .45rem .45rem .45rem 0;
        padding: .18rem .6rem;
        border-radius: 99px;
        color: #25486e;
        background: #eaf3ff;
        font-size: .875rem;
    }
    li button.danger {
        margin-top: .8rem;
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
    dialog {
        box-sizing: border-box;
        width: min(28rem, calc(100% - 2rem));
        padding: clamp(1rem, 4vw, 1.65rem);
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        color: var(--ink);
        overflow-wrap: anywhere;
    }
    dialog::backdrop {
        background: #13243b88;
    }
    dialog p {
        margin: 0 0 .85rem;
    }
    dialog button {
        margin: .45rem .35rem 0 0;
    }
    button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .85rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #fff;
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }
    button:hover:not(:disabled) {
        background: #edf5ff;
    }
    button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }
    button.danger {
        color: #a22235;
        background: #fff2f3;
        border-color: #efc3ca;
    }
    button.danger:hover:not(:disabled) {
        background: #ffe4e8;
    }
</style>
