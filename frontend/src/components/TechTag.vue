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
    <ul v-else>
        <li v-for="techtag in techtags">
            {{ techtag }}
        </li>
    </ul>
</template>
