<!-- 公开项目列表页 -->

<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { onMounted , ref , computed } from 'vue';
    import { type PublicProject } from '../../types/project';
    import { request, server_url } from '../../api/api.ts';
    import { showToast } from '../../utils/toastTrigger.ts';
    import TechTag from "../../components/ProjectComponents/TechTag.vue";
    import { RouterLink } from 'vue-router';
    import listHandle from "../../utils/listHandle.ts";
    import TechTagPicker from "../../components/ProjectComponents/TechTagPicker.vue";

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

    const searchText = ref<string>("")
    const sortBy = ref<"created-desc" | "created-asc" | "updated-desc" | "updated-asc">("updated-desc")
    const shownList = computed(() => {
        return listHandle<PublicProject>(
            publicProjectList.value,
            (x : PublicProject) => {
                let techBool = true
                for (const tag of selectedTechTags.value) {
                    if (!x.project_techtags.includes(tag)) {
                        techBool = false
                        break
                    }
                }

                return (x.title.toLowerCase().includes(searchText.value.trim().toLowerCase()) || 
                    x.summary.toLowerCase().includes(searchText.value.trim().toLowerCase())) && techBool
            },
            (a : PublicProject , b : PublicProject) => {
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

    // 记录哪些项目的封面请求失败，需要用占位符来填充
    const errProjectIDSet = ref<Set<number>>(new Set<number>)
</script>

<template>
    <div class="page-heading">
        <h1>项目列表</h1>
        <BackButton />
    </div>
    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <p class="page-state" v-else-if="publicProjectList.length == 0">暂无项目</p>

    <div class="list-body" v-else>
        <input class="search" type="search" placeholder="搜索项目标题或简介" v-model="searchText">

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

        <div class="project-grid" v-else>
            <div v-for="project in shownList" class="project">
                <div class="project-cover">
                    <img
                        v-if="!errProjectIDSet.has(project.id)"
                        :src="`${server_url}/api/project/${project.id}/cover/thumbnail`"
                        :alt="`${project.title} 封面`"
                        loading="lazy"
                        decoding="async"
                        @error="errProjectIDSet.add(project.id)"
                    />
                    <span v-else aria-hidden="true">&lt;/&gt;</span>
                </div>
                <div class="project-top">
                    <h2><RouterLink :to="`/projects/${project.id}`">{{ project.title }}</RouterLink></h2>
                    <span class="project-status" :class="{ complete: project.is_completed }">
                        {{ project.is_completed ? '已完成' : '进行中' }}
                    </span>
                </div>
                <p v-if="project.summary">{{ project.summary }}</p>
                <TechTag v-bind:techtags="project.project_techtags"/>
            </div>
        </div>
    </div>
    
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

    .project-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(min(100%, 19rem), 1fr));
        gap: 1rem;
    }
    .project {
        min-width: 0;
        padding: 1.25rem;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
        transition: border-color .15s, box-shadow .15s;
    }
    .project:hover {
        border-color: #457abe;
        box-shadow: 0 8px 28px #1f68c51c;
    }

    .project h2 {
        min-width: 0;
        margin: 0;
        overflow-wrap: anywhere;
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
    /* 封面 : 抵消卡片内边距 , 贴着卡片上沿 , 固定 16:9 */
    .project-cover {
        position: relative;
        display: grid;
        place-items: center;
        aspect-ratio: 16 / 9;
        margin: -1.25rem -1.25rem 1rem;
        overflow: hidden;
        border-radius: 15px 15px 0 0;
        background: var(--soft);
        color: var(--accent);
        font: 600 2.4rem Consolas, monospace;
    }
    /* 绝对定位 : 图片原始比例再高也不会撑开封面区域 */
    .project-cover img {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    /* 标题行 : 标题在左 (过长时换行) , 状态在右且不换行 */
    .project-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: .75rem;
        margin-bottom: .5rem;
    }
    .project-status {
        flex: none;
        color: var(--accent);
        font: 500 .85rem 'Microsoft YaHei', sans-serif;
    }
    .project-status::before {
        content: '';
        display: inline-block;
        width: .45rem;
        height: .45rem;
        margin-right: .45rem;
        border-radius: 50%;
        background: currentColor;
        vertical-align: middle;
    }
    .complete { color: var(--success); }
    .project h2 a::after {
        content: ' ↗';
        color: var(--accent);
        font-weight: 400;
    }
    .project :deep(.tag-label) { display: none; }
    .project :deep(.tag-section) { margin-top: 1.25rem; }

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
    .project {
        position: relative;   /* 并到现有的 .project 规则里 */
        cursor: pointer;
    }
    .project h2 a::before {
        content: '';
        position: absolute;
        inset: 0;             /* 铺满整张卡片 */
    }
</style>
