<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { onMounted , ref, useTemplateRef , computed } from 'vue';
    import { type PrivateProject } from '../../types/project';
    import { request } from '../../api/api';
    import { showToast } from '../../utils/toastTrigger';
    import TechTag from '../../components/ProjectComponents/TechTag.vue';
    import { RouterLink } from 'vue-router';
    import listHandle from "../../utils/listHandle.ts";
    import TechTagPicker from "../../components/ProjectComponents/TechTagPicker.vue";
    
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
                let techBool = true
                for (const tag of selectedTechTags.value) {
                    if (!x.project_techtags.includes(tag)) {
                        techBool = false
                        break
                    }
                }

                return (
                    (
                        x.title.toLowerCase().includes(searchText.value.trim().toLowerCase()) || 
                        x.summary.toLowerCase().includes(searchText.value.trim().toLowerCase())
                    ) &&
                    (
                        status.value == "all" ? true : (
                            status.value == "public" ? x.is_public == true : x.is_public == false
                        )
                    ) && techBool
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

    const selectedTechTags = ref<string[]>([])
    function handleSelect(tags : string[]) {
        selectedTechTags.value = [...tags]
    }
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
    <div class="list-body" v-else>
        <input class="search" type="search" placeholder="搜索项目标题或简介" v-model="searchText">

        <select class="filter" v-model="status">
            <option value="all">全部状态</option>
            <option value="public">公开</option>
            <option value="private">未公开</option>
        </select>

        <select class="filter" v-model="sortBy">
            <option value="created-desc">最新创建</option>
            <option value="created-asc">最早创建</option>
            <option value="updated-desc">最近修改</option>
            <option value="updated-asc">最早修改</option>
        </select>

        <div class="tag-filter">
            <p class="tag-filter-label">按技术栈标签筛选</p>
            <TechTagPicker
                :tags="selectedTechTags"
                @select="handleSelect"
            />
            <button class="clear-tags" type="button" v-if="selectedTechTags.length > 0" @click="selectedTechTags = []">清除筛选</button>
        </div>

        <p class="page-state" v-if="shownList.length == 0">没有符合条件的项目</p>
        
        <ol class="project-grid" v-else>
            <li class="project" v-for="project in shownList">
                <h2><RouterLink v-bind:to="`/admin/projects/${project.id}`">{{ `项目标题：${project.title}` }}</RouterLink></h2>
                <p v-if="project.summary">{{ `项目简介：${project.summary}` }}</p>
                <p class="project-status">{{ `项目状态：${project.is_completed ? "已完成" : "进行中"}` }}</p>
                <p class="project-status" :class="project.is_public ? 'is-public' : 'is-private'">{{ `项目公开状态：${project.is_public ? '公开' : '未公开'}` }}</p>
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
        border-left: .25rem solid var(--accent);
        padding-left: .75rem;
        min-width: 0;
        margin: 0;
        overflow-wrap: anywhere;
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
    }

    .page-state {
        margin: 0;
        padding: 2rem 1.25rem;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        color: var(--muted);
        text-align: center;
    }
    .page-error {
        border-color: var(--danger-line);
        color: var(--danger);
    }

    /* 工具栏 : 搜索框占满剩余宽度 , 下拉框靠右 , 列表独占下一行 */
    .list-body {
        display: flex;
        flex-wrap: wrap;
        gap: .75rem;
    }
    .list-body > * {
        flex: 1 1 100%;
        min-width: 0;
    }
    .list-body > .search {
        flex: 1 1 14rem;
    }
    .list-body > .filter {
        flex: 0 0 auto;
        cursor: pointer;
    }
    @media (max-width: 30rem) {
        .list-body > .filter {
            flex: 1 1 8rem;
        }
    }

    .list-body > .search,
    .list-body > .filter {
        box-sizing: border-box;
        min-width: 0;
        min-height: 2.75rem;
        padding: .6rem .8rem;
        border: 1px solid var(--control-line);
        border-radius: 8px;
        background-color: var(--field);
        color: var(--ink);
        font: inherit;
    }
    .list-body > .search:focus-visible,
    .list-body > .filter:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }
    .list-body > .search:disabled,
    .list-body > .filter:disabled {
        background-color: var(--soft);
        color: var(--muted);
    }

    .create-link {
        margin-bottom: 1rem;
    }

    .create-link {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .95rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--panel);
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }
    .create-link:hover:not(:disabled) {
        background: var(--hover);
    }
    .create-link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .create-link:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .create-link {
        background: var(--primary);
        border-color: var(--accent);
        color: #fff;
    }
    .create-link:hover:not(:disabled) {
        background: #2254b8;
    }

    .project-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(min(100%, 19rem), 1fr));
        gap: 1rem;
        margin: 0;
        padding: 0;
        list-style: none;
    }
    .project {
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        min-width: 0;
        padding: 1.25rem;
        overflow-wrap: anywhere;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
    }

    .project h2 {
        margin: 0 0 .5rem;
        font-size: 1.2rem;
        line-height: 1.4;
    }
    .project h2 a {
        color: var(--ink);
        text-decoration: none;
    }
    .project h2 a:hover {
        color: var(--accent);
    }
    .project h2 a:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .project p {
        margin: .4rem 0;
        color: var(--muted);
    }
    .project .project-status {
        display: inline-block;
        margin: 0;
        padding: .15rem .65rem;
        border-radius: 999px;
        font-size: .82rem;
        font-weight: 600;
        margin: .25rem .4rem .5rem 0;
        background: var(--soft);
        color: var(--selected-ink);
    }
    .project .project-status.is-public {
        background: var(--success-bg);
        color: var(--success);
    }
    .project .project-status.is-private {
        background: var(--soft);
        color: var(--muted);
    }

    /* 删除按钮贴住卡片底部 , 同一行的卡片对齐 */
    .project > button {
        margin-top: auto;
    }

    .project > button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .95rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--panel);
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }
    .project > button:hover:not(:disabled) {
        background: var(--hover);
    }
    .project > button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .project > button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .project > button.danger {
        background: var(--danger-bg);
        border-color: var(--danger-line);
        color: var(--danger);
    }
    .project > button.danger:hover:not(:disabled) {
        background: var(--danger-hover);
    }

    /* 确认框 */
    dialog {
        box-sizing: border-box;
        width: min(28rem, calc(100% - 2rem));
        padding: clamp(1rem, 4vw, 1.65rem);
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 12px 40px #0006;
        color: var(--ink);
        overflow-wrap: anywhere;
    }
    dialog::backdrop {
        background: #01040ac9;
        backdrop-filter: blur(5px);
    }
    dialog h2 {
        margin: 0 0 .85rem;
        font-size: 1.15rem;
    }
    dialog p {
        margin: 0 0 .85rem;
    }

    dialog button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .95rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--panel);
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }
    dialog button:hover:not(:disabled) {
        background: var(--hover);
    }
    dialog button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    dialog button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    dialog button {
        margin: .45rem .5rem 0 0;
    }

    dialog button.danger {
        background: var(--danger-bg);
        border-color: var(--danger-line);
        color: var(--danger);
    }
    dialog button.danger:hover:not(:disabled) {
        background: var(--danger-hover);
    }

    /* 技术栈标签筛选 : 标题独占一行 , 下面是标签 , 清除按钮跟在最后 */
    .tag-filter {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: .5rem .75rem;
        padding: .85rem 1.25rem;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
    }
    .tag-filter-label {
        flex: 1 1 100%;
        margin: 0;
        color: var(--muted);
        font-size: .875rem;
        font-weight: 600;
    }
    .tag-filter > :not(.tag-filter-label):not(.clear-tags) {
        flex: 1 1 auto;
        min-width: 0;
    }
    .clear-tags {
        min-height: 2.2rem;
        padding: .3rem .85rem;
        border: 1px solid var(--danger-line);
        border-radius: 999px;
        background: var(--danger-bg);
        color: var(--danger);
        font: inherit;
        font-size: .875rem;
        font-weight: 600;
        cursor: pointer;
    }
    .clear-tags:hover {
        background: var(--danger-hover);
    }
    .clear-tags:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
</style>
