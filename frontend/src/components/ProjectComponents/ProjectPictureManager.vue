<script setup lang="ts">
    import { type PrivateDetailedProject , type ProjectPicture } from '../../types/project';
    import { ref, useTemplateRef } from 'vue';
    import { request, server_url } from '../../api/api';
    import { showToast } from '../../utils/toastTrigger';

    const props = defineProps<{
        project : PrivateDetailedProject
    }>()

    const uploading = ref<boolean>(false)
    async function uploadPicture(event: Event) {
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
                `/api/project/${props.project.id}/picture`,
                {
                    method: "POST",
                    body: formData
                },
                true
            )

            showToast("上传成功！" , false)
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
        try {
            setCoverLoading.value = true;
            await request<null>(`/api/project/${props.project.id}/picture/${picture_id}/cover` , {
                method : "PATCH",
            } , true)
            showToast("设置成功" , false)
            props.project.pictures.sort((a : ProjectPicture , b : ProjectPicture) => {
                if (a.id == picture_id)
                    return -1
                if (b.id == picture_id)
                    return 1

                return 0
            })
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
        try {
            deletePictureLoading.value = true
            await request<null>(`/api/project/${props.project.id}/picture/${picture_id}` , {
                method : "DELETE"
            } , true)
            showToast("删除成功" , false)
            props.project.pictures = props.project.pictures.filter((x) => {return x.id != picture_id})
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

</script>

<template>
    <div>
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
            <div v-for="picture in props.project.pictures">
                <img
                    :src="`${server_url}/api/project/${props.project.id}/picture/${picture.id}/thumbnail`"
                />
                <div>
                    <button
                        type="button"
                        @click="setCover(picture.id)"
                        :disabled="setCoverLoading"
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