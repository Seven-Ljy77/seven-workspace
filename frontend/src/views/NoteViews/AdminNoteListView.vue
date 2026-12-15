<script setup lang="ts">
    import BackButton from '../../components/BackButton.vue';
    import { onMounted, ref, useTemplateRef , computed } from 'vue';
    import { type PrivateNote } from '../../types/note.ts';
    import { request } from '../../api/api.ts';
    import { showToast } from '../../utils/toastTrigger.ts';
    import listHandle from '../../utils/listHandle.ts';

    const noteList = ref<PrivateNote[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    onMounted(async() => {
        try {
            loading.value = true
            err.value = ""
            noteList.value = await request<PrivateNote[]>("/api/note/private" , {} , true)
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            err.value = msg
            showToast(msg , true)
        } finally {
            loading.value = false
        }
    })

    const deleteLoading = ref<boolean>(false)
    const deleteErr = ref<string>("")

    async function deleteNote(note_id : number) {
        try {
            deleteLoading.value = true
            deleteErr.value = ""

            await request<null>(`/api/note/${note_id}` , {
                method : "DELETE"
            } , true)

            showToast("删除成功！" , false)
            noteList.value = noteList.value.filter(note => note.id !== note_id)
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            showToast(msg , true)
            console.log(msg)
            deleteErr.value = msg
        } finally {
            deleteLoading.value = false
            closeDeleteDialog()
        }
    }

    const noteTitleToBeDeleted = ref<string>("")
    const noteIDToBeDeleted = ref<number>(0)
    const deleteNoteDialog = useTemplateRef("deleteDialog")

    function openDeleteDialog(id : number , title : string) {
        noteIDToBeDeleted.value = id
        noteTitleToBeDeleted.value = title
        deleteNoteDialog.value?.showModal()
    }

    function closeDeleteDialog() {
        deleteNoteDialog.value?.close()
    }

    const searchText = ref<string>("")
    const sortBy = ref<"created-desc" | "created-asc" | "updated-desc" | "updated-asc">("updated-desc")
    const status = ref<"public" | "private" | "all">("all")
    const shownList = computed(() => {
        return listHandle<PrivateNote>(
            noteList.value,
            (x : PrivateNote) => {
                return x.title.toLowerCase().includes(searchText.value.trim().toLowerCase()) && (
                    status.value == "all" ? true : (
                        status.value == "public" ? x.is_public == true : x.is_public == false
                    )
                )
            },
            (a : PrivateNote , b : PrivateNote) => {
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

    <RouterLink class="create-link" to="/admin/notes/new">新建笔记</RouterLink>

    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <p class="page-state" v-else-if="noteList.length == 0">暂无笔记</p>
    <div class="list-body" v-else>
        
        <input class="search" type="search" placeholder="搜索笔记标题" v-model="searchText">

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

        <p class="page-state" v-if="shownList.length == 0">没有符合条件的笔记</p>

        <ul class="note-list" v-else>
            <li class="note-item" v-for="note in shownList">
                <RouterLink
                    class="note-link"
                    :to="`/admin/notes/${note.id}`"
                >{{ note.title }}</RouterLink>

                <p class="note-status is-public" v-if="note.is_public">公开</p>
                <p class="note-status" v-else>未公开</p>

                <button
                    class="danger"
                    type="button"
                    @click="openDeleteDialog(note.id , note.title)"
                >删除笔记</button>
            </li>
        </ul>
    </div>

    <dialog ref="deleteDialog">
        <p>确定要删除这篇笔记吗？</p>
        <p>笔记名称：{{ noteTitleToBeDeleted }}</p>
        <button
            class="danger"
            type="button"
            @click="deleteNote(noteIDToBeDeleted)"
            :disabled="deleteLoading"
        >确认</button>
        <button
            type="button"
            v-on:click="closeDeleteDialog()"
            v-bind:disabled="deleteLoading"
        >取消</button>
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

    .note-list {
        display: grid;
        gap: .75rem;
        margin: 0;
        padding: 0;
        list-style: none;
    }
    .note-item {
        min-width: 0;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
        transition: border-color .15s, box-shadow .15s;
    }
    .note-item:hover {
        border-color: #457abe;
        box-shadow: 0 8px 28px #1f68c51c;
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

    /* 一行一张卡片 [ 标题 | 公开状态 | 删除 ] */
    .note-item {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: .5rem 1rem;
        padding: .85rem 1.25rem;
    }
    .note-link {
        flex: 1 1 12rem;
        min-width: 0;
        color: var(--ink);
        font-weight: 600;
        text-decoration: none;
        overflow-wrap: anywhere;
    }
    .note-link:hover {
        color: var(--accent);
    }
    .note-link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .note-status {
        display: inline-block;
        margin: 0;
        padding: .15rem .65rem;
        border-radius: 999px;
        font-size: .82rem;
        font-weight: 600;
        background: var(--soft);
        color: var(--muted);
    }
    .note-status.is-public {
        background: var(--success-bg);
        color: var(--success);
    }

    .note-item > button {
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
    .note-item > button:hover:not(:disabled) {
        background: var(--hover);
    }
    .note-item > button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .note-item > button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .note-item > button.danger {
        background: var(--danger-bg);
        border-color: var(--danger-line);
        color: var(--danger);
    }
    .note-item > button.danger:hover:not(:disabled) {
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
</style>