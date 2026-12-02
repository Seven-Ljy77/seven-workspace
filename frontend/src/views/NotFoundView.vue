<script setup lang="ts">
    import BackButton from "../components/BackButton.vue";
    import { RouterLink } from 'vue-router';
</script>

<template>
    <div class="page-heading">
        <h1>当前路径暂无内容</h1>
        <BackButton />
    </div>
    <RouterLink to="/">回到首页</RouterLink>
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
        margin-top: clamp(2rem, 8vh, 5rem);
    }
    a {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .85rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #fff;
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
        background: var(--accent);
        border-color: var(--accent);
        color: #fff;
    }
    a:hover {
        background: #16487f;
    }
    a:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
</style>
