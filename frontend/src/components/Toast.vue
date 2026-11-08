<!-- 弹出提示信息 -->

<script setup lang="ts">
    import { computed } from 'vue';

    const props = defineProps<{
        toast : string
        errorMessage : boolean
    }>()

    const backgoundColor = computed(() => {
        return props.errorMessage ? "#B91C1C" : "#15803D"
    })
</script>

<template>
    <div class="toast-section">
        {{ toast }}
    </div>
</template>

<style lang="css" scoped>
    .toast-section {
        box-sizing: border-box;
        width: max-content;
        max-width: min(420px, calc(100vw - 32px));
        margin: 0;
        padding: 10px 16px;

        font-family: inherit;
        font-size: 0.9375rem; /* 根字号为 16px 时，等于 15px */
        line-height: 1.5;
        text-align: center;
        overflow-wrap: anywhere;

        color: #fff;

        background-color: v-bind(backgoundColor);
        /* background-color: #B91C1C; */

        border-radius: 8px;
        box-shadow: 0 4px 16px rgb(0 0 0 / 15%);

        position: fixed;
        top: 8vh;
        left: 50%;
        transform: translateX(-50%);
    }
</style>