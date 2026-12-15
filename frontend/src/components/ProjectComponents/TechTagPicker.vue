<!-- 用于在管理员修改项目页渲染标签，以按钮形式渲染 -->
<!-- frontend\src\views\ProjectViews\AdminProjectCreateView.vue -->
<!-- frontend\src\views\ProjectViews\AdminProjectEditView.vue -->

<script setup lang="ts">
    import { onMounted , ref , watch } from 'vue';
    import { request } from '../../api/api';
    import { type TechTag } from '../../types/project';

    const props = defineProps<{
        tags: string[]
    }>()

    const tags_chosen = ref<string[]>([...props.tags])
    watch(
        () => props.tags,
        (v) => { tags_chosen.value = [...v] }
    )
    
    const emit = defineEmits<{
        select : [tags : string[]]
    }>()

    const alltags = ref<TechTag[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    onMounted(async() => {
        try {
            loading.value = true
            err.value = ""
            alltags.value = await request<TechTag[]>("/api/project/techtag")
        } catch (error) {
            let msg : string
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"

            console.log(msg)
            err.value = msg
        } finally {
            loading.value = false
        }
    })

    function change_tag(name : string) {
        if (tags_chosen.value.includes(name))
            tags_chosen.value = tags_chosen.value.filter(tag => tag != name)
        else 
            tags_chosen.value.push(name)

        emit("select" , [...tags_chosen.value])
    }
</script>

<template>
    <p v-if="loading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <div class="tag-picker" v-else>
        <button
            v-for="tag in alltags"
            v-bind:class="{ 'tag-selected' : tags_chosen.includes(tag.name) }"
            v-on:click="change_tag(tag.name)"
            type="button"
        >{{ tag.name }}</button>
    </div>
</template>

<style lang="css" scoped>
    .tag-picker {
        display: flex;
        flex-wrap: wrap;
        gap: .4rem;
    }

    .tag-picker > button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .95rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--field);
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }
    .tag-picker > button:hover:not(:disabled) {
        background: var(--hover);
    }
    .tag-picker > button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .tag-picker > button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .tag-picker > button {
        min-height: 2.2rem;
        padding: .3rem .85rem;
        border-radius: 999px;
        font-size: .875rem;
    }
    .tag-picker > button.tag-selected {
        background: var(--selected);
        border-color: #498aca;
        color: var(--selected-ink);
    }
    p {
        margin: 0;
        color: var(--muted);
    }
</style>
