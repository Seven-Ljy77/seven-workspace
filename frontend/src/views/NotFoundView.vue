<script setup lang="ts">
    import BackButton from "../components/BackButton.vue";
    import { RouterLink } from 'vue-router';
</script>

<template>
    <div class="page-heading">
        <h1>当前路径暂无内容</h1>
        <BackButton />
    </div>
    <RouterLink class="home-action" to="/">回到首页</RouterLink>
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
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
    }

    .page-heading {
        margin-top: clamp(1rem, 6vh, 4rem);
    }

    .home-action {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .95rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--panel);
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }
    .home-action:hover:not(:disabled) {
        background: var(--hover);
    }
    .home-action:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .home-action:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .home-action {
        background: var(--primary);
        border-color: var(--accent);
        color: #fff;
    }
    .home-action:hover:not(:disabled) {
        background: #2254b8;
    }
</style>
