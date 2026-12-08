<script setup lang="ts">
    import { ref , watch , onUnmounted, useTemplateRef } from 'vue';
    import { useRoute } from 'vue-router';
    import { type EssayPictureInfo } from '../../types/essay';
    import { request } from '../../api/api';
    import { showToast } from '../../utils/toastTrigger';
    import BackButton from '../../components/BackButton.vue';
    import MarkdownPreview from '../../components/NoteComponents/MarkdownPreview.vue';

    const route = useRoute()
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    const data = ref<EssayPictureInfo | null>(null)

    let previewBlobURLs : string[] = []
    // 映射 , 将原 url 映射为预取获得的 blob url
    // 为了防止覆盖原 data 的数据 , data 的数据要用来请求上传图片接口 , 不能被覆盖
    const indexToUrlMap = ref<Record<number, string>>({})

    watch(
        () => route.params.id,
        () => loadEssay(),
        { immediate: true }
    )

    async function loadEssay() {
        releaseBlob()
        try {
            loading.value = true
            err.value = ""
            data.value = await request<EssayPictureInfo>(`/api/essay/${route.params.id}/picture` , {} , true)

            await loadPicture()
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            err.value = msg
            showToast(msg , true)
        } finally {
            loading.value = false
        }
    }

    onUnmounted(() => {
        releaseBlob()
    })

    function releaseBlob() {
        for (const blobUrl of previewBlobURLs)
            URL.revokeObjectURL(blobUrl)

        previewBlobURLs = []
    }

    // 提取预览图
    async function loadPicture() {
        if (!data.value)
            return

        for (const [index, link] of data.value.links.entries()) {
            if (link.status == "Configured") {
                try {
                    const blob = await request<Blob>(
                        link.link,
                        {},
                        true,
                        "blob"
                    )

                    const imageUrl = URL.createObjectURL(blob)
                    indexToUrlMap.value[index] = imageUrl
                    previewBlobURLs.push(imageUrl)
                } catch (error) {
                    indexToUrlMap.value[index] = "failed"
                }
            }
            else
                indexToUrlMap.value[index] = link.link
        }
    }

    // =================================================================
    // 上传文件部分

    const uploading = ref<boolean>(false)

    async function selectPicture(event: Event, originalAlt : string, originalLink: string) {
        // event.target 返回出发事件的元素 , 强转类型后才能访问 .files 字段
        const input = event.target as HTMLInputElement
        const file = input.files?.[0]
        if (!file || uploading.value)   // 没有选中文件 , 或当前正在上传，则退出
            return

        try {
            uploading.value = true

            // 构建表单
            const formData = new FormData()
            formData.append("link", originalLink)
            formData.append("alt" , originalAlt)
            formData.append("picture", file)

            await request<null>(
                `/api/essay/${route.params.id}/picture`,
                {
                    method: "POST",
                    body: formData
                },
                true
            )

            showToast("上传成功！" , false)
            loadEssay()
        } catch (error) {
            const msg = error instanceof Error ? error.message : "上传失败"
            showToast(msg, true)
        } finally {
            uploading.value = false
            input.value = ""    // 这里的直接修改 value 不会触发 change 事件
        }
    }

    // =================================================
    // 删除图片部分

    const delete_loading = ref<boolean>(false)
    const delete_err = ref<string>("")

    async function deletePicture(picture_id : number | null) {  // 这里实际不可能出现 picture_id 为 null 的情况
        if (!data.value || !picture_id)
            return

        try {
            delete_loading.value = true
            delete_err.value = ""

            await request<null>(`/api/essay/${data.value.id}/picture/${picture_id}` , {
                method : "DELETE"
            } , true)
            showToast("删除成功！" , false)
            loadEssay()
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            showToast(msg , true)
            console.log(msg)
            delete_err.value = msg
        } finally {
            delete_loading.value = false
            closeDeletePictureDialog()
        }
    }

    const deletePictureDialog = useTemplateRef<HTMLDialogElement>("deletePictureDialog")
    const pictureIDToBeDeleted = ref<number>(0)
    function openDeletePictureDialog(picture_id : number | null) {
        if (!picture_id)
            return

        pictureIDToBeDeleted.value = picture_id
        deletePictureDialog.value?.showModal()
    }
    function closeDeletePictureDialog() {
        deletePictureDialog.value?.close()
    }

</script>

