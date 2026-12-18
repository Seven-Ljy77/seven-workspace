<script setup lang="ts">
    import { type PrivateDetailedProject } from '../../types/project';
    import { onMounted, onUnmounted, ref, useTemplateRef } from 'vue';
    import { request, server_url } from '../../api/api';
    import { showToast } from '../../utils/toastTrigger';

    const props = defineProps<{
        project_id : number
    }>()

    const project = ref<PrivateDetailedProject | null>(null)
    const loading = ref<boolean>(false)
    const err = ref<string>("")
    async function loadProject() {
        try {
            releaseBlob()
            err.value = ""
            loading.value = true
            project.value = await request<PrivateDetailedProject>(`/api/project/private/${props.project_id}` , {} , true)
            await loadthumbURLs()
        } catch (error) {
            let msg : string;
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"

            console.log(msg)
            err.value = msg
            showToast(msg , true)
        } finally {
            loading.value = false
        }
    }

    onMounted(() => {loadProject()})

    const uploading = ref<boolean>(false)
    async function uploadPicture(event: Event) {
        if (!project.value)
            return

        const input = event.target as HTMLInputElement
        const file = input.files?.[0]
        if (!file || uploading.value)
            return

        try {
            uploading.value = true

            // 构建表单
            const formData = new FormData()
            formData.append("picture", file)

            await request<null>(
                `/api/project/${project.value.id}/picture`,
                {
                    method: "POST",
                    body: formData
                },
                true
            )

            showToast("上传成功！" , false)
            await loadProject()
        } catch (error) {
            const msg = error instanceof Error ? error.message : "上传失败"
            console.log(msg)
            showToast(msg, true)
        } finally {
            uploading.value = false
            input.value = ""    // 这里的直接修改 value 不会触发 change 事件
        }
    }

    const setCoverLoading = ref<boolean>(false)
    async function setCover(picture_id : number) {
        if (!project.value)
            return

        try {
            setCoverLoading.value = true;
            await request<null>(`/api/project/${project.value.id}/picture/${picture_id}/cover` , {
                method : "PATCH",
            } , true)
            showToast("设置成功" , false)
            await loadProject()
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            showToast(msg , true)
        } finally {
            setCoverLoading.value = false
        }
    }

    const deletePictureLoading = ref<boolean>(false)
    const pictureIDToBeDeleted = ref<number>(0)
    const deletePictureDialog = useTemplateRef<HTMLDialogElement>("deletePictureDialog")

    async function deletePicture(picture_id : number) {
        if (!project.value)
            return

        try {
            deletePictureLoading.value = true
            await request<null>(`/api/project/${project.value.id}/picture/${picture_id}` , {
                method : "DELETE"
            } , true)
            showToast("删除成功" , false)
            await loadProject()
            deletePictureDialog.value?.close()
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            showToast(msg , true)
        } finally {
            deletePictureLoading.value = false
        }
    }

    function openDeletePictureDialog(picture_id : number) {
        pictureIDToBeDeleted.value = picture_id
        deletePictureDialog.value?.showModal()
    }

    function closeDeletePictureDialog() {
        deletePictureDialog.value?.close()
    }

    // ================== Blob 逻辑 =========================

    // picture_id => url 的映射
    const thumbURLs = ref<Record<number, string>>({})
    // 使用的 blobs url
    let BlobURLs : string[] = []

    async function loadthumbURLs() {
        if (!project.value)
            return

        for (const picture of project.value.pictures) {
            if (project.value.is_public)
                thumbURLs.value[picture.id] = `${server_url}/api/project/${project.value.id}/picture/${picture.id}/thumbnail`
            else {
                try {
                    const blob = await request<Blob>(
                        `/api/project/${project.value.id}/picture/${picture.id}/thumbnail` ,
                        {} ,
                        true ,
                        "blob"
                    )
                    const blobUrl = URL.createObjectURL(blob)
                    BlobURLs.push(blobUrl)
                    thumbURLs.value[picture.id] = blobUrl
                } catch (error) {}
            }
        }
    }

    function releaseBlob() {
        for (const blobUrl of BlobURLs)
            URL.revokeObjectURL(blobUrl)

        BlobURLs = []
    }
    
    onUnmounted(() => {
        releaseBlob()
    })

</script>

