<!-- 用于在项目列表页(管理员/公开) 渲染标签，只渲染文字 -->
<!-- frontend\src\components\AdminProjectList.vue -->
<!-- frontend\src\components\ProjectList.vue -->

<script setup lang="ts">
    defineProps<{
        techtags : string[]
    }>()
</script>

<template>
    <p v-if="techtags.length == 0">暂无技术栈标签</p>
    <div v-else>
        <p>项目用到的技术栈：</p>
        <div class="tag-section">
            <p v-for="tag in techtags" class="tag">
                {{ tag }}
            </p>
        </div>
    </div>
</template>

<style lang="css" scoped>
    .tag-section {
        display: flex;
        flex-direction: row;
    }

    .tag {
        font-size: 0.9rem;
        display: block;
        border-radius: 12px;
        padding: 5px;
        background-color: rgb(150, 203, 253);
        text-align: center;
        margin: 3px;
    }
</style>