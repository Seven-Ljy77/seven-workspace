<script setup lang="ts">
    import { useRoute } from 'vue-router';
    import { ref, watch } from 'vue';
    import { type PublicDetailedEssay } from '../../types/essay';
    import { request } from '../../api/api';
    import { showToast } from '../../utils/toastTrigger';
    import { formatDateTime } from '../../utils/formatTime';
    import BackButton from '../../components/BackButton.vue';
    import MarkdownPreview from '../../components/EssayComponents/MarkdownPreview.vue';

    const route = useRoute()
    const essay = ref<PublicDetailedEssay | null>(null)
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    watch(
        () => route.params.id,
        () => loadEssay(),
        { immediate : true }
    )

    watch(
        () => essay.value?.title,
        (title) => {
            if (title)
                document.title = `${title} · Seven's Workspace`
        }
    )

    async function loadEssay() {
        essay.value = null
        try {
            err.value = ""
            loading.value = true
            essay.value = await request<PublicDetailedEssay>(`/api/essay/${route.params.id}`)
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
        <h1>杂谈详情</h1>
        <BackButton />
    </div>
    
    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <div class="essay-article" v-else-if="essay">
        <p class="essay-title">{{ essay.title }}</p>
        <p class="essay-meta">杂谈创建时间 {{ formatDateTime(essay.created_at) }}</p>
        <p class="essay-meta">杂谈修改时间 {{ formatDateTime(essay.updated_at) }}</p>

        <!-- markdown 渲染后的正文 -->
        <MarkdownPreview class="essay-body" :content="essay.content" :auth="false" />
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

    /* 文章卡片：标题、时间、正文放在同一张卡片里，限制宽度以保证阅读行宽 */
    .essay-article {
        box-sizing: border-box;
        max-width: 52rem;
        margin-inline: auto;
        padding: clamp(1.25rem, 4vw, 2.25rem);
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
    }
    .essay-title {
        margin: 0 0 .6rem;
        color: var(--ink);
        font-size: clamp(1.5rem, 3.5vw, 2rem);
        font-weight: 750;
        line-height: 1.3;
        letter-spacing: -.02em;
    }
    .essay-meta {
        display: inline-block;
        margin: 0 1.25rem .2rem 0;
        color: var(--muted);
        font-size: .85rem;
    }
    .essay-body {
        margin-top: 1.1rem;
        padding-top: 1.5rem;
        border-top: 1px solid var(--line);
    }
</style>
