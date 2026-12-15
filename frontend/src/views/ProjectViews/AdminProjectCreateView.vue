<script setup lang="ts">
    import BackButton from "../../components/BackButton.vue";
    import TechTagPicker from '../../components/ProjectComponents/TechTagPicker.vue';
    import { request } from '../../api/api.ts';
    import { showToast } from '../../utils/toastTrigger.ts';
    import { useRouter } from 'vue-router';
    import { ref , computed , useTemplateRef , onMounted } from 'vue';

    const router = useRouter()

    const titleInput = useTemplateRef<HTMLInputElement>("titleInput")
    onMounted(() => {
        titleInput.value?.focus()
    })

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

    async function createProject() {
        if (!validProjectInfo.value) {
            showToast("请完整填写项目信息" , true)
            return
        }

        try {
            await request<null>(`/api/project` , {
                method : "POST",
                headers : {
                    "content-type" : "application/json"
                },
                body : JSON.stringify({
                    "title" : title.value,
                    "summary" : summary.value,
                    "description" : description.value ? description.value : null,
                    "source_url" : source_url.value ? source_url.value : null,
                    "demo_url" : demo_url.value ? demo_url.value : null,
                    "is_completed" : is_completed.value,
                    "is_public" : is_public.value,
                    "progress_note" : progress_note.value ? progress_note.value : null,
                    "techtags" : [...project_techtags.value]
                })
            } , true)
            showToast("创建项目成功" , false)
            router.push("/admin/projects")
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
        <h1>新建项目</h1>
        <BackButton />
    </div>
    <form class="project-form" v-on:submit.prevent="createProject()">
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
