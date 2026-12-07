<script setup lang="ts">
    import { ref , watch , onUnmounted, useTemplateRef } from 'vue';
    import { useRoute } from 'vue-router';
    import { type NotePictureInfo } from '../../types/note';
    import { request } from '../../api/api';
    import { showToast } from '../../utils/toastTrigger';
    import BackButton from '../../components/BackButton.vue';
    import MarkdownPreview from '../../components/NoteComponents/MarkdownPreview.vue';

    const route = useRoute()
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    const data = ref<NotePictureInfo | null>(null)

    watch(
        () => route.params.id,
        () => loadNote(),
        { immediate: true }
    )

    async function loadNote() {
        releaseBlob()
        try {
            loading.value = true
            err.value = ""
            data.value = await request<NotePictureInfo>(`/api/note/${route.params.id}/picture` , {} , true)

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

    let previewBlobURLs : string[] = []
    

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

    // 映射 , 将原 url 映射为预取获得的 blob url
    // 为了防止覆盖原 data 的数据 , data 的数据要用来请求上传图片接口 , 不能被覆盖
    const indexToUrlMap = ref<Record<number, string>>({})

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
                `/api/note/${route.params.id}/picture`,
                {
                    method: "POST",
                    body: formData
                },
                true
            )

            showToast("上传成功！" , false)
            loadNote()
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

            await request<null>(`/api/note/${data.value.id}/picture/${picture_id}` , {
                method : "DELETE"
            } , true)
            showToast("删除成功！" , false)
            loadNote()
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

    <p v-if="loading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <div v-else-if="data != null">
        <p>笔记编号：{{ data.id }}</p>
        <p>笔记标题：{{ data.title }}</p>

        <ul>
            <li v-for="(link , index) in data.links">
                <p>![{{ link.alt }}]({{ link.link }})</p>
                
                <p>{{ link.status }}</p>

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
                    :disabled="link.status != 'Configured'"
                    @click="openDeletePictureDialog(link.picture_id)"
                >删除图片</button>

                <img
                    v-if="(link.status == 'External' || link.status == 'Configured') && indexToUrlMap[index] != 'failed'"
                    :src="indexToUrlMap[index]"
                    alt="预览图"
                />

                <p v-else-if="indexToUrlMap[index] === 'failed'">
                    预览图获取失败
                </p>
            </li>
        </ul>

        <MarkdownPreview :content="data.content" :auth="true"/>
    </div>

    <dialog ref="deletePictureDialog">
        <h2>是否确认删除该图片</h2>
        <button @click="deletePicture(pictureIDToBeDeleted)" :disabled="delete_loading">确认</button>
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
    }

    h1 {
        margin: 0 0 1.25rem;
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
    }

    li {
        display: flex;
        flex-direction: row;
        border : 1px solid black;
        margin : 10px;
    }

    li > *{
        display: block;
        margin: 10px;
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