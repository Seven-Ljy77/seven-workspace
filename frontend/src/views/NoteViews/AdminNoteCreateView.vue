<script setup lang="ts">
    import { onMounted, ref, useTemplateRef } from 'vue';
    import BackButton from '../../components/BackButton.vue';
    import MarkdownPreview from '../../components/NoteComponents/MarkdownPreview.vue';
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

    async function createNote() {
        if (!title.value.trim()) {
            showToast("笔记标题不能为空！" , true)
            return
        }

        try {
            createLoading.value = true
            createErr.value = ""

            await request<null>("/api/note" , {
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
            router.push("/admin/notes")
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
</script>

<template>
    <div class="page-heading">
        <h1>新建笔记</h1>
        <BackButton />
    </div>

    <form @submit.prevent="createNote()">
        <div>
            <h3>标题</h3>
            <input v-model="title" ref="titleInput">
        </div>

        <div>
            <h3>笔记公开状态</h3>
            <div>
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

        <div>
            <h3>内容</h3>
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
                    v-model="content"
                    placeholder="请输入 markdown 正文"
                    :wrap="textareaWrap"
                ></textarea>

                <MarkdownPreview :content="content" :auth="true" v-if="preview_on"/>
            </div>
        </div>

        <button
            type="submit"
            :disabled="createLoading"
        >创建</button>
    </form>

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
</style>