<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { onMounted , ref, useTemplateRef } from 'vue';
    import { type TechTag } from '../../types/project';
    import { request } from '../../api/api';
    import { showToast } from '../../utils/toastTrigger';

    const techtags = ref<TechTag[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    async function loadTags() {
        try {
            loading.value = true
            err.value = ""
            techtags.value = await request<TechTag[]>("/api/project/techtag" , {} , false)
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
    }

    onMounted(async() => {
        await loadTags()
    })

    const createTagDialog = useTemplateRef<HTMLDialogElement>("createTagDialog")
    function openCreateTagDialog() {
        createTagDialog.value?.showModal()
    }
    function closeCreateTagDialog() {
        createTagDialog.value?.close()
    }
    const newTagName = ref<string>("")
    async function createNewTechTag() {
        try {
            await request<null>("/api/project/techtag" , {
                method : "POST",
                headers : {
                    "content-type" : "application/json"
                },
                body : JSON.stringify({
                    "name" : newTagName.value
                })
            } , true)
            showToast("新建成功" , false)
            createTagDialog.value?.close()
            newTagName.value = ""
            await loadTags()
        } catch (error) {
            const msg : string = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            showToast(msg , true)
        }
    }

    const modifyLoading = ref<boolean>(false)

    const modifyTagDialog = useTemplateRef<HTMLDialogElement>("modifyTagDialog")
    const currentModifiedTagID = ref<number>(0) ;
    const currentModifiedTagNAME = ref<string>("") ;
    function openModifyTagDialog(id : number , name : string) {
        modifyTagDialog.value?.showModal()
        currentModifiedTagID.value = id
        currentModifiedTagNAME.value = name
    }
    function closeModifyTagDialog() {
        modifyTagDialog.value?.close()
    }
    async function modifyTechTag() {
        try {
            modifyLoading.value = true
            await request<null>(`/api/project/techtag/${currentModifiedTagID.value}` , {
                method : "PATCH",
                headers : {
                    "content-type" : "application/json"
                },
                body : JSON.stringify({
                    "name" : currentModifiedTagNAME.value
                })
            } , true)
            showToast("保存成功" , false)
            modifyTagDialog.value?.close()
            const tag = techtags.value.find(item => item.id == currentModifiedTagID.value)
            if (tag)
                tag.name = currentModifiedTagNAME.value
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            showToast(msg , true)
        } finally {
            modifyLoading.value = false
        }
    }
    async function deleteTechTag() {
        try {
            modifyLoading.value = true
            await request<null>(`/api/project/techtag/${currentModifiedTagID.value}` , {
                method : "DELETE"
            } , true)
            showToast("删除成功" , false)
            deleteTagConfirmDialog.value?.close()
            modifyTagDialog.value?.close()
            techtags.value = techtags.value.filter(item => item.id != currentModifiedTagID.value)
        } catch (error) {
            const msg : string = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            showToast(msg , true)
        } finally {
            modifyLoading.value = false
        }
    }

    const deleteTagConfirmDialog = useTemplateRef<HTMLDialogElement>("deleteTagConfirmDialog")
    function openDeleteTagConfirmDialog() {
        deleteTagConfirmDialog.value?.showModal()
    }
    function closeDeleteTagConfirmDialog() {
        deleteTagConfirmDialog.value?.close()
    }

</script>

<template>
    <div class="page-heading">
        <h1>技术栈标签管理</h1>
        <BackButton />
    </div>

    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <div class="tag-actions" v-else>
        <button class="create"
            type="button"
            @click="openCreateTagDialog()"
        >新建标签</button>

        <dialog ref="createTagDialog">
            <p>新建标签</p>
            <form @submit.prevent="createNewTechTag()">
                <input placeholder="标签名" v-model="newTagName">
                <button
                    type="submit"
                >新建</button>
                <button type="button" @click="closeCreateTagDialog()">取消</button>
            </form>
        </dialog>


        <button
            type="button"
            v-for="techtag in techtags"
            @click="openModifyTagDialog(techtag.id , techtag.name)"
        >{{ techtag.name }}</button>

        <dialog ref="modifyTagDialog">
            <p>标签详情</p>
            <input placeholder="标签名" v-model="currentModifiedTagNAME" :disabled="modifyLoading">
            <button class="danger"
                type="button"
                @click="openDeleteTagConfirmDialog()"
                :disabled="modifyLoading"
            >删除标签</button>
            <button
                type="button"
                @click="modifyTechTag()"
                :disabled="modifyLoading"
            >保存修改</button>
            <button type="button" @click="closeModifyTagDialog()" :disabled="modifyLoading">取消</button>
        </dialog>

        <dialog ref="deleteTagConfirmDialog">
            <p>请注意：删除标签时会同时删除所有和这个标签有关的项目的对应标签关联</p>
            <button class="danger" type="button" @click="deleteTechTag()">确认删除</button>
            <button type="button" @click="closeDeleteTagConfirmDialog()">取消</button>
        </dialog>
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
    .tag-actions {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        display: flex;
        flex-wrap: wrap;
        align-items: start;
        gap: .55rem;
        padding: 1rem;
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
    input {
        box-sizing: border-box;
        width: 100%;
        min-width: 0;
        padding: .7rem .8rem;
        border: 1px solid #becddc;
        border-radius: 8px;
        color: var(--ink);
        background: #fff;
        font: inherit;
        margin-bottom: .35rem;
    }
    input:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    button.create {
        background: var(--accent);
        border-color: var(--accent);
        color: #fff;
    }
    button.create:hover:not(:disabled) {
        background: #16487f;
    }
</style>
