<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { type PublicEssay } from "../../types/essay.ts";
    import { onMounted , ref } from "vue";
    import { request } from "../../api/api.ts";
    import { showToast } from "../../utils/toastTrigger.ts";
    import { RouterLink } from "vue-router";

    const essayList = ref<PublicEssay[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    onMounted(async () => {
        try {
            err.value = ""
            loading.value = true
            essayList.value = await request<PublicEssay[]>("/api/essay")
        } catch (error : unknown) {
            const msg = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            err.value = msg
            showToast(msg , true)
        } finally {
            loading.value = false
        }
    })
</script>

<template>
    <div class="page-heading">
        <h1>杂谈列表</h1>
        <BackButton />
    </div>

    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <p class="page-state" v-else-if="essayList.length == 0">暂无杂谈</p>
    <div v-else>
        <ul class="essay-list">
            <li class="essay-item" v-for="essay in essayList">
                <RouterLink
                    class="essay-link"
                    :to="`/essays/${essay.id}`"
                >{{ essay.title }}</RouterLink>
            </li>
        </ul>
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

    .page-state {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        padding: 1rem 1.25rem;
        color: var(--muted);
    }
    .page-error {
        color: #a22235;
    }

    /* 杂谈列表：每条杂谈一张整行卡片，整张卡片都可点击 */
    .essay-list {
        display: grid;
        gap: .75rem;
        margin: 0;
        padding: 0;
        list-style: none;
    }
    .essay-item {
        min-width: 0;
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 12px;
        box-shadow: 0 6px 22px #183b5b0a;
        transition: border-color .15s, box-shadow .15s;
    }
    .essay-item:hover {
        border-color: #a9c4e4;
        box-shadow: 0 10px 28px #183b5b14;
    }
    .essay-link {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        padding: 1rem 1.25rem;
        border-radius: 12px;
        color: var(--ink);
        font-size: 1.05rem;
        font-weight: 650;
        line-height: 1.5;
        text-decoration: none;
    }
    .essay-link::after {
        content: "→";
        flex-shrink: 0;
        color: var(--accent);
        transition: transform .15s;
    }
    .essay-link:hover {
        color: var(--accent);
    }
    .essay-item:hover .essay-link::after {
        transform: translateX(.2rem);
    }
    .essay-link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }
</style>