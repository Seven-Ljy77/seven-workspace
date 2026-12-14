<script setup lang="ts">
    import { RouterLink } from 'vue-router';
</script>

<template>
    <h1 class="home-title">首页</h1>
    <p class="home-tagline">个人简介</p>
    <p class="home-text">这是我的网站</p>
    <RouterLink class="home-action" to="/projects">查看我的项目 →</RouterLink>
</template>

<style lang="css" scoped>
    .home-title {
        margin: clamp(1rem, 8vh, 5rem) 0 1rem;
        font-size: clamp(2.8rem, 9vw, 5.5rem);
        line-height: 1.05;
        letter-spacing: -.045em;
    }
    .home-tagline {
        margin: .35rem 0;
        color: var(--accent);
        font-size: 1.15rem;
        font-weight: 700;
    }
    .home-text {
        margin: .35rem 0;
        color: var(--muted);
        font-size: 1.1rem;
    }
    .home-action {
        margin-top: 1.5rem;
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
        background: #fff;
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }
    .home-action:hover:not(:disabled) {
        background: #edf5ff;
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
        background: var(--accent);
        border-color: var(--accent);
        color: #fff;
    }
    .home-action:hover:not(:disabled) {
        background: #16487f;
    }
</style>
