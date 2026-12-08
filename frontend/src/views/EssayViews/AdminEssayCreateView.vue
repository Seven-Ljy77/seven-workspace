<script setup lang="ts">
    import { onMounted, ref, useTemplateRef } from 'vue';
    import BackButton from '../../components/BackButton.vue';
    import MarkdownPreview from '../../components/NoteComponents/MarkdownPreview.vue';
    import { todayTitle } from '../../utils/formatTime';
    import { request } from '../../api/api.ts';
    import { showToast } from '../../utils/toastTrigger.ts';
    import { useRouter } from 'vue-router';

    const router = useRouter()

    const titleInput = useTemplateRef<HTMLInputElement>("titleInput")
    onMounted(() => {
        titleInput.value?.focus()
    })

    const title = ref<string>("")
    const content = ref<string>("")
    const is_public = ref<boolean>(false)

    const createLoading = ref<boolean>(false)
    const createErr = ref<string>("")

    async function createEssay() {
        // 杂谈标题允许为空 , 为空时用当天日期作为标题
        if (!title.value.trim())
            title.value = todayTitle()

        try {
            createLoading.value = true
            createErr.value = ""

            await request<null>("/api/essay" , {
                method : "POST",
                headers : {
                    "content-type" : "application/json"
                },
                body : JSON.stringify({
                    "title" : title.value,
                    "content" : content.value,
                    "is_public" : is_public.value
                })
            } , true)

            showToast("创建成功！" , false)
            router.push("/admin/essays")
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            showToast(msg , true)
            console.log(msg)
            createErr.value = msg
        } finally {
            createLoading.value = false
        }
    }

    const preview_on = ref<boolean>(true)
    const textareaWrap = ref<"soft" | "off">("soft")

    const confirmDialog = useTemplateRef<HTMLDialogElement>("confirmDialog")
    const input = useTemplateRef<HTMLInputElement>("input")
    const file = ref<File | null>(null)

    const MAX_MD_SIZE = 2 * 1024 * 1024   // 2 MB

    async function importMarkdown() {
        if (!input.value?.files?.[0])
            return
        file.value = input.value?.files?.[0]

        if (file.value.size > MAX_MD_SIZE) {
            showToast("文件过大" , true)
            input.value.value = ""
            return
        }

        if (title.value || content.value)
            confirmDialog.value?.showModal()
        else
            confirmYes()
    }

    async function confirmYes() {
        if (!file.value || !input.value)
            return

        try {
            const text = await file.value.text()
            title.value = file.value.name.replace(/\.(md|markdown)$/i, "")
            content.value = text
        } catch (error) {
            showToast("读取文件失败" , true)
        } finally {
            input.value.value = ""
            confirmDialog.value?.close()
        }
    }

    function confirmNo() {
        if (input.value)
            input.value.value = ""
        confirmDialog.value?.close()
    }

</script>

