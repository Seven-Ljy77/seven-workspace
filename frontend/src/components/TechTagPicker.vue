<!-- 用于在管理员修改项目页渲染标签，以按钮形式渲染 -->
<!-- frontend\src\components\AdminProjectEdit.vue -->

<script setup lang="ts">
    import { onMounted , ref } from 'vue';
    import { request } from '../api/api';
    import { type TechTag } from '../types/project';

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
    .tag-selected {
        box-shadow: 0 0 10px #409eff, 0 0 20px #409eff;
    }
</style>
