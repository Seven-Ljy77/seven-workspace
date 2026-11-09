<!-- 用于管理员创建项目页 frontend\src\views\ProjectViews\AdminProjectCreateView.vue 创建项目  -->

<script setup lang="ts">
    import { type PrivateDetailedProject } from '../types/project';
    import { ref , computed, useTemplateRef } from 'vue';
    import TechTagPicker from './TechTagPicker.vue';
    import { showToast } from '../utils/toastTrigger.ts';
    import { onMounted } from 'vue';


    const titleInput = useTemplateRef<HTMLInputElement>("titleInput")
    onMounted(() => {
        titleInput.value?.focus()
    })

    const emit = defineEmits<{
        create: [project : Omit<PrivateDetailedProject, 'id' | 'created_at' | 'updated_at'>]
    }>()

    const title = ref<string>("")
    const summary = ref<string>("")
    const description = ref<string>("")
    const source_url = ref<string>("")
    const demo_url = ref<string>("")
    const is_completed = ref<boolean>(false)
    const progress_note = ref<string>("")
    const is_public = ref<boolean>(false)
    const project_techtags = ref<string[]>([])
    

    const validProjectInfo = computed(() => {
        return title.value.trim() != "" &&
            summary.value.trim() != ""
    })

    function handleSelect(tags : string[]) {
        project_techtags.value = [...tags]
    }

    function emitCreate() {
        if (!validProjectInfo.value) {
            showToast("请完整填写项目信息" , true)
            return
        }
        
        const draft = ref<Omit<PrivateDetailedProject, 'id' | 'created_at' | 'updated_at'>>({
            title : title.value,
            summary : summary.value,
            description : description.value ? description.value : null,
            source_url : source_url.value ? source_url.value : null,
            demo_url : demo_url.value ? demo_url.value : null,
            is_completed : is_completed.value,
            is_public : is_public.value,
            progress_note : progress_note.value ? progress_note.value : null,
            project_techtags : [...project_techtags.value]
        })

        emit('create' , draft.value)
    }
</script>

<template>
    <form v-on:submit.prevent="emitCreate()">
        <div>
            <h3>项目标题</h3>
            <input v-model="title" ref="titleInput">
        </div>

        <div>
            <h3>项目简介</h3>
            <input v-model="summary">
        </div>

        <div>
            <h3>项目描述</h3>
            <input v-model="description">
        </div>

        <div>
            <h3>项目源码地址</h3>
            <input v-model="source_url">
        </div>

        <div>
            <h3>项目演示地址</h3>
            <input v-model="demo_url">
        </div>

        <div>
            <h3>项目状态</h3>
            <div>
                <button
                    v-on:click="is_completed = true"
                    v-bind:disabled="is_completed"
                    type="button"
                >已完成</button>
                <button
                    v-on:click="is_completed = false"
                    v-bind:disabled="!is_completed"
                    type="button"
                >进行中</button>
            </div>
        </div>

        <div>
            <h3>项目进展说明</h3>
            <input v-model="progress_note">
        </div>

        <div>
            <h3>项目公开状态</h3>
            <div>
                <button
                    v-on:click="is_public = true"
                    v-bind:disabled="is_public"
                    type="button"
                >公开</button>
                <button
                    v-on:click="is_public = false"
                    v-bind:disabled="!is_public"
                    type="button"
                >未公开</button>
            </div>
        </div>

        <div>
            <h3>项目技术栈标签</h3>
            <TechTagPicker
                v-bind:tags="[]"
                v-on:select="handleSelect"
            />
        </div>

        <button type="submit">创建项目</button>
    </form>
</template>
