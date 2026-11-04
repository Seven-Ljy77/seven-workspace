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