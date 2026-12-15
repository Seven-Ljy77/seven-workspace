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
                <input class="tag-input" placeholder="标签名" v-model="newTagName">
                <button
                    type="submit"
                >新建</button>
                <button type="button" @click="closeCreateTagDialog()">取消</button>
            </form>
        </dialog>


        <button
            class="tag-item"
            type="button"
            v-for="techtag in techtags"
            @click="openModifyTagDialog(techtag.id , techtag.name)"
        >{{ techtag.name }}</button>

        <dialog ref="modifyTagDialog">
            <p>标签详情</p>
            <input class="tag-input" placeholder="标签名" v-model="currentModifiedTagNAME" :disabled="modifyLoading">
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
        padding: 1.5rem 1.25rem;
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

    .tag-actions {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: .55rem;
        padding: 1.25rem;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
    }

    .tag-actions > button {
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
    .tag-actions > button:hover:not(:disabled) {
        background: var(--hover);
    }
    .tag-actions > button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .tag-actions > button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .tag-actions > button.create {
        background: var(--primary);
        border-color: var(--accent);
        color: #fff;
    }
    .tag-actions > button.create:hover:not(:disabled) {
        background: #2254b8;
    }

    /* 新建按钮独占一行 , 下面是所有标签 */
    .tag-actions > button.create {
        flex: 0 0 auto;
        margin-right: 100%;
        margin-bottom: .5rem;
    }
    .tag-actions > button.tag-item {
        min-height: 2.2rem;
        padding: .3rem .95rem;
        border-color: var(--soft);
        border-radius: 999px;
        background: var(--hover);
        color: var(--selected-ink);
        font-size: .875rem;
    }
    .tag-actions > button.tag-item:hover {
        border-color: #498aca;
        background: var(--selected);
    }
    .tag-input {
        width: 100%;
        margin-bottom: .35rem;
    }

    .tag-input {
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
    .tag-input:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }
    .tag-input:disabled {
        background-color: var(--soft);
        color: var(--muted);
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

    dialog form button[type="submit"] {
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
    dialog form button[type="submit"]:hover:not(:disabled) {
        background: var(--hover);
    }
    dialog form button[type="submit"]:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    dialog form button[type="submit"]:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    dialog form button[type="submit"] {
        background: var(--primary);
        border-color: var(--accent);
        color: #fff;
    }
    dialog form button[type="submit"]:hover:not(:disabled) {
        background: #2254b8;
    }
</style>
