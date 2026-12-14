<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { type PublicNote } from "../../types/note.ts";
    import { computed, onMounted , ref } from "vue";
    import { request } from "../../api/api.ts";
    import { showToast } from "../../utils/toastTrigger.ts";
    import { RouterLink } from "vue-router";
    import listHandle from "../../utils/listHandle.ts";

    const noteList = ref<PublicNote[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    onMounted(async () => {
        try {
            err.value = ""
            loading.value = true
            noteList.value = await request<PublicNote[]>("/api/note")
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
        return listHandle<PublicNote>(
            noteList.value,
            (x : PublicNote) => {return x.title.toLowerCase().includes(searchText.value.trim().toLowerCase())},
            (a : PublicNote , b : PublicNote) => {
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
        <h1>笔记列表</h1>
        <BackButton />
    </div>

    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <p class="page-state"  v-else-if="noteList.length == 0">暂无笔记</p>
    <div v-else>
        
        <input placeholder="搜索笔记标题" v-model="searchText">

        <select v-model="sortBy">
            <option value="created-desc">最新创建</option>
            <option value="created-asc">最早创建</option>
            <option value="updated-desc">最近修改</option>
            <option value="updated-asc">最早修改</option>
        </select>

        
        <p class="page-state" v-if="shownList.length == 0">没有符合条件的笔记</p>

        <ul class="note-list" v-else>
            <li class="note-item" v-for="note in shownList">
                <RouterLink
                    class="note-link"
                    :to="`/notes/${note.id}`"
                >{{ note.title }}</RouterLink>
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

    /* 笔记列表：每条笔记一张整行卡片，整张卡片都可点击 */
    .note-list {
        display: grid;
        gap: .75rem;
        margin: 0;
        padding: 0;
        list-style: none;
    }
    .note-item {
        min-width: 0;
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 12px;
        box-shadow: 0 6px 22px #183b5b0a;
        transition: border-color .15s, box-shadow .15s;
    }
    .note-item:hover {
        border-color: #a9c4e4;
        box-shadow: 0 10px 28px #183b5b14;
    }
    .note-link {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        padding: 1rem 1.25rem;
        border-radius: 12px;
        color: var(--ink);
        font-size: 1.05rem;
        font-weight: 650;
        line-height: 1.5;
        text-decoration: none;
    }
    .note-link::after {
        content: "→";
        flex-shrink: 0;
        color: var(--accent);
        transition: transform .15s;
    }
    .note-link:hover {
        color: var(--accent);
    }
    .note-item:hover .note-link::after {
        transform: translateX(.2rem);
    }
    .note-link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }
</style>