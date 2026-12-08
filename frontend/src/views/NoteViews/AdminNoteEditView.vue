<script setup lang="ts">
    import BackButton from '../../components/BackButton.vue';
    import { ref , useTemplateRef, watch } from 'vue';
    import { type PrivateDetailedNote } from '../../types/note.ts';
    import { request } from '../../api/api.ts';
    import { useRoute } from 'vue-router';
    import { showToast } from '../../utils/toastTrigger.ts';
    import { formatDateTime } from '../../utils/formatTime';
    import { useRouter } from 'vue-router';
    import MarkdownPreview from '../../components/NoteComponents/MarkdownPreview.vue';

    const router = useRouter()

    const textareaWrap = ref<"soft" | "off">("soft")

    const route = useRoute()

    const note = ref<PrivateDetailedNote | null>(null)
    const loading = ref<boolean>(false)
    const err = ref<string>("")
    const draft = ref<PrivateDetailedNote | null>(null)

    const preview_on = ref<boolean>(true)

    watch(
        () => route.params.id,
        () => loadNote(),
        { immediate: true }
    )

    async function loadNote() {
        try {
            loading.value = true
            err.value = ""
            note.value = await request<PrivateDetailedNote>(`/api/note/private/${route.params.id}` , {} , true)
            
            draft.value = { ...note.value }
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            err.value = msg
            showToast(msg , true)
        } finally {
            loading.value = false
        }
    }

    const submit_loading = ref<boolean>(false)
    const submit_err = ref<string>("")

    async function submit() : Promise<boolean> {
        if (!draft.value)
            return false

        let flag : boolean = false

        try {
            submit_loading.value = true
            submit_err.value = ""

            await request<null>(`/api/note/${route.params.id}` , {
                method : "PUT",
                headers : {
                    "content-type" : "application/json"
                },
                body : JSON.stringify({
                    "title" : draft.value.title,
                    "content" : draft.value.content,
                    "is_public" : draft.value.is_public
                })
            } , true)

            showToast("保存成功！" , false)
            flag = true
            note.value = {...draft.value}
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            submit_err.value = msg
            console.log(msg)
            showToast(msg , true)
            flag = false
        } finally {
            submit_loading.value = false
        }
        return flag
    }

    const confirmDialog = useTemplateRef("confirmDialog")

    function configurePicture() {
        if(!draft.value || !note.value)
            return
        
        if (
            draft.value.title == note.value.title &&
            draft.value.content == note.value.content &&
            draft.value.is_public == note.value.is_public
        )
            router.push(`/admin/notes/${route.params.id}/picture`)
        else
            confirmDialog.value?.showModal()
    }

    async function confirmYes() {
        if (await submit())
            router.push(`/admin/notes/${route.params.id}/picture`)
        else
            confirmDialog.value?.close() 
    }


    // ==================================
    // 导入 markdown
    const importConfirmDialog = useTemplateRef<HTMLDialogElement>("importConfirmDialog")
    const input = useTemplateRef<HTMLInputElement>("input")
    const file = ref<File | null>(null)

    const MAX_MD_SIZE = 2 * 1024 * 1024   // 2 MB

    async function importMarkdown() {
        if (!input.value?.files?.[0] || !draft.value)
            return
        file.value = input.value?.files?.[0]

        if (file.value.size > MAX_MD_SIZE) {
            showToast("文件过大" , true)
            input.value.value = ""
            return
        }

        if (draft.value.title || draft.value.content)
            importConfirmDialog.value?.showModal()
        else
            importConfirmYes()
    }

    async function importConfirmYes() {
        if (!file.value || !input.value || !draft.value)
            return

        try {
            const text = await file.value.text()
            draft.value.title = file.value.name.replace(/\.(md|markdown)$/i, "")
            draft.value.content = text
        } catch (error) {
            showToast("读取文件失败" , true)
        } finally {
            input.value.value = ""
            importConfirmDialog.value?.close()
        }
    }

    function importConfirmNo() {
        if (input.value)
            input.value.value = ""
        importConfirmDialog.value?.close()
    }

</script>