<template>
    <p class="page-state" v-if="loading && !project">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <div class="picture-card" v-else-if="project">
        <h3>项目图片</h3>
        <p class="hint">支持 JPEG、PNG、WebP，单张不超过 10 MB</p>

        <label class="upload-button" :class="{ disabled: uploading }">
            {{ uploading ? "上传中…" : "上传图片" }}

            <input
                class="file-input"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                :disabled="uploading"
                @change="uploadPicture($event)"
            >
        </label>

        <div class="picture-grid">
            <div class="picture-item" v-for="picture in project.pictures">
                <img :src="thumbURLs[picture.id]" />
                <span class="cover-badge" v-if="picture.is_cover">封面</span>
                <div class="picture-actions">
                    <button
                        type="button"
                        @click="setCover(picture.id)"
                        :disabled="setCoverLoading || picture.is_cover"
                    >设为封面</button>
                    <button
                        class="danger"
                        type="button"
                        @click="openDeletePictureDialog(picture.id)"
                        :disabled="deletePictureLoading"
                    >删除</button>
                </div>
            </div>
        </div>
    </div>

    <dialog class="delete-dialog" ref="deletePictureDialog">
        <p>确定删除该图片吗</p>
        <div class="dialog-actions">
            <button class="danger" @click="deletePicture(pictureIDToBeDeleted)" :disabled="deletePictureLoading">确认</button>
            <button @click="closeDeletePictureDialog()">取消</button>
        </div>
    </dialog>
</template>

<style lang="css" scoped>
    .page-state {
        margin: 1rem 0 0;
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

    .picture-card {
        margin-top: 1rem;
        padding: clamp(1rem, 4vw, 2rem);
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
    }
    .picture-card h3 {
        margin: 0 0 .35rem;
        font-size: 1.1rem;
    }
    .hint {
        margin: 0 0 1rem;
        color: var(--muted);
        font-size: .9rem;
    }

    /* 上传按钮 : 原生文件框视觉上隐藏 , 但仍可用键盘聚焦 */
    .upload-button {
        position: relative;
        display: inline-flex;
        align-items: center;
        min-height: 2.5rem;
        padding: 0 1.1rem;
        border-radius: 8px;
        background: var(--primary);
        color: #fff;
        font-weight: 600;
        cursor: pointer;
    }
    .upload-button:focus-within {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .upload-button.disabled {
        opacity: .62;
        cursor: not-allowed;
    }
    .file-input {
        position: absolute;
        width: 1px;
        height: 1px;
        opacity: 0;
    }

    .picture-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(min(100%, 11rem), 1fr));
        gap: .9rem;
        margin-top: 1rem;
    }
    .picture-item {
        min-width: 0;
        overflow: hidden;
        border: 1px solid var(--line);
        border-radius: 12px;
        background: var(--field);
    }
    .picture-item img {
        display: block;
        width: 100%;
        aspect-ratio: 16 / 9;
        object-fit: cover;
        background: var(--soft);
    }
    .picture-actions,
    .dialog-actions {
        display: flex;
        gap: .5rem;
    }
    .picture-actions {
        padding: .5rem;
    }
    .picture-actions button {
        flex: 1;
    }

    .picture-actions button,
    .dialog-actions button {
        min-height: 2.2rem;
        padding: .3rem .85rem;
        border: 1px solid var(--control-line);
        border-radius: 8px;
        background: transparent;
        color: var(--ink);
        font: inherit;
        font-size: .875rem;
        cursor: pointer;
    }
    .picture-actions button:hover:not(:disabled),
    .dialog-actions button:hover:not(:disabled) {
        background: var(--hover);
    }
    .picture-actions button.danger,
    .dialog-actions button.danger {
        border-color: var(--danger-line);
        color: var(--danger);
    }
    .picture-actions button:disabled,
    .dialog-actions button:disabled {
        opacity: .45;
        cursor: default;
    }

    .delete-dialog {
        width: min(90vw, 20rem);
        padding: 1.25rem;
        border: 1px solid var(--line);
        border-radius: 16px;
        background: var(--panel);
        color: var(--ink);
    }
    .delete-dialog::backdrop {
        background: #0008;
    }
    .delete-dialog p {
        margin: 0 0 1rem;
    }
    .dialog-actions {
        justify-content: flex-end;
    }
    .picture-item {
        position: relative;   /* 让标记相对图片卡片定位 */
    }
    .cover-badge {
        position: absolute;
        top: .4rem;
        left: .4rem;
        padding: .05rem .55rem;
        border-radius: 999px;
        background: var(--primary);
        color: #fff;
        font-size: .75rem;
    }
</style>