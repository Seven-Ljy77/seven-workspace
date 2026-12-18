<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import { useRoute } from 'vue-router';
    import { ref , watch } from 'vue';
    import { type PrivateDetailedProject } from '../../types/project';
    import TechTagPicker from '../../components/ProjectComponents/TechTagPicker.vue';
    import { request } from '../../api/api.ts';
    import { showToast } from '../../utils/toastTrigger.ts';
    import { formatDateTime } from '../../utils/formatTime';
    import ProjectPictureManager from "../../components/ProjectComponents/ProjectPictureManager.vue";

    const route = useRoute()
    const project = ref<PrivateDetailedProject | null>(null)
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    watch(
        () => (route.params.id),
        () => (loadProject()),
        { immediate: true }
    )

    async function loadProject() {
        project.value = null
        try {
            err.value = ""
            loading.value = true
            project.value = await request<PrivateDetailedProject>(`/api/project/private/${route.params.id}` , {} , true)
        } catch (error) {
            let msg : string;
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"

            console.log(msg)
            err.value = msg
            showToast(msg , true)
        } finally {
            loading.value = false
        }
    }

    function handleSelect(tags : string[]) {
        if (project.value)
            project.value.project_techtags = [...tags]
    }

    async function saveEdit() {
        const draft = project.value
        if (!draft)
            return

        try {
            await request<null>(`/api/project/${draft.id}` , {
                method : "PUT",
                headers : {
                    "content-type" : "application/json"
                },
                body : JSON.stringify({
                    "title" : draft.title,
                    "summary" : draft.summary,
                    "description" : draft.description,
                    "source_url" : draft.source_url,
                    "demo_url" : draft.demo_url,
                    "is_completed" : draft.is_completed,
                    "is_public" : draft.is_public,
                    "progress_note" : draft.progress_note,
                    "techtags" : [...draft.project_techtags]
                })
            } , true)
            showToast("修改成功" , false)
        } catch (error) {
            let msg : string
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"

            console.log(msg)
            showToast(msg , true)
        }
    }
</script>

<template>
    <div class="page-heading">
        <h1>项目详情</h1>
        <BackButton />
    </div>
    <p class="page-state" v-if="loading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ``">{{ err }}</p>
    <div v-else-if="project">
        <form class="project-form" v-on:submit.prevent="saveEdit()">
            <div>
                <h3>项目标题</h3>
                <input v-model="project.title">
            </div>

            <div>
                <h3>项目简介</h3>
                <input v-model="project.summary">
            </div>

            <div>
                <h3>项目描述</h3>
                <input v-model="project.description">
            </div>

            <div>
                <h3>项目源码地址</h3>
                <input v-model="project.source_url">
            </div>

            <div>
                <h3>项目演示地址</h3>
                <input v-model="project.demo_url">
            </div>

            <div>
                <h3>项目状态</h3>
                <div class="status-controls">
                    <button
                        v-on:click="project.is_completed = true"
                        v-bind:disabled="project.is_completed"
                        type="button"
                    >已完成</button>
                    <button
                        v-on:click="project.is_completed = false"
                        v-bind:disabled="!project.is_completed"
                        type="button"
                    >进行中</button>
                </div>
            </div>

            <div>
                <h3>项目进展说明</h3>
                <input v-model="project.progress_note">
            </div>

            <div>
                <h3>项目创建时间</h3>
                <input :value="formatDateTime(project.created_at)" disabled>
            </div>

            <div>
                <h3>项目修改时间</h3>
                <input :value="formatDateTime(project.updated_at)" disabled>
            </div>

            <div>
                <h3>项目公开状态</h3>
                <div class="status-controls">
                    <button
                        v-on:click="project.is_public = true"
                        v-bind:disabled="project.is_public"
                        type="button"
                    >公开</button>
                    <button
                        v-on:click="project.is_public = false"
                        v-bind:disabled="!project.is_public"
                        type="button"
                    >未公开</button>
                </div>
            </div>

            <div>
                <h3>项目技术栈标签</h3>
                <TechTagPicker
                    v-bind:tags="project.project_techtags"
                    v-on:select="handleSelect"
                />
            </div>

            <button type="submit">保存修改</button>
        </form>

        <ProjectPictureManager :project_id="project.id"/>
    </div>
</template>

<style lang="css" scoped>
    .page-heading {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        margin-bottom: 1.25rem;
    }
    .page-heading h1 {
        border-left: .25rem solid var(--accent);
        padding-left: .75rem;
        min-width: 0;
        margin: 0;
        overflow-wrap: anywhere;
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
    }

    .page-state {
        margin: 0;
        padding: 1.5rem 1.25rem;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        color: var(--muted);
        text-align: center;
    }
    .page-error {
        border-color: var(--danger-line);
        color: var(--danger);
    }

    .project-form {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 1.1rem 1.25rem;
        min-width: 0;
        padding: clamp(1rem, 4vw, 2rem);
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
    }
    .project-form > * {
        min-width: 0;
    }
    /* 标题 / 简介 / 描述 / 标签 独占一行 */
    .project-form > div:first-child,
    .project-form > div:nth-child(2),
    .project-form > div:nth-child(3),
    .project-form > div:last-of-type {
        grid-column: 1 / -1;
    }
    .project-form h3 {
        margin: 0 0 .35rem;
        font-size: .95rem;
    }
    .project-form input {
        width: 100%;
    }

    .project-form input {
        box-sizing: border-box;
        min-width: 0;
        min-height: 2.75rem;
        padding: .6rem .8rem;
        border: 1px solid var(--control-line);
        border-radius: 8px;
        background-color: var(--field);
        color: var(--ink);
        font: inherit;
    }
    .project-form input:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }
    .project-form input:disabled {
        background-color: var(--soft);
        color: var(--muted);
    }

    /* 二选一 : 分段按钮 , 当前选中的那个处于 disabled 状态 */
    .status-controls {
        display: inline-flex;
        flex-wrap: wrap;
    }

    .status-controls > button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .95rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--panel);
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }
    .status-controls > button:hover:not(:disabled) {
        background: var(--hover);
    }
    .status-controls > button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .status-controls > button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .status-controls > button {
        border-radius: 0;
    }
    .status-controls > button:first-child {
        border-radius: 8px 0 0 8px;
    }
    .status-controls > button:last-child {
        border-radius: 0 8px 8px 0;
        border-left: 0;
    }
    .status-controls > button:disabled {
        background: var(--selected);
        color: var(--selected-ink);
        opacity: 1;
        cursor: default;
    }
    .project-form > button[type="submit"] {
        grid-column: 1 / -1;
        justify-self: start;
    }

    .project-form > button[type="submit"] {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-height: 2.5rem;
        box-sizing: border-box;
        padding: .5rem .95rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--panel);
        color: var(--ink);
        font: inherit;
        font-weight: 600;
        text-decoration: none;
        cursor: pointer;
    }
    .project-form > button[type="submit"]:hover:not(:disabled) {
        background: var(--hover);
    }
    .project-form > button[type="submit"]:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .project-form > button[type="submit"]:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .project-form > button[type="submit"] {
        background: var(--primary);
        border-color: var(--accent);
        color: #fff;
    }
    .project-form > button[type="submit"]:hover:not(:disabled) {
        background: #2254b8;
    }

    @media (max-width: 38rem) {
        .project-form {
            grid-template-columns: minmax(0, 1fr);
        }
    }
</style>
