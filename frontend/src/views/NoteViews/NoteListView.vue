<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { type PublicNote } from "../../types/note.ts";
    import { onMounted , ref } from "vue";
    import { request } from "../../api/api.ts";
    import { showToast } from "../../utils/toastTrigger.ts";
    import { RouterLink } from "vue-router";

    const noteList = ref<PublicNote[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    onMounted(async () => {
        try {
            err.value = ""
            loading.value = true
            noteList.value = await request<PublicNote[]>("/api/note")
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
        <h1>笔记列表</h1>
        <BackButton />
    </div>

    <p v-if="loading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <p v-else-if="noteList.length == 0">暂无笔记</p>
    <div v-else>
        <ul>
            <li v-for="note in noteList">
                <RouterLink
                    :to="`/notes/${note.id}`"
                >{{ note.title }}</RouterLink>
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
</style>