<template>
    <div class="page-heading">
        <h1>笔记详情</h1>
        <BackButton />
    </div>

    <p v-if="loading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <div v-else-if="note && draft">
        <form @submit.prevent="submit()">

            <label class="upload-button">
                导入 .md 文件

                <input
                    class="file-input"
                    type="file"
                    accept=".md,.markdown,text/markdown"
                    @change="importMarkdown()"
                    ref="input"
                >
            </label>

            <div>
                <h3>笔记标题</h3>
                <input v-model="draft.title" maxlength="255">
            </div>

            <div>
                <h3>笔记公开状态</h3>
                <div>
                    <button
                        type="button"
                        @click="draft.is_public = true"
                        :disabled="draft.is_public"
                    >公开</button>
                    <button
                        type="button"
                        @click="draft.is_public = false"
                        :disabled="!draft.is_public"
                    >未公开</button>
                </div>
            </div>

            <div>
                <h3>笔记创建时间</h3>
                <input :value="formatDateTime(draft.created_at)" disabled>
            </div>

            <div>
                <h3>笔记修改时间</h3>
                <input :value="formatDateTime(draft.updated_at)" disabled>
            </div>
            
            <div>
                <button
                    type="button"
                    @click="configurePicture()"
                >配置当前笔记图片</button>
            </div>

            <div>
                <h3>笔记内容</h3>

                <div>
                    <button
                        type="button"
                        @click="preview_on = true"
                        :disabled="preview_on"
                    >开启预览</button>
                    <button
                        type="button"
                        @click="preview_on = false"
                        :disabled="!preview_on"
                    >关闭预览</button>
                </div>

                <div>
                    <button
                        @click="textareaWrap = 'soft'"
                        :disabled="textareaWrap == 'soft'"
                        type="button"
                    >开启自动换行</button>
                    <button
                        @click="textareaWrap = 'off'"
                        :disabled="textareaWrap == 'off'"
                        type="button"
                    >关闭自动换行</button>
                </div>

                <div class="textarea-section">
                    <textarea
                        v-model="draft.content"
                        placeholder="请输入 markdown 正文"
                        :wrap="textareaWrap"
                    ></textarea>

                    <MarkdownPreview :content="draft.content" :auth="true" v-if="preview_on"/>
                </div>
            </div>

            <button
                type="submit"
                :disabled="submit_loading"
            >保存修改</button>
        </form>
    </div>
    
    <dialog ref="confirmDialog">
        <p>当前笔记内容有修改，但还未保存，是否保存</p>
        <button
            type="button"
            @click="confirmYes()"
            :disabled="submit_loading"
        >保存</button>
        <button
            type="button"
            @click="confirmDialog?.close()"
        >取消</button>
    </dialog>

    <dialog ref="importConfirmDialog" @close="input && (input.value = '')">
        <p>导入 Markdown 文件会同时覆盖标题和内容，是否确认？</p>
        <button @click="importConfirmYes()">确认</button>
        <button @click="importConfirmNo()">取消</button>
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

    textarea {
        box-sizing: border-box;
        width: 100%;
        resize: none;
        font-family: Consolas, monospace;
        line-height: 1.6;
    }

    .textarea-section {
        display: flex;
        flex-direction: row;
        align-items: flex-start;    /* 不让两边互相拉伸，高度只由下面的 --editor-height 决定 */
        --editor-height: 32rem;     /* 输入框和预览区共用的高度，超出则出现上下滚动条 */
    }

    .textarea-section > textarea ,
    .textarea-section > div {
        box-sizing: border-box;
        flex: 1 1 0;
        min-width: 0;
        height: var(--editor-height);
        margin: 10px;
        border: 1px solid black;
        overflow-y: auto;
    }

    .upload-button {
        position: relative;
        display: inline-block;
        padding: 8px 14px;
        border: 1px solid #ccc;
        border-radius: 6px;
        cursor: pointer;
    }

    .file-input {
        position: absolute;
        width: 1px;
        height: 1px;
        padding: 0;
        overflow: hidden;
        clip-path: inset(50%);
    }

    .upload-button:focus-within {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }

    .upload-button.disabled {
        opacity: 0.6;
        cursor: not-allowed;
    }
</style>