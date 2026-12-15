<script setup lang="ts">
    import { useRouter } from 'vue-router';

    const router = useRouter()

    function goBack() {
        if (router.options.history.state.back)
            router.back()
        else
            router.replace('/')
    }
</script>

<template>
    <button class="back-button" type="button" @click="goBack">返回</button>
</template>

<style lang="css" scoped>
    .back-button {
        flex-shrink: 0;
        min-height: 2.5rem;
        padding: .5rem 1rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--panel);
        color: var(--accent);
        font: inherit;
        font-weight: 600;
        cursor: pointer;
    }
    .back-button:hover {
        background: var(--soft);
        border-color: #457abe;
    }
    .back-button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
</style>
