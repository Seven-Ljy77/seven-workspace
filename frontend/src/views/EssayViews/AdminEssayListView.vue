<script setup lang="ts">
    import BackButton from '../../components/BackButton.vue';
    import { onMounted, ref, useTemplateRef , computed } from 'vue';
    import { type PrivateEssay } from '../../types/essay.ts';
    import { request } from '../../api/api.ts';
    import { showToast } from '../../utils/toastTrigger.ts';
    import listHandle from '../../utils/listHandle.ts';

    const essayList = ref<PrivateEssay[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    onMounted(async() => {
        try {
            loading.value = true
            err.value = ""
            essayList.value = await request<PrivateEssay[]>("/api/essay/private" , {} , true)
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

    async function deleteEssay(essay_id : number) {
        try {
            deleteLoading.value = true
            deleteErr.value = ""

            await request<null>(`/api/essay/${essay_id}` , {
                method : "DELETE"
            } , true)

            showToast("删除成功！" , false)
            essayList.value = essayList.value.filter(essay => essay.id !== essay_id)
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

    const essayTitleToBeDeleted = ref<string>("")
    const essayIDToBeDeleted = ref<number>(0)
    const deleteEssayDialog = useTemplateRef("deleteDialog")

    function openDeleteDialog(id : number , title : string) {
        essayIDToBeDeleted.value = id
        essayTitleToBeDeleted.value = title
        deleteEssayDialog.value?.showModal()
    }

    function closeDeleteDialog() {
        deleteEssayDialog.value?.close()
    }

    const searchText = ref<string>("")
    const sortBy = ref<"created-desc" | "created-asc" | "updated-desc" | "updated-asc">("updated-desc")
    const status = ref<"public" | "private" | "all">("all")
    const shownList = computed(() => {
        return listHandle<PrivateEssay>(
            essayList.value,
            (x : PrivateEssay) => {
                return x.title.toLowerCase().includes(searchText.value.trim().toLowerCase()) && (
                    status.value == "all" ? true : (
                        status.value == "public" ? x.is_public == true : x.is_public == false
                    )
                )
            },
            (a : PrivateEssay , b : PrivateEssay) => {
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

    <RouterLink class="create-link" to="/admin/essays/new">新建杂谈</RouterLink>

    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <p class="page-state" v-else-if="essayList.length == 0">暂无杂谈</p>
    <div v-else>

        <input placeholder="搜索杂谈标题" v-model="searchText">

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

        <p class="page-state" v-if="shownList.length == 0">没有符合条件的杂谈</p>

        <ul class="essay-list" v-else>
            <li class="essay-item" v-for="essay in shownList">
                <RouterLink
                    class="essay-link"
                    :to="`/admin/essays/${essay.id}`"
                >{{ essay.title }}</RouterLink>

                <p class="essay-status is-public" v-if="essay.is_public">公开</p>
                <p class="essay-status" v-else>未公开</p>

                <button
                    class="danger"
                    type="button"
                    @click="openDeleteDialog(essay.id , essay.title)"
                >删除杂谈</button>
            </li>
        </ul>
    </div>

    <dialog ref="deleteDialog">
        <p>确定要删除这篇杂谈吗？</p>
        <p>杂谈名称：{{ essayTitleToBeDeleted }}</p>
        <button
            class="danger"
            type="button"
            @click="deleteEssay(essayIDToBeDeleted)"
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
        padding: .5rem .95rem;
        border: 1px solid var(--accent);
        border-radius: 8px;
        background: var(--accent);
        color: #fff;
        font-weight: 600;
        text-decoration: none;
    }
    .create-link:hover {
        background: #16487f;
    }
    .create-link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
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

    /* 杂谈列表：一行一张卡片 [ 标题 | 公开状态 | 删除 ] , 窄屏时自动换行 */
    .essay-list {
        display: grid;
        gap: .75rem;
        margin: 1rem 0 0;
        padding: 0;
        list-style: none;
    }
    .essay-item {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: .5rem 1rem;
        min-width: 0;
        padding: .85rem 1.25rem;
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 12px;
        box-shadow: 0 6px 22px #183b5b0a;
    }
    .essay-link {
        flex: 1 1 12rem;
        min-width: 0;
        color: var(--ink);
        font-size: 1.05rem;
        font-weight: 650;
        line-height: 1.5;
        text-decoration: none;
    }
    .essay-link:hover {
        color: var(--accent);
        text-decoration: underline;
        text-underline-offset: .18em;
    }
    .essay-link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }

    /* 公开状态药丸 : 公开是绿色 , 未公开是灰色 */
    .essay-status {
        margin: 0;
        padding: .18rem .7rem;
        border-radius: 99px;
        background: #eef1f5;
        color: #5a6b7d;
        font-size: .85rem;
        font-weight: 600;
        white-space: nowrap;
    }
    .essay-status.is-public {
        background: #e3f5ea;
        color: #1c6b3a;
    }

    /* 按钮 : 只作用于列表卡片和对话框 , 不影响返回按钮 */
    .essay-item button,
    dialog button {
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
        cursor: pointer;
    }
    .essay-item button:hover:not(:disabled),
    dialog button:hover:not(:disabled) {
        background: #edf5ff;
    }
    .essay-item button:focus-visible,
    dialog button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .essay-item button:disabled,
    dialog button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }
    .essay-item button.danger,
    dialog button.danger {
        border-color: #efc3ca;
        background: #fff2f3;
        color: #a22235;
    }
    .essay-item button.danger:hover:not(:disabled),
    dialog button.danger:hover:not(:disabled) {
        background: #ffe4e8;
    }

    /* 删除确认框 */
    dialog {
        box-sizing: border-box;
        width: min(28rem, calc(100% - 2rem));
        padding: clamp(1rem, 4vw, 1.65rem);
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 12px 40px #183b5b33;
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
</style>
