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

</style>