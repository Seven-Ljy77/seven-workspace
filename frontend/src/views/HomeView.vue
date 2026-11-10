<script setup lang="ts">
    import { RouterLink } from 'vue-router';
</script>

<template>
    <h1>首页</h1>
    <p>个人简介</p>
    <p>这是我的网站</p>
    <RouterLink class="link" to="/projects">查看我的项目 →</RouterLink>
</template>

<style lang="css" scoped>
    h1 {
        margin: clamp(2rem, 10vh, 6rem) 0 1rem;
        font-size: clamp(2.8rem, 9vw, 6rem);
        line-height: 1.05;
        letter-spacing: -.045em;
        color: var(--ink);
    }
    p {
        margin: .35rem 0;
        color: var(--muted);
        font-size: 1.1rem;
    }
    p:first-of-type {
        color: var(--accent);
        font-weight: 700;
    }
    .link {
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
        margin: 1.35rem 0 3rem;
    }
    .link:hover {
        background: #16487f;
    }
    .link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
</style>
