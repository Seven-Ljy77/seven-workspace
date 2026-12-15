<script setup lang="ts">
    import BackButton from "../components/BackButton.vue";
    import { RouterLink } from 'vue-router';
</script>

<template>
    <div class="page-heading">
        <h1>管理员控制台</h1>
        <BackButton />
    </div>
    <RouterLink class="admin-link" to="/admin/users">用户管理</RouterLink>
    <RouterLink class="admin-link" to="/admin/projects">项目管理</RouterLink>
    <RouterLink class="admin-link" to="/admin/techtags">标签管理</RouterLink>
    <RouterLink class="admin-link" to="/admin/notes">笔记管理</RouterLink>
    <RouterLink class="admin-link" to="/admin/essays">杂谈管理</RouterLink>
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

    .admin-link {
        display: inline-flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        width: 15rem;
        max-width: 100%;
        min-height: 5rem;
        box-sizing: border-box;
        margin: 0 .85rem .85rem 0;
        padding: 1rem 1.25rem;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
        color: var(--ink);
        font-weight: 600;
        text-decoration: none;
        transition: border-color .15s, box-shadow .15s;
    }
    .admin-link::after {
        content: "→";
        color: var(--accent);
    }
    .admin-link:hover {
        border-color: #457abe;
        box-shadow: 0 8px 28px #1f68c51c;
    }
    .admin-link:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    @media (max-width: 34rem) {
        .admin-link {
            width: 100%;
        }
    }
</style>
