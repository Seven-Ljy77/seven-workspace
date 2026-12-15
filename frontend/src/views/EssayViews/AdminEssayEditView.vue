<script setup lang="ts">
    import BackButton from '../../components/BackButton.vue';
    import { computed, ref , useTemplateRef, watch } from 'vue';
    import { type PrivateDetailedEssay , type EssayPictureInfo } from '../../types/essay.ts';
    import { request } from '../../api/api.ts';
    import { useRoute } from 'vue-router';
    import { showToast } from '../../utils/toastTrigger.ts';
    import { formatDateTime } from '../../utils/formatTime';
    import { useRouter } from 'vue-router';
    import MarkdownPreview from '../../components/EssayComponents/MarkdownPreview.vue';
    import { todayTitle } from '../../utils/formatTime';

    const router = useRouter()

    const textareaWrap = ref<"soft" | "off">("soft")

    const route = useRoute()

    const essay = ref<PrivateDetailedEssay | null>(null)
    const loading = ref<boolean>(false)
    const err = ref<string>("")
    const draft = ref<PrivateDetailedEssay | null>(null)

    const preview_on = ref<boolean>(true)

    // 图片信息的状态必须写在 watch 前面 : watch 的 immediate 会在初始化时就调用 load...PicInfo
    const data = ref<EssayPictureInfo | null>(null)
    const ifExistPendingUpload = computed(() => {
        if (!data.value)
            return false

        for (const link of data.value.links)
            if (link.status == "PendingUpload")
                return true
        return false
    })

    const pictureInfoLoading = ref<boolean>(false)
    const pictureInfoErr = ref<string>("")
    async function loadEssayPicInfo() {
        try {
            pictureInfoLoading.value = true
            pictureInfoErr.value = ""
            data.value = await request<EssayPictureInfo>(`/api/essay/${route.params.id}/picture` , {} , true)
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            pictureInfoErr.value = msg
            showToast(msg , true)
        } finally {
            pictureInfoLoading.value = false
        }
    }

    watch(
        () => route.params.id,
        () => {
            loadEssay()
            loadEssayPicInfo()
        },
        { immediate: true }
    )

    async function loadEssay() {
        try {
            loading.value = true
            err.value = ""
            essay.value = await request<PrivateDetailedEssay>(`/api/essay/private/${route.params.id}` , {} , true)
            
            draft.value = { ...essay.value }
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

        // 杂谈标题允许为空 , 为空时用当天日期作为标题
        if (!draft.value.title.trim())
            draft.value.title = todayTitle()

        try {
            submit_loading.value = true
            submit_err.value = ""

            await request<null>(`/api/essay/${route.params.id}` , {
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
            essay.value = {...draft.value}
            loadEssayPicInfo()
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
        if(!draft.value || !essay.value)
            return
        
        if (
            draft.value.title == essay.value.title &&
            draft.value.content == essay.value.content &&
            draft.value.is_public == essay.value.is_public
        )
            router.push(`/admin/essays/${route.params.id}/picture`)
        else
            confirmDialog.value?.showModal()
    }

    async function confirmYes() {
        if (await submit())
            router.push(`/admin/essays/${route.params.id}/picture`)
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
        <h1>杂谈详情</h1>
        <BackButton />
    </div>

    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <div v-else-if="essay && draft">
        <form class="essay-form" @submit.prevent="submit()">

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
                <h3>杂谈标题</h3>
                <input v-model="draft.title" maxlength="255">
            </div>

            <div class="field">
                <h3>杂谈公开状态</h3>
                <div class="segmented">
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

            <div class="field-time">
                <h3>杂谈创建时间</h3>
                <input :value="formatDateTime(draft.created_at)" disabled>
            </div>

            <div class="field-time">
                <h3>杂谈修改时间</h3>
                <input :value="formatDateTime(draft.updated_at)" disabled>
            </div>
            
            <div class="field-picture">
                <button
                    type="button"
                    @click="configurePicture()"
                >配置当前杂谈图片</button>

                <p v-if="pictureInfoLoading"></p>
                <p class="picture-hint is-error" v-else-if="pictureInfoErr != ''">{{ pictureInfoErr }}</p>
                <p class="picture-hint" v-else-if="ifExistPendingUpload">当前杂谈有图片待上传</p>
            </div>

            <div class="field-content">
                <h3>杂谈内容</h3>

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
                        v-model="draft.content"
                        placeholder="请输入 markdown 正文"
                        :wrap="textareaWrap"
                    ></textarea>

                    <MarkdownPreview class="editor-preview" :content="draft.content" :auth="true" v-if="preview_on"/>
                </div>
            </div>

            <button
                type="submit"
                :disabled="submit_loading"
            >保存修改</button>
        </form>
    </div>
    
    <dialog ref="confirmDialog">
        <p>当前杂谈内容有修改，但还未保存，是否保存</p>
        <button
            class="primary"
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
        <button class="danger" @click="importConfirmYes()">确认</button>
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
        border-left: .25rem solid var(--accent);
        padding-left: .75rem;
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
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
        padding: 1rem 1.25rem;
        color: var(--muted);
    }
    .page-error {
        color: var(--danger);
    }

    /* 表单卡片 : 两列网格 , 默认每个区块占满一行 */
    .essay-form {
        box-sizing: border-box;
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 1.15rem 1.25rem;
        padding: clamp(1rem, 4vw, 2rem);
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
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
        border: 1px solid var(--control-line);
        border-radius: 8px;
        background: var(--panel);
        color: var(--ink);
        font: inherit;
    }
    .essay-form input:not(.file-input):disabled {
        background: var(--soft);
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
        background: var(--panel);
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        cursor: pointer;
    }
    .essay-form button:hover:not(:disabled) {
        background: var(--hover);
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
        background: var(--primary);
        color: #fff;
    }
    .essay-form > button[type="submit"]:hover:not(:disabled) {
        background: #2254b8;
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
        border-color: #498aca;
        background: var(--selected);
        color: var(--selected-ink);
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
        background: var(--panel);
        color: var(--accent);
        font-weight: 600;
        cursor: pointer;
    }
    .essay-form > .upload-button {
        justify-self: start;
    }
    .upload-button:hover {
        background: var(--soft);
        border-color: #457abe;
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
        border: 1px solid var(--control-line);
        background: var(--panel);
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
        background: var(--panel);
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

    /* 创建时间和修改时间并排显示 */
    .essay-form > .field-time {
        grid-column: auto;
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
        background: var(--panel);
        color: var(--ink);
        font: inherit;
        font-weight: 600;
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
    dialog button.primary {
        border-color: var(--accent);
        background: var(--primary);
        color: #fff;
    }
    dialog button.primary:hover:not(:disabled) {
        background: #2254b8;
    }
    dialog button.danger {
        border-color: var(--danger-line);
        background: var(--danger-bg);
        color: var(--danger);
    }
    dialog button.danger:hover:not(:disabled) {
        background: var(--danger-hover);
    }

    /* 配置图片按钮 + 待上传提示 : 同一行 , 提示用琥珀色标签突出 */
    .field-picture {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: .6rem .9rem;
    }
    .field-picture > .picture-hint {
        display: inline-flex;
        align-items: center;
        margin: 0;
        padding: .4rem .9rem;
        border: 1px solid #f0d9a4;
        border-radius: 999px;
        background: #fff4dd;
        color: #8a5a00;
        font-size: .9rem;
        font-weight: 600;
    }
    .field-picture > .picture-hint::before {
        content: "!";
        display: inline-grid;
        place-items: center;
        flex: none;
        width: 1.15rem;
        height: 1.15rem;
        margin-right: .5rem;
        border-radius: 50%;
        background: #8a5a00;
        color: #fff;
        font-size: .75rem;
        font-weight: 800;
    }
    .field-picture > .picture-hint.is-error {
        border-color: #efc3ca;
        background: #fff2f3;
        color: #a22235;
    }
    .field-picture > .picture-hint.is-error::before {
        background: #a22235;
    }
</style>