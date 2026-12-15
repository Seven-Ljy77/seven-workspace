<!-- 用于在项目列表页(管理员/公开) 渲染标签，只渲染文字 -->
<!-- frontend\src\views\ProjectViews\AdminProjectListView.vue -->
<!-- frontend\src\views\ProjectViews\ProjectListView.vue -->
<!-- frontend\src\views\ProjectViews\ProjectDetailView.vue -->

<script setup lang="ts">
    defineProps<{
        techtags : string[]
    }>()
</script>

<template>
    <p class="tag-empty" v-if="techtags.length == 0">暂无技术栈标签</p>
    <div v-else>
        <p class="tag-label">项目用到的技术栈：</p>
        <div class="tag-section">
            <p v-for="tag in techtags" class="tag">
                {{ tag }}
            </p>
        </div>
    </div>
</template>

<style lang="css" scoped>
    .tag-empty,
    .tag-label {
        margin: .5rem 0 .35rem;
        color: var(--muted);
        font-size: .875rem;
    }
    .tag-section {
        display: flex;
        flex-wrap: wrap;
        gap: .4rem;
    }
    .tag {
        max-width: 100%;
        box-sizing: border-box;
        margin: 0;
        padding: .15rem .65rem;
        border: 1px solid var(--soft);
        border-radius: 999px;
        background: var(--soft);
        color: var(--selected-ink);
        font-size: .82rem;
    }
</style>
