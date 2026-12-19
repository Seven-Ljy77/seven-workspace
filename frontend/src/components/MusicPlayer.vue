<!-- 右下角悬浮音乐播放器 -->

<script setup lang="ts">
    import { onMounted , onUnmounted , ref , useTemplateRef } from 'vue';
    import { useRoute } from 'vue-router';
    import {
        bindAudio , changeVolume , currentTime , duration , formatSeconds ,
        playing , seek , step , toggle , track , volume
    } from '../music/player';

    const route = useRoute()
    const expanded = ref<boolean>(false)
    const audio = useTemplateRef<HTMLAudioElement>("audio")

    onMounted(() => bindAudio(audio.value))
    onUnmounted(() => bindAudio(null))
</script>

<template>
    <div class="music-player">
        <!-- 始终保留在页面上 , 收起面板时音乐不会停 -->
        <audio
            ref="audio"
            :src="track.src"
            preload="none"
            @play="playing = true"
            @pause="playing = false"
            @timeupdate="currentTime = audio?.currentTime ?? 0"
            @durationchange="duration = audio?.duration || 0"
            @ended="step(1 , true)"
        ></audio>

        <!-- 首页有自己的音乐卡片 , 这里不再重复显示 -->
        <template v-if="route.path !== '/'">
            <div class="panel" v-if="expanded">
                <div class="info">
                    <img class="cover" :src="track.cover" alt="专辑封面">
                    <div class="text">
                        <p class="title">{{ track.title }}</p>
                        <p class="artist">{{ track.artist }}</p>
                    </div>
                    <button class="icon collapse" type="button" aria-label="收起播放器" @click="expanded = false">
                        <svg viewBox="0 0 24 24" aria-hidden="true"><path class="line" d="m6 9 6 6 6-6"/></svg>
                    </button>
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
                    <button class="icon" type="button" aria-label="上一首" @click="step(-1)">
                        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 5h2v14H6zm3.5 7L19 5v14z"/></svg>
                    </button>
                    <button class="icon main" type="button" :aria-label="playing ? '暂停' : '播放'" @click="toggle">
                        <svg viewBox="0 0 24 24" aria-hidden="true">
                            <path v-if="playing" d="M7 5h4v14H7zm6 0h4v14h-4z"/>
                            <path v-else d="M8 5v14l11-7z"/>
                        </svg>
                    </button>
                    <button class="icon" type="button" aria-label="下一首" @click="step(1)">
                        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16 5h2v14h-2zM5 5l9.500 7L5 19z"/></svg>
                    </button>
                </div>

                <label class="volume">
                    <span>音量</span>
                    <input type="range" min="0" max="1" step="0.05" :value="volume" @input="changeVolume">
                </label>
            </div>

            <button class="disc" type="button" v-else aria-label="打开音乐播放器" @click="expanded = true">
                <img :src="track.cover" :class="{ spinning: playing }" alt="">
            </button>
        </template>
    </div>
</template>

<style lang="css" scoped>
    .music-player {
        position: fixed;
        right: 1rem;
        bottom: 1rem;
        z-index: 6;
        color: var(--ink);
    }

    /* 收起状态 : 圆形唱片 */
    .disc {
        display: block;
        width: 3.4rem;
        height: 3.4rem;
        padding: 0;
        overflow: hidden;
        border: 2px solid var(--accent);
        border-radius: 50%;
        background: var(--panel);
        box-shadow: 0 6px 20px #0005;
        cursor: pointer;
    }
    .disc img {
        display: block;
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    .spinning { animation: spin 8s linear infinite; }
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    @media (prefers-reduced-motion: reduce) {
        .spinning { animation: none; }
    }

    .panel {
        box-sizing: border-box;
        width: min(19rem, calc(100vw - 2rem));
        padding: .9rem;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 10px 30px #0005;
    }
    .info {
        display: flex;
        align-items: center;
        gap: .75rem;
    }
    .cover {
        flex: none;
        width: 3.6rem;
        height: 3.6rem;
        border-radius: 10px;
        object-fit: cover;
    }
    .text {
        flex: 1;
        min-width: 0;
    }
    .text p {
        margin: 0;
        overflow: hidden;
        white-space: nowrap;
        text-overflow: ellipsis;
    }
    .title { font-weight: 600; }
    .artist {
        color: var(--muted);
        font-size: .85rem;
    }
    .collapse { align-self: flex-start; }

    .progress,
    .volume {
        display: flex;
        align-items: center;
        gap: .5rem;
        color: var(--muted);
        font-size: .75rem;
    }
    .progress { margin-top: .75rem; }
    .progress input,
    .volume input {
        flex: 1;
        min-width: 0;
        cursor: pointer;
    }

    .controls {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 1.25rem;
        margin: .5rem 0;
    }
    .icon {
        display: grid;
        place-items: center;
        flex: none;
        width: 2.2rem;
        height: 2.2rem;
        padding: 0;
        border: 0;
        border-radius: 50%;
        background: transparent;
        color: var(--ink);
        cursor: pointer;
    }
    .icon:hover { background: var(--hover); }
    .icon svg {
        width: 1.3rem;
        height: 1.3rem;
        fill: currentColor;
    }
    .icon svg .line {
        fill: none;
        stroke: currentColor;
        stroke-width: 2;
    }
    .icon.main {
        width: 2.8rem;
        height: 2.8rem;
        background: var(--primary);
        color: #fff;
    }
    .icon.main:hover { filter: brightness(1.12); }

    .icon:focus-visible,
    .disc:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
</style>
