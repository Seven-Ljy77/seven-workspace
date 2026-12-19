<script setup lang="ts">
    import { RouterLink } from 'vue-router';
    import WaveSurface from '../components/WaveSurface.vue';
    import MusicCard from '../components/MusicCard.vue';
    import { onMounted , ref } from 'vue';
    import { type PublicProject } from '../types/project.ts';
    import { type PublicNote } from '../types/note.ts';
    import { type PublicEssay } from '../types/essay.ts';
    import { showToast } from '../utils/toastTrigger.ts';
    import { request } from '../api/api.ts';

    const projects = ref<PublicProject[]>([])
    const notes = ref<PublicNote[]>([])
    const essays = ref<PublicEssay[]>([])
    const loading = ref<boolean>(false)
    const err = ref<string>("")
    onMounted(async() => {
        await loadEverything()
    })

    async function loadEverything() {
        try {
            loading.value = true
            err.value = ""

            projects.value = await request<PublicProject[]>("/api/project/public")
            notes.value = await request<PublicNote[]>("/api/note")
            essays.value = await request<PublicEssay[]>("/api/essay")

            projects.value = projects.value.sort((a : PublicProject , b : PublicProject) => {
                return new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
            }).slice(0 , 3)
            notes.value = notes.value.sort((a : PublicNote , b : PublicNote) => {
                return new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
            }).slice(0 , 3)
            essays.value = essays.value.sort((a : PublicEssay , b : PublicEssay) => {
                return new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
            }).slice(0 , 3)
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            console.log(msg)
            showToast(msg , true)
            err.value = msg
        } finally {
            loading.value = false
        }
    }
</script>

<template>
    <section class="hero">
        <div class="intro">
            <p class="eyebrow">Personal Workspace</p>
            <h1>Hi, I’m <span>Seven.</span></h1>
            <p class="bio">一名热爱编程与创造的大学生。<br>在这里分享我的项目、学习笔记与生活随想。</p>
            <RouterLink class="action" to="/projects">查看我的项目 <span aria-hidden="true">→</span></RouterLink>
        </div>
        <WaveSurface />
    </section>
    <nav aria-label="内容栏目">
        <RouterLink to="/essays">
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M4 20l4.5-1L21 6.5 17.5 3 5 15.5 4 20Zm11-14.5L18.5 9M13 20h8"/>
            </svg>
            <strong>杂谈</strong>
            <span>日常生活中的思考与随想</span>
        </RouterLink>
        <RouterLink to="/notes">
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>
            </svg>
            <strong>笔记</strong>
            <span>学习记录与技术知识总结</span>
        </RouterLink>
        <RouterLink to="/projects">
            <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16"/>
            </svg>
            <strong>项目</strong>
            <span>个人作品与最新开发进展</span>
        </RouterLink>
    </nav>

    <MusicCard />

    <div class="recent">
        <p class="recent-title">最近更新</p>

        <p class="recent-state" v-if="loading">加载中</p>
        <p class="recent-state" v-else-if="err != ''">{{ err }}</p>
        <div class="recent-columns" v-else>
            <div class="recent-column">
                <p class="recent-name">杂谈</p>
                <p class="recent-state" v-if="essays.length == 0">暂无杂谈</p>
                <div class="recent-body" v-else>
                    <ul>
                        <li v-for="essay in essays">
                            <RouterLink :to="`/essays/${essay.id}`">
                                <p class="recent-item-title">{{ essay.title }}</p>
                                <p class="recent-date">{{ (new Date(essay.updated_at)).toLocaleDateString('sv-SE') }}</p>
                            </RouterLink>
                        </li>
                    </ul>

                    <RouterLink class="recent-more" to="/essays">查看全部 →</RouterLink>
                </div>
            </div>
            
            <div class="recent-column">
                <p class="recent-name">笔记</p>
                <p class="recent-state" v-if="notes.length == 0">暂无笔记</p>
                <div class="recent-body" v-else>
                    <ul>
                        <li v-for="note in notes">
                            <RouterLink :to="`/notes/${note.id}`">
                                <p class="recent-item-title">{{ note.title }}</p>
                                <p class="recent-date">{{ (new Date(note.updated_at)).toLocaleDateString('sv-SE') }}</p>
                            </RouterLink>
                        </li>
                    </ul>
                    <RouterLink class="recent-more" to="/notes">查看全部 →</RouterLink>
                </div>
            </div>
            
            <div class="recent-column">
                <p class="recent-name">项目</p>
                <p class="recent-state" v-if="projects.length == 0">暂无项目</p>
                <div class="recent-body" v-else>
                    <ul>
                        <li v-for="project in projects">
                            <RouterLink :to="`/projects/${project.id}`">
                                <p class="recent-item-title">{{ project.title }}</p>
                                <p class="recent-date">{{ (new Date(project.updated_at)).toLocaleDateString('sv-SE') }}</p>
                            </RouterLink>
                        </li>
                    </ul>
                    <RouterLink class="recent-more" to="/projects">查看全部 →</RouterLink>
                </div>
            </div>
        </div>
    </div>
</template>

