// 全站共用的播放状态 : 右下角播放器和首页卡片读写同一份
// <audio> 元素只有一个 , 放在 MusicPlayer.vue 里

import { computed , nextTick , ref } from 'vue';
import { playlist } from './playlist';
import { showToast } from '../utils/toastTrigger';

let audio : HTMLAudioElement | null = null

const index = ref<number>(0)

export const playing = ref<boolean>(false)
export const currentTime = ref<number>(0)
export const duration = ref<number>(0)
export const volume = ref<number>(0.5)
export const track = computed(() => playlist[index.value]!)

export function bindAudio(element : HTMLAudioElement | null) {
    audio = element
}

async function play() {
    if (!audio)
        return

    audio.volume = volume.value
    try {
        await audio.play()
    } catch (error) {
        // 快速切歌时上一次播放会被中断 , 不算失败
        if (error instanceof DOMException && error.name === "AbortError")
            return

        console.log(error)
        showToast("音乐播放失败" , true)
    }
}

export function toggle() {
    if (playing.value)
        audio?.pause()
    else
        play()
}

// 上一首 (-1) / 下一首 (1) , 首尾循环
export async function step(d : number , autoplay : boolean = playing.value) {
    const next = (index.value + d + playlist.length) % playlist.length

    if (next === index.value) {
        // 歌单只有一首时 , 从头开始
        if (audio)
            audio.currentTime = 0
    } else {
        index.value = next
        currentTime.value = 0
        duration.value = 0
    }

    await nextTick()    // 等 <audio> 的 src 更新
    if (autoplay)
        play()
}

export function seek(event : Event) {
    const value = Number((event.target as HTMLInputElement).value)
    if (audio)
        audio.currentTime = value
    currentTime.value = value
}

export function changeVolume(event : Event) {
    volume.value = Number((event.target as HTMLInputElement).value)
    if (audio)
        audio.volume = volume.value
}

export function formatSeconds(seconds : number) {
    const total = Math.floor(seconds)
    return `${Math.floor(total / 60)}:${String(total % 60).padStart(2 , "0")}`
}
