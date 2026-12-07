<script setup lang="ts">
    import BackButton from '../../components/BackButton.vue';
    import { onMounted, ref, useTemplateRef } from 'vue';
    import { type PrivateNote } from '../../types/note.ts';
    import { request } from '../../api/api.ts';
    import { showToast } from '../../utils/toastTrigger.ts';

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
</script>

<template>
    <div class="page-heading">
        <h1>笔记列表</h1>
        <BackButton />
    </div>

    <RouterLink to="/admin/notes/new">新建笔记</RouterLink>

    <p v-if="loading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <p v-else-if="noteList.length == 0">暂无笔记</p>
    <div v-else>
        <ul>
            <li v-for="note in noteList">
                <RouterLink
                    :to="`/admin/notes/${note.id}`"
                >{{ note.title }}</RouterLink>

                <p v-if="note.is_public">公开</p>
                <p v-else>未公开</p>

                <button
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

</style>