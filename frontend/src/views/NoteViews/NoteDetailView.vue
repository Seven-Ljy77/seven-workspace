<script setup lang="ts">
    import { useRoute } from 'vue-router';
    import { ref, watch , computed } from 'vue';
    import { type PublicDetailedNote } from '../../types/note';
    import { request } from '../../api/api';
    import { showToast } from '../../utils/toastTrigger';
    import BackButton from '../../components/BackButton.vue';
    import { renderMarkdown } from '../../utils/markdown.ts';

    const route = useRoute()
    const note = ref<PublicDetailedNote | null>(null)
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    const mdRenderedContent = computed(() => {
        return renderMarkdown(note.value?.content ?? "")
    })

    watch(
        () => (route.params.id),
        () => (loadNote()),
        { immediate : true }
    )

    async function loadNote() {
        note.value = null
        try {
            err.value = ""
            loading.value = true
            note.value = await request<PublicDetailedNote>(`/api/note/${route.params.id}`)
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            err.value = msg
            showToast(msg , true)
        } finally {
            loading.value = false
        }
    }
</script>

<template>
    <div class="page-heading">
        <h1>笔记详情</h1>
        <BackButton />
    </div>
    
    <p v-if="loading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <div v-else-if="note">
        <p>{{ note.title }}</p>
        <p>笔记创建时间 {{ note.created_at }}</p>
        <p>笔记修改时间 {{ note.updated_at }}</p>

        <!-- markdown 渲染后的正文 -->
        <div class="markdown-body" v-html="mdRenderedContent"></div>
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
</style>