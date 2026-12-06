<script setup lang="ts">
    import BackButton from '../../components/BackButton.vue';
    import { ref , watch , computed, onUnmounted } from 'vue';
    import { type PrivateDetailedNote } from '../../types/note.ts';
    import { request } from '../../api/api.ts';
    import { useRoute } from 'vue-router';
    import { showToast } from '../../utils/toastTrigger.ts';
    import { renderMarkdown } from '../../utils/markdown.ts';
    import { server_url } from '../../api/api.ts';
    import { RouterLink } from 'vue-router';

    let previewBlobURLs : string[] = []

    onUnmounted(() => {
        for (const blobUrl of previewBlobURLs)
            URL.revokeObjectURL(blobUrl)

        previewBlobURLs = []
    })

    const textareaWrap = ref<"soft" | "off">("soft")

    const RenderedContent = computed(() => {
        return renderMarkdown(draft.value?.content ?? "")
    })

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

    async function submit() {
        if (!draft.value)
            return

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
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            submit_err.value = msg
            console.log(msg)
            showToast(msg , true)
        } finally {
            submit_loading.value = false
        }
    }

    // 这是最终的 markdown 预览 html 文本 , 是 RenderedContent 经过图片预取后得到的
    const preview_html = ref<string>("")

    // watch 的第二个函数 , 可以默认接受两个参数 : 新值和旧值
    // 因此只写一个 html 参数表示接受 RenderedContent 变化后的新值
    watch(
        () => {
            for (const blobUrl of previewBlobURLs)
                URL.revokeObjectURL(blobUrl)

            previewBlobURLs = []

            return RenderedContent.value
        },
        async (html) => {
            const dom = new DOMParser().parseFromString(html , "text/html") // 将 html 字符串转化为 dom 对象
            const images = dom.querySelectorAll("img")                      // 筛选 <img> 标签

            // 对每个 <img> 标签 , 判断如果是本站接口就执行预取生成 blob
            for (const image of images) {
                const src = image.getAttribute("src")
                if (!src)
                    continue

                try {
                    const backendUrl = new URL(server_url)
                    const url = new URL(src, backendUrl)

                    const isBackend = url.origin === backendUrl.origin
                    const isPictureApi =
                        /^\/api\/note\/\d+\/picture\/\d+$/.test(url.pathname)

                    if (isBackend && isPictureApi){
                        const blob = await request<Blob>(
                            url.pathname,
                            {},
                            true,
                            "blob"
                        )

                        const blobUrl = URL.createObjectURL(blob)
                        image.setAttribute("src", blobUrl)
                        previewBlobURLs.push(blobUrl)
                    }
                } catch (error) {
                    const msg = error instanceof Error ? error.message : "未知错误"
                    showToast(msg , true)
                    console.log(msg)
                }
            }

            preview_html.value = dom.body.innerHTML // 将 dom 对象再转化为 html 字符串存入预览
        },
        { immediate : true }
    )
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
                <input v-model="draft.created_at" disabled>
            </div>

            <div>
                <h3>笔记修改时间</h3>
                <input v-model="draft.updated_at" disabled>
            </div>
            
            <div>
                <RouterLink :to="`/admin/notes/${route.params.id}/picture`">配置当前笔记图片</RouterLink>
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
                        rows="20"
                        placeholder="请输入 markdown 正文"
                        :wrap="textareaWrap"
                    ></textarea>

                    <div
                        class="markdown-body"
                        v-html="preview_html"
                        v-if="preview_on"
                    ></div>
                </div>
            </div>

            <button
                type="submit"
                :disabled="submit_loading"
            >保存修改</button>
        </form>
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

    textarea {
        box-sizing: border-box;
        width: 100%;
        resize: vertical;
        font-family: Consolas, monospace;
        line-height: 1.6;
    }

    .textarea-section {
        display: flex;
        flex-direction: row;
    }

    .textarea-section > textarea ,
    .textarea-section > div {
        margin: 10px;
        border: 1px solid black;
    }
</style>