<template>
    <div class="page-heading">
        <h1>新建杂谈</h1>
        <BackButton />
    </div>

    <form class="essay-form" @submit.prevent="createEssay()">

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

        <div class="field">
            <h3>标题</h3>
            <input v-model="title" ref="titleInput">
        </div>

        <div class="field">
            <h3>杂谈公开状态</h3>
            <div class="segmented">
                <button
                    type="button"
                    @click="is_public = true"
                    :disabled="is_public"
                >公开</button>
                <button
                    type="button"
                    @click="is_public = false"
                    :disabled="!is_public"
                >未公开</button>
            </div>
        </div>

        <div class="field-content">
            <h3>内容</h3>
            <div class="segmented">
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

            <div class="segmented">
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
                    v-model="content"
                    placeholder="请输入 markdown 正文"
                    :wrap="textareaWrap"
                ></textarea>

                <MarkdownPreview class="editor-preview" :content="content" :auth="true" v-if="preview_on"/>
            </div>
        </div>

        <button
            type="submit"
            :disabled="createLoading"
        >创建</button>
    </form>

    <dialog ref="confirmDialog" @close="input && (input.value = '')">
        <p>导入 Markdown 文件会同时覆盖标题和内容，是否确认？</p>
        <button class="danger" @click="confirmYes()">确认</button>
        <button @click="confirmNo()">取消</button>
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

    /* 表单卡片 : 两列网格 , 默认每个区块占满一行 */
    .essay-form {
        box-sizing: border-box;
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 1.15rem 1.25rem;
        padding: clamp(1rem, 4vw, 2rem);
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
    }
    .essay-form > * {
        grid-column: 1 / -1;
        min-width: 0;
    }
    .essay-form h3 {
        margin: 0 0 .4rem;
        font-size: .95rem;
    }

    /* 文本框 : 排除隐藏的文件选择框 , 否则会盖掉 .file-input 的隐藏样式 */
    .essay-form input:not(.file-input) {
        box-sizing: border-box;
        width: 100%;
        min-width: 0;
        padding: .7rem .8rem;
        border: 1px solid #becddc;
        border-radius: 8px;
        background: #fff;
        color: var(--ink);
        font: inherit;
    }
    .essay-form input:not(.file-input):disabled {
        background: #f2f5fa;
        color: var(--muted);
    }
    .essay-form input:not(.file-input):focus-visible,
    .essay-form textarea:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }

    /* 按钮 : 只作用于表单内部 */
    .essay-form button {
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
    .essay-form button:hover:not(:disabled) {
        background: #edf5ff;
    }
    .essay-form button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .essay-form button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }
    .essay-form > button[type="submit"] {
        justify-self: start;
        border-color: var(--accent);
        background: var(--accent);
        color: #fff;
    }
    .essay-form > button[type="submit"]:hover:not(:disabled) {
        background: #16487f;
    }

    /* 分段按钮 : 两个互斥的选项连在一起 , 当前选中项就是被禁用的那个 */
    .segmented {
        display: inline-flex;
    }
    .essay-form .segmented button {
        border-radius: 0;
        margin-left: -1px;
    }
    .essay-form .segmented button:first-child {
        margin-left: 0;
        border-radius: 8px 0 0 8px;
    }
    .essay-form .segmented button:last-child {
        border-radius: 0 8px 8px 0;
    }
    .essay-form .segmented button:disabled {
        position: relative;
        border-color: #93b5de;
        background: #dbeafe;
        color: #174b87;
        opacity: 1;
        cursor: default;
    }

    /* 导入 .md 文件 : label 包着一个视觉上隐藏的 input[type=file] */
    .upload-button {
        position: relative;
        display: inline-flex;
        align-items: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .95rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #fff;
        color: var(--accent);
        font-weight: 600;
        cursor: pointer;
    }
    .essay-form > .upload-button {
        justify-self: start;
    }
    .upload-button:hover {
        background: #eaf3ff;
        border-color: #a9c4e4;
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

    /* 内容区 : 标题独占一行 , 两组分段按钮并排 , 编辑区和预览区在下面左右等高 */
    .field-content {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: .6rem 1rem;
    }
    .field-content > h3 {
        flex: 1 1 100%;
        margin: 0;
    }
    .field-content > .textarea-section {
        flex: 1 1 100%;
        min-width: 0;               /* 不加的话 , 正文里很长的代码行会把这一行撑出页面 */
    }
    .textarea-section {
        --editor-height: 32rem;     /* 输入框和预览区共用的高度 , 超出则出现上下滚动条 */
        display: flex;
        align-items: flex-start;
        gap: 1rem;
    }
    .textarea-section > textarea,
    .textarea-section > .editor-preview {
        box-sizing: border-box;
        flex: 1 1 0;
        min-width: 0;
        height: var(--editor-height);
        overflow-y: auto;
        border-radius: 12px;
    }
    .textarea-section > textarea {
        padding: .9rem 1rem;
        border: 1px solid #becddc;
        background: #fff;
        color: var(--ink);
        font-family: Consolas, "SFMono-Regular", "Cascadia Mono", monospace;
        font-size: .92rem;
        line-height: 1.65;
        resize: none;
        tab-size: 4;
    }
    .textarea-section > .editor-preview {
        padding: .9rem 1.15rem;
        border: 1px solid var(--line);
        background: #fbfdff;
    }

    /* 窄屏时输入框和预览区上下排列 */
    @media (max-width: 52rem) {
        .textarea-section {
            flex-direction: column;
            align-items: stretch;
        }
        .textarea-section > textarea,
        .textarea-section > .editor-preview {
            flex: none;
        }
    }
    @media (max-width: 38rem) {
        .essay-form {
            grid-template-columns: minmax(0, 1fr);
        }
    }

    /* 确认框 */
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
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        margin: .45rem .35rem 0 0;
        padding: .5rem .85rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #fff;
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        cursor: pointer;
    }
    dialog button:hover:not(:disabled) {
        background: #edf5ff;
    }
    dialog button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    dialog button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }
    dialog button.primary {
        border-color: var(--accent);
        background: var(--accent);
        color: #fff;
    }
    dialog button.primary:hover:not(:disabled) {
        background: #16487f;
    }
    dialog button.danger {
        border-color: #efc3ca;
        background: #fff2f3;
        color: #a22235;
    }
    dialog button.danger:hover:not(:disabled) {
        background: #ffe4e8;
    }
</style>