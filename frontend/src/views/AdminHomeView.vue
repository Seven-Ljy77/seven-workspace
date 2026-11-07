<script setup lang="ts">
    import { RouterLink } from 'vue-router';
</script>

<template>
    <h1>管理员控制台</h1>
    <RouterLink class="link" to="/admin/users">用户管理</RouterLink>
    <RouterLink class="link" to="/admin/projects">项目管理</RouterLink>
    <RouterLink class="link" to="/admin/techtags">标签管理</RouterLink>
</template>

<style lang="css" scoped>
    .link {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-width: 8rem;
        padding: 0.65rem 1rem;
    
        border: 1px solid #b9d7ee;
        border-radius: 8px;
        background-color: #eef7ff;
        color: #17466a;
        font-weight: 600;
        text-decoration: none;

        margin: 10px;
    }
    
    .link:hover {
        background-color: #dcefff;
    }
    
    .link:focus-visible {
        outline: 2px solid #2563eb;
        outline-offset: 3px;
    }
</style>