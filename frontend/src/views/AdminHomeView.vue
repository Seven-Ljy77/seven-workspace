<script setup lang="ts">
    import BackButton from "../components/BackButton.vue";
    import { RouterLink } from 'vue-router';
</script>

<template>
    <div class="page-heading">
        <h1>管理员控制台</h1>
        <BackButton />
    </div>
    <RouterLink class="link" to="/admin/users">用户管理</RouterLink>
    <RouterLink class="link" to="/admin/projects">项目管理</RouterLink>
    <RouterLink class="link" to="/admin/techtags">标签管理</RouterLink>
    <RouterLink class="link" to="/admin/notes">笔记管理</RouterLink>
    <RouterLink class="link" to="/admin/essays">杂谈管理</RouterLink>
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
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        margin: 0 .65rem .65rem 0;
        min-width: 8.5rem;
        min-height: 4rem;
        color: var(--accent);
    }
    .link:hover {
        background: #eaf3ff;
        border-color: #a9c4e4;
    }
    .link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
</style>
