<!-- 首页的横向音乐卡片 -->

<script setup lang="ts">
    import {
        currentTime , duration , formatSeconds ,
        playing , seek , step , toggle , track
    } from '../music/player';
</script>

<template>
    <section class="music-card" aria-label="背景音乐">
        <div class="info">
            <img :src="track.cover" alt="专辑封面">
            <div class="text">
                <p class="title">{{ track.title }}</p>
                <p class="artist">{{ track.artist }}</p>
            </div>
        </div>

        <div class="progress">
            <span>{{ formatSeconds(currentTime) }}</span>
            <input
                type="range"
                aria-label="播放进度"
                min="0"
                step="1"
                :max="duration || 0"
                :value="currentTime"
                :disabled="!duration"
                @input="seek"
            >
            <span>{{ duration ? formatSeconds(duration) : "--:--" }}</span>
        </div>

        <div class="controls">
            <button type="button" aria-label="上一首" @click="step(-1)">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 5h2v14H6zm3.5 7L19 5v14z"/></svg>
            </button>
            <button class="main" type="button" :aria-label="playing ? '暂停' : '播放'" @click="toggle">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                    <path v-if="playing" d="M7 5h4v14H7zm6 0h4v14h-4z"/>
                    <path v-else d="M8 5v14l11-7z"/>
                </svg>
            </button>
            <button type="button" aria-label="下一首" @click="step(1)">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16 5h2v14h-2zM5 5l9.5 7L5 19z"/></svg>
            </button>
        </div>
    </section>
</template>

<style lang="css" scoped>
    .music-card {
        display: flex;
        align-items: center;
        gap: 1.5rem;
        margin-top: 1.35rem;
        padding: 1rem 1.5rem;
        border: 1px solid var(--line);
        border-radius: 16px;
        background: var(--home-card);
        box-shadow: var(--shadow);
    }
    .info {
        display: flex;
        align-items: center;
        gap: .9rem;
        flex: 0 1 17rem;
        min-width: 0;
    }
    .info img {
        flex: none;
        width: 4rem;
        height: 4rem;
        border-radius: 10px;
        object-fit: cover;
    }
    .text { min-width: 0; }
    .text p {
        margin: 0;
        overflow: hidden;
        white-space: nowrap;
        text-overflow: ellipsis;
    }
    .title { font-weight: 700; }
    .artist {
        color: var(--muted);
        font-size: .875rem;
    }

    .progress {
        display: flex;
        align-items: center;
        gap: .6rem;
        flex: 1;
        min-width: 0;
        color: var(--muted);
        font: .8rem Consolas, monospace;
    }
    .progress input {
        flex: 1;
        min-width: 0;
        cursor: pointer;
    }

    .controls {
        display: flex;
        align-items: center;
        gap: .6rem;
    }
    button {
        display: grid;
        place-items: center;
        width: 2.3rem;
        height: 2.3rem;
        padding: 0;
        border: 0;
        border-radius: 50%;
        background: transparent;
        color: var(--ink);
        cursor: pointer;
    }
    button:hover { background: var(--hover); }
    button svg {
        width: 1.3rem;
        height: 1.3rem;
        fill: currentColor;
    }
    button.main {
        width: 2.9rem;
        height: 2.9rem;
        background: var(--primary);
        color: #fff;
    }
    button.main:hover { filter: brightness(1.12); }
    button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }

    /* 窄屏 : 三部分上下排列 */
    @media (max-width: 48rem) {
        .music-card {
            flex-direction: column;
            align-items: stretch;
            gap: .75rem;
            margin-top: .9rem;
            padding: 1rem;
        }
        .info { flex-basis: auto; }
        .controls { justify-content: center; }
    }
</style>
