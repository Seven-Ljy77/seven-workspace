<!-- 用于管理员创建项目页 frontend\src\views\ProjectViews\AdminProjectCreateView.vue 创建项目  -->

<script setup lang="ts">
    import { type PrivateDetailedProject } from '../../types/project';
    import { ref , computed, useTemplateRef } from 'vue';
    import TechTagPicker from './TechTagPicker.vue';
    import { showToast } from '../../utils/toastTrigger.ts';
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
    <form class="project-form" v-on:submit.prevent="emitCreate()">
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
            <div class="status-controls">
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
            <div class="status-controls">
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

<style lang="css" scoped>
    .project-form {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 1rem 1.25rem;
        max-width: 54rem;
        padding: clamp(1rem, 4vw, 2rem);
    }
    .project-form > div:first-child, .project-form > div:nth-child(2), .project-form > div:nth-child(3), .project-form > div:last-of-type {
        grid-column: 1 / -1;
    }
    h3 {
        margin: 0 0 .35rem;
        font-size: .95rem;
    }
    input {
        box-sizing: border-box;
        width: 100%;
        min-width: 0;
        padding: .7rem .8rem;
        border: 1px solid #becddc;
        border-radius: 8px;
        color: var(--ink);
        background: #fff;
        font: inherit;
    }
    input:disabled {
        background: #f2f5fa;
        color: var(--muted);
    }
    input:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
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
    }
    button:hover:not(:disabled) {
        background: #edf5ff;
    }
    button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }
    .project-form .status-controls > button {
        margin: 0 .35rem .25rem 0;
    }
    .project-form .status-controls > button:disabled {
        background: #dbeafe;
        color: #174b87;
        border-color: #93b5de;
        opacity: 1;
        cursor: default;
    }
    .project-form > button[type="submit"] {
        background: var(--accent);
        border-color: var(--accent);
        color: #fff;
        grid-column: 1 / -1;
        justify-self: start;
    }
    .project-form > button[type="submit"]:hover {
        background: #16487f;
    }
    @media (max-width: 38rem) {
        .project-form {
            grid-template-columns: minmax(0, 1fr);
        }
    }
</style>
