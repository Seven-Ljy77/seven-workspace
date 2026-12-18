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
    <p v-if="loading && !project">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <div v-else-if="project">
        <p>项目图片</p>
        <p>支持 JPEG、PNG、WebP，单张不超过 10 MB</p>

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

        <div>
            <div v-for="picture in project.pictures">
                <img
                    :src="thumbURLs[picture.id]"
                />
                <div>
                    <button
                        type="button"
                        @click="setCover(picture.id)"
                        :disabled="setCoverLoading || picture.is_cover"
                    >设为封面</button>
                    <button
                        type="button"
                        @click="openDeletePictureDialog(picture.id)"
                        :disabled="deletePictureLoading"
                    >删除</button>
                </div>
            </div>
        </div>
    </div>

    <dialog ref="deletePictureDialog">
        <p>确定删除该图片吗</p>
        <button @click="deletePicture(pictureIDToBeDeleted)" :disabled="deletePictureLoading">确认</button>
        <button @click="closeDeletePictureDialog()">取消</button>
    </dialog>
</template>