<style lang="css" scoped>
    .hero {
        position: relative;
        display: flex;
        align-items: center;
        min-height: clamp(25rem, 33vw, 28rem);
        margin-bottom: 2rem;
    }
    .hero::before {
        content: '';
        position: absolute;
        inset: -2rem -4vw;
        z-index: -1;
        background:
            linear-gradient(#689bff16 1px, transparent 1px) center / 48px 48px,
            linear-gradient(90deg, #689bff16 1px, transparent 1px) center / 48px 48px;
        mask-image: radial-gradient(ellipse 55% 70% at 70% 50%, black, transparent);
    }
    .eyebrow {
        display: flex;
        align-items: center;
        gap: .9rem;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: .17em;
        font: 600 .8rem/1.5 Consolas, monospace;
        color: var(--accent);
    }
    .eyebrow::before {
        content: '';
        width: 2.25rem;
        height: 2px;
        background: currentColor;
    }
    h1 {
        margin: 1.1rem 0 1.35rem;
        font: 700 clamp(3rem, 6.4vw, 5.8rem)/1.1 Arial, sans-serif;
        letter-spacing: -.065em;
    }
    h1 span {
        background: var(--title-gradient);
        background-clip: text;
        color: transparent;
    }
    .bio {
        color: var(--intro);
        margin: 0 0 2rem;
        font-size: clamp(1rem, 1.4vw, 1.15rem);
        line-height: 1.95;
        letter-spacing: .035em;
    }
    a {
        color: inherit;
        text-decoration: none;
        transition: transform .2s, border-color .2s, box-shadow .2s;
    }
    .action {
        color: #fff;
        display: inline-flex;
        align-items: center;
        gap: 1.1rem;
        padding: .8rem 1.4rem;
        font-weight: 600;
        border-radius: 9px;
        background: linear-gradient(110deg, #387afe, #2465ea);
        box-shadow: inset 0 1px #ffffff50, 0 6px 25px #2465ea33;
    }
    .action span { font: 1.4rem/1 Arial; }
    .action:hover { box-shadow: 0 6px 28px #387cff66; }
    nav {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 1.35rem;
    }
    nav a {
        position: relative;
        padding: clamp(1.25rem, 2.3vw, 2rem);
        border: 1px solid var(--line);
        background: var(--home-card);
        box-shadow: var(--shadow);
        border-radius: 16px;
    }
    nav a::after {
        position: absolute;
        right: 1.6rem;
        top: 1.6rem;
        content: '↗';
        color: var(--muted);
        font: 1.5rem/1 Arial, sans-serif;
    }
    svg {
        width: 2rem;
        height: 2rem;
        fill: none;
        stroke: var(--accent);
        stroke-width: 1.6;
        stroke-linecap: round;
        stroke-linejoin: round;
    }
    strong { display: block; margin: 1rem 0 .28rem; font-size: 1.4rem; }
    nav span { color: var(--muted); font-size: .94rem; }
    nav a:hover {
        border-color: #487cbb;
        box-shadow: 0 8px 32px #2064ed1a;
    }
    .recent {
        margin-top: 2.5rem;
    }
    .recent p {
        margin: 0;
    }
    .recent .recent-title {
        display: flex;
        align-items: center;
        gap: .75rem;
        margin-bottom: 1.1rem;
        font-size: 1.4rem;
        font-weight: 700;
    }
    .recent-title::before {
        content: '';
        width: 4px;
        height: 1.3rem;
        border-radius: 2px;
        background: var(--accent);
    }
    .recent-columns {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 1.35rem;
    }
    .recent-column,
    .recent > .recent-state {
        border: 1px solid var(--line);
        border-radius: 16px;
        background: var(--home-card);
        box-shadow: var(--shadow);
    }
    .recent > .recent-state {
        padding: 2rem;
        text-align: center;
        color: var(--muted);
    }
    .recent-column {
        display: flex;
        flex-direction: column;
        padding: 1.25rem 1.25rem 1rem;
    }
    .recent .recent-name {
        padding-bottom: .7rem;
        border-bottom: 1px solid var(--line);
        color: var(--accent);
        font-weight: 700;
    }
    .recent-column > .recent-state {
        padding: 1.25rem 0;
        color: var(--muted);
        font-size: .9rem;
    }
    .recent-body {
        display: flex;
        flex: 1;
        flex-direction: column;
    }
    .recent-body ul {
        margin: 0;
        padding: 0;
        list-style: none;
    }
    .recent-body li + li {
        border-top: 1px dashed var(--line);
    }
    .recent-body li a {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: .75rem;
        padding: .8rem 0;
    }
    .recent .recent-item-title {
        min-width: 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }
    .recent .recent-date {
        flex: none;
        color: var(--muted);
        font: .8rem Consolas, monospace;
    }
    .recent-body li a:hover .recent-item-title,
    .recent-more:hover {
        color: var(--accent);
    }
    .recent-more {
        align-self: flex-end;
        margin-top: auto;
        padding-top: .75rem;
        color: var(--muted);
        font-size: .875rem;
    }
    .recent a:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    @media (prefers-reduced-motion: no-preference) {
        .intro { animation: enter .45s ease-out; }
        nav a:hover { transform: translateY(-3px); }
    }
    @keyframes enter {
        from { opacity: 0; transform: translateY(10px); }
    }
    @media (max-width: 48rem) {
        .hero { flex-direction: column; text-align: center; margin: 1.5rem 0 0; }
        .eyebrow { justify-content: center; }
        .eyebrow::before { display: none; }
        h1 { font-size: clamp(2.7rem, 12vw, 4rem); }
        .bio { font-size: clamp(.82rem, 3.6vw, 1rem); margin-bottom: 1.4rem; }
        nav { grid-template-columns: 1fr; gap: .9rem; }
        .recent-columns { grid-template-columns: minmax(0, 1fr); gap: .9rem; }
        nav a { display: grid; grid-template-columns: auto 1fr; column-gap: 1.1rem; }
        svg { grid-row: span 2; align-self: center; }
        strong { margin: 0; font-size: 1.15rem; }
        nav span { font-size: .85rem; }
        nav a::after { top: 50%; transform: translateY(-50%); right: 1rem; }
    }
</style>