<template>
    <div class="page-heading">
        <h1>配置图片</h1>
        <BackButton />
    </div>

    <p v-if="loading" class="page-state">加载中</p>
    <p v-else-if="err != ''" class="page-state page-error">{{ err }}</p>
    <div v-else-if="data != null" class="config-page">
        <div class="config-meta">
            <p>杂谈编号：{{ data.id }}</p>
            <p>杂谈标题：{{ data.title }}</p>
        </div>

        <ul class="link-list">
            <li v-for="(link , index) in data.links" class="link-item">
                <p class="link-text">![{{ link.alt }}]({{ link.link }})</p>
                
                <p class="link-status" :class="`status-${link.status}`">{{ link.status }}</p>

                <!-- 上传成功后 reload 或重新挂载组件 -->
                <!-- input file 元素自带 @click 打开文件选择框的属性 , 不需要手动加 @click -->
                <!-- @change 监听文件是否改变 , 每次改变都要重新上传 -->
                <label class="upload-button" :class="{ disabled: uploading }">
                    {{ uploading ? "上传中…" : "上传图片" }}

                    <input
                        class="file-input"
                        type="file"
                        accept="image/jpeg,image/png,image/webp"
                        :disabled="uploading"
                        @change="selectPicture($event, link.alt , link.link)"
                    >
                </label>

                <button
                    type="button"
                    class="danger"
                    :disabled="link.status != 'Configured'"
                    @click="openDeletePictureDialog(link.picture_id)"
                >删除图片</button>

                <img
                    v-if="(link.status == 'External' || link.status == 'Configured') && indexToUrlMap[index] != 'failed'"
                    class="link-preview"
                    :src="indexToUrlMap[index]"
                    alt="预览图"
                />

                <p v-else-if="indexToUrlMap[index] === 'failed'" class="preview-failed">
                    预览图获取失败
                </p>
            </li>
        </ul>

        <section class="config-preview">
            <h2 class="preview-title">正文预览</h2>
            <MarkdownPreview :content="data.content" :auth="true"/>
        </section>
    </div>

    <dialog ref="deletePictureDialog">
        <h2>是否确认删除该图片</h2>
        <button class="danger" @click="deletePicture(pictureIDToBeDeleted)" :disabled="delete_loading">确认</button>
        <button @click="closeDeletePictureDialog()">取消</button>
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
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
    }

    .page-state {
        padding: 2rem 0;
        color: var(--muted);
        text-align: center;
    }
    .page-error {
        color: #a22235;
    }

    .config-page {
        display: grid;
        gap: 1.25rem;
        min-width: 0;
    }

    /* 杂谈编号 / 标题 */
    .config-meta {
        padding: .85rem 1.25rem;
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 12px;
        box-shadow: 0 6px 22px #183b5b0a;
    }
    .config-meta p {
        margin: .15rem 0;
        overflow-wrap: anywhere;
    }

    /* 图片链接列表 : 每条一张卡片 , 左边是链接和状态 , 右边是操作按钮 , 预览图独占下一行 */
    .link-list {
        display: grid;
        gap: .85rem;
        margin: 0;
        padding: 0;
        list-style: none;
    }
    .link-item {
        display: grid;
        grid-template-columns: minmax(0, 1fr) auto auto;
        grid-template-areas:
            "text   upload remove"
            "status status status"
            "preview preview preview";
        align-items: center;
        gap: .6rem .75rem;
        min-width: 0;
        padding: 1rem 1.25rem;
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 12px;
        box-shadow: 0 6px 22px #183b5b0a;
    }
    .link-item > .link-text   { grid-area: text; }
    .link-item > .upload-button { grid-area: upload; }
    .link-item > button       { grid-area: remove; }
    .link-item > .link-status { grid-area: status; }
    .link-item > .link-preview,
    .link-item > .preview-failed { grid-area: preview; }

    .link-item p {
        margin: 0;
    }
    .link-item .link-text {
        min-width: 0;
        padding: .35rem .6rem;
        background: #f3f8ff;
        border-radius: 8px;
        font-family: ui-monospace, Consolas, monospace;
        font-size: .9rem;
        overflow-wrap: anywhere;
    }

    .link-item .link-status {
        justify-self: start;
        padding: .1rem .65rem;
        border-radius: 999px;
        font-size: .82rem;
        font-weight: 600;
    }
    .link-item .status-Configured {
        background: #e6f6ec;
        color: #1b7a3d;
    }
    .link-item .status-External {
        background: #e8f1ff;
        color: var(--accent);
    }
    .link-item .status-PendingUpload {
        background: #fff4dd;
        color: #8a5a00;
    }

    .link-item .link-preview {
        justify-self: start;
        max-width: 100%;
        max-height: 20rem;
        object-fit: contain;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #f7fbff;
    }
    .link-item .preview-failed {
        color: #a22235;
        font-size: .9rem;
    }

    /* 上传按钮 : label 包着一个视觉上隐藏的 input[type=file] */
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
        white-space: nowrap;
        cursor: pointer;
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
    .upload-button.disabled {
        opacity: .6;
        cursor: not-allowed;
    }

    .link-item > button,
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
        white-space: nowrap;
        cursor: pointer;
    }
    .link-item > button:hover:not(:disabled),
    dialog button:hover:not(:disabled) {
        background: #edf5ff;
    }
    .link-item > button:focus-visible,
    dialog button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .link-item > button:disabled,
    dialog button:disabled {
        cursor: not-allowed;
        opacity: .5;
    }
    .link-item > button.danger,
    dialog button.danger {
        border-color: #efc3ca;
        background: #fff2f3;
        color: #a22235;
    }
    .link-item > button.danger:hover:not(:disabled),
    dialog button.danger:hover:not(:disabled) {
        background: #ffe4e8;
    }

    /* 正文预览 : 卡片 + 小标题 */
    .config-preview {
        padding: clamp(1rem, 3vw, 1.75rem);
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 12px;
        box-shadow: 0 6px 22px #183b5b0a;
        min-width: 0;
    }
    .config-preview .preview-title {
        margin: 0 0 1rem;
        padding-bottom: .5rem;
        border-bottom: 1px solid var(--line);
        color: var(--muted);
        font-size: .85rem;
        font-weight: 600;
        letter-spacing: .08em;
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
    dialog h2 {
        margin: 0 0 .85rem;
        font-size: 1.15rem;
    }
    dialog button {
        margin: .45rem .35rem 0 0;
    }

    @media (max-width: 40rem) {
        .link-item {
            grid-template-columns: 1fr 1fr;
            grid-template-areas:
                "text    text"
                "status  status"
                "upload  remove"
                "preview preview";
        }
        .link-item > .upload-button,
        .link-item > button {
            justify-content: center;
        }
    }
</style>