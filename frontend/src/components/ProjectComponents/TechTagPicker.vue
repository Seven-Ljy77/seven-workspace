<!-- 用于在管理员修改项目页渲染标签，以按钮形式渲染 -->
<!-- frontend\src\views\ProjectViews\AdminProjectCreateView.vue -->
<!-- frontend\src\views\ProjectViews\AdminProjectEditView.vue -->

<script setup lang="ts">
    import { onMounted , ref } from 'vue';
    import { request } from '../../api/api';
    import { type TechTag } from '../../types/project';

    const props = defineProps<{
        tags: string[]
    }>()

    const tags_chosen = ref<string[]>([...props.tags])
    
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
    <div v-else>
        <button
            v-for="tag in alltags"
            v-bind:class="{ 'tag-selected' : tags_chosen.includes(tag.name) }"
            v-on:click="change_tag(tag.name)"
            type="button"
        >{{ tag.name }}</button>
    </div>
</template>

<style lang="css" scoped>
    div {
        display: flex;
        flex-wrap: wrap;
        gap: .4rem;
    }
    button {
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
        border-radius: 999px;
        min-height: 2.2rem;
        font-size: .875rem;
    }
    button:hover {
        background: #edf5ff;
    }
    button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    button.tag-selected {
        background: #dbeafe;
        color: #174b87;
        border-color: #93b5de;
    }
    p {
        margin: 0;
        color: var(--muted);
    }
</style>
