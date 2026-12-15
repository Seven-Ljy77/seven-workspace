<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { type PublicEssay } from "../../types/essay.ts";
    import { onMounted , ref , computed } from "vue";
    import { request } from "../../api/api.ts";
    import { showToast } from "../../utils/toastTrigger.ts";
    import { RouterLink } from "vue-router";
    import listHandle from "../../utils/listHandle.ts";

    const essayList = ref<PublicEssay[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    onMounted(async () => {
        try {
            err.value = ""
            loading.value = true
            essayList.value = await request<PublicEssay[]>("/api/essay")
        } catch (error : unknown) {
            const msg = error instanceof Error ? error.message : "未知错误"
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
        return listHandle<PublicEssay>(
            essayList.value,
            (x : PublicEssay) => {return x.title.toLowerCase().includes(searchText.value.trim().toLowerCase())},
            (a : PublicEssay , b : PublicEssay) => {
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
        <h1>杂谈列表</h1>
        <BackButton />
    </div>

    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <p class="page-state" v-else-if="essayList.length == 0">暂无杂谈</p>
    <div class="list-body" v-else>
        
        <input class="search" type="search" placeholder="搜索杂谈标题" v-model="searchText">

        <select class="filter" v-model="sortBy">
            <option value="created-desc">最新创建</option>
            <option value="created-asc">最早创建</option>
            <option value="updated-desc">最近修改</option>
            <option value="updated-asc">最早修改</option>
        </select>
        
        <p class="page-state" v-if="shownList.length == 0">没有符合条件的杂谈</p>

        <ul class="essay-list" v-else>
            <li class="essay-item" v-for="essay in shownList">
                <RouterLink
                    class="essay-link"
                    :to="`/essays/${essay.id}`"
                >{{ essay.title }}</RouterLink>
            </li>
        </ul>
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

    .essay-list {
        display: grid;
        gap: .75rem;
        margin: 0;
        padding: 0;
        list-style: none;
    }
    .essay-item {
        min-width: 0;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
        transition: border-color .15s, box-shadow .15s;
    }
    .essay-item:hover {
        border-color: #457abe;
        box-shadow: 0 8px 28px #1f68c51c;
    }

    /* 整张卡片都可点击 */
    .essay-link {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        padding: 1rem 1.25rem;
        border-radius: 16px;
        color: var(--ink);
        font-weight: 600;
        text-decoration: none;
        overflow-wrap: anywhere;
    }
    .essay-link::after {
        content: "↗";
        color: var(--accent);
    }
    .essay-link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }
</style>
