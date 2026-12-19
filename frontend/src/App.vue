<script setup lang="ts">
    import { RouterView , RouterLink , useRouter } from 'vue-router';
    import currentUser, { clearAuth } from './utils/authStatus';
    import { computed, onMounted, ref } from 'vue';
    import { request } from './api/api';
    import Toast from './components/Toast.vue';
    import MusicPlayer from './components/MusicPlayer.vue';
    import { showToast, toastInfo } from './utils/toastTrigger.ts';
    import { me } from './utils/me.ts';

    const router = useRouter()
    const light = ref(false)
    const themeLabel = computed(() => light.value ? '切换到深色模式' : '切换到浅色模式')
    const themeKey = 'seven.theme'
    try {
        light.value = localStorage.getItem(themeKey) === 'light'
    } catch {
        // 禁用本地存储时使用默认深色。
    }

    function toggleTheme() {
        light.value = !light.value
        try {
            localStorage.setItem(themeKey, light.value ? 'light' : 'dark')
        } catch {
            // 存储不可用时，本次访问仍可切换主题。
        }
    }

    onMounted(async() => {
        let str = localStorage.getItem("User")
        if (str == null)
            currentUser.value = null
        else {
            try {
                currentUser.value = JSON.parse(str) 
            } catch (error) {
                currentUser.value = null
                return
            }
            // ↑↑↑ 如果本地没有 User 存储或无效，直接认为未登录
            // 如果本地有有效 User , 再检验是否过期
            try {
                await me()
            } catch (error) {
                currentUser.value = null
            }
        }
    })

    const logoutLoading = ref<boolean>(false)

    async function logout() {
        try{
            logoutLoading.value = true
            const access_token = localStorage.getItem("access_token")
            const refresh_token = localStorage.getItem("refresh_token")
            const token_type = localStorage.getItem("token_type")

            if (!access_token || !refresh_token || !token_type)
                throw new Error("登录状态失效，退出登录失败")
            
            await request<null>("/api/auth/logout" , {
                method : "POST",
                headers : {
                    "content-type" : "application/json"
                },
                body : JSON.stringify({
                    "refresh_token" : refresh_token
                })
            } , true)

            showToast("退出登录成功" , false)
        } catch (error) {
            if (error instanceof Error)
                showToast(error.message , true)
            else
                showToast("未知错误" , true)
        } finally {
            logoutLoading.value = false
            clearAuth();
            await router.push("/")
        }
    }   
</script>

<template>
    <Toast v-bind:toast="toastInfo.toast" v-bind:errorMessage="toastInfo.errorMessage" v-if="toastInfo.valid"/>

    <header :class="{ light }">
        <RouterLink class="website-name" to="/"><span>Seven's Workspace</span></RouterLink>
        <div class="link-section">
            <RouterLink class="link" to="/essays">杂谈</RouterLink>
            <RouterLink class="link" to="/notes">笔记</RouterLink>
            <RouterLink class="link" to="/projects">项目</RouterLink>
            <button class="theme-toggle" type="button" :aria-label="themeLabel"
                :title="themeLabel" @click="toggleTheme">
                <svg viewBox="0 0 24 24" aria-hidden="true">
                    <path v-if="light" d="M21 13a9 9 0 0 1-10-10 9 9 0 1 0 10 10Z"/>
                    <g v-else>
                        <circle cx="12" cy="12" r="4"/>
                        <path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>
                    </g>
                </svg>
            </button>
            <RouterLink class="link" to="/login" v-if="currentUser == null">登录</RouterLink>
            <RouterLink class="link" to="/register" v-if="currentUser == null" v-show="false">注册</RouterLink>
            <RouterLink class="link" to="/" v-if="currentUser != null">你好，{{ currentUser.username }}</RouterLink>
            <RouterLink class="link" to="/admin" v-if="currentUser != null && currentUser.is_admin">后台管理</RouterLink>
            <button
                class="link"
                type="button"
                v-if="currentUser != null"
                v-on:click="logout()"
                v-bind:disabled="logoutLoading"
            >退出登录</button>
        </div>
    </header>

    <main :class="{ light }">
        <RouterView />
    </main>

    <footer :class="{ light }">
        <p>© 2026 Seven · Seven's Workspace</p>
        <p>记录项目、学习与生活。</p>
        <p>联系地址：<b>liujiayi200701@163.com</b> </p>
        <!-- 放在 footer 里是为了继承主题颜色变量 ; 本身固定在右下角 -->
        <MusicPlayer />
    </footer>

</template>

<style lang="css" scoped>
    header, main, footer {
        --ink: #f1f5ff;
        --muted: #acbdd5;
        --accent: #83caff;
        --line: #304766;
        --panel: #192a43;
        --field: #132139;
        --hover: #243e60;
        --title-gradient: linear-gradient(105deg, #69a4ff 10%, #84e6ff);
        --intro: #c1d1e9;
        --home-card: linear-gradient(115deg, #1e3453, #192a43);
        --wave-filter: hue-rotate(-9deg) brightness(1.1);
        --wave-blend: normal;
        --page: #101b30;
        --glow: #20447677;
        --soft: #213957;
        --control-line: #476184;
        --selected: #21456c;
        --selected-ink: #baddff;
        --success: #66e4b1;
        --success-bg: #10352e;
        --warning: #ffcd78;
        --warning-bg: #382a14;
        --danger: #ff899c;
        --danger-bg: #301929;
        --danger-line: #7a394f;
        --danger-hover: #492039;
        --code-bg: #0e1c31;
        --code-ink: #d4e7ff;
        --shadow: inset 0 1px #86bcff21, 0 8px 26px #060e2026;
        --primary: #2966df;
        color-scheme: dark;
        accent-color: var(--accent);
        --gutter: max(5vw, (100% - 70rem) / 2);
        padding-inline: var(--gutter);
        color: var(--ink);
        background: var(--page);
        font: 1rem/1.65 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
        overflow-wrap: anywhere;
    }
    .light {
        color-scheme: light;
        --ink: #14243d;
        --muted: #536987;
        --accent: #2563eb;
        --line: #d5e1f1;
        --panel: #fff;
        --field: #fff;
        --hover: #e6f0ff;
        --title-gradient: linear-gradient(110deg, #2458dc, #078cce);
        --intro: #425a7a;
        --home-card: #ffffffed;
        --wave-filter: invert(1) hue-rotate(178deg) saturate(1.75);
        --wave-blend: multiply;
        --page: #f0f5fc;
        --glow: transparent;
        --soft: #edf4ff;
        --control-line: #a5bbd8;
        --selected: #dcecff;
        --selected-ink: #224f90;
        --success: #10704b;
        --success-bg: #def6ed;
        --warning: #855000;
        --warning-bg: #fff3d5;
        --danger: #b42042;
        --danger-bg: #fff2f5;
        --danger-line: #eab4c0;
        --danger-hover: #ffe0e7;
        --code-bg: #f3f7fc;
        --code-ink: #244a7a;
        --shadow: 0 8px 28px #244b8e09;
    }
    header, footer, .link-section, .website-name {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
    }
    header {
        justify-content: space-between;
        gap: .5rem;
        padding-block: 1.25rem;
        position: sticky;
        top: 0;
        z-index: 5;
        background: #14233bf5;
        backdrop-filter: blur(18px);
        border-bottom: 1px solid var(--line);
    }
    header.light, footer.light { background: #f9fbff; }
    .light .website-name::before { filter: saturate(1.6) brightness(.85); }
    .theme-toggle {
        display: grid;
        place-items: center;
        width: 2.6rem;
        height: 2.6rem;
        padding: 0;
        border: 1px solid var(--line);
        border-radius: 50%;
        color: var(--ink);
        background: transparent;
        cursor: pointer;
    }
    .theme-toggle:hover { background: var(--hover); color: var(--accent); }
    .theme-toggle:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
    .theme-toggle svg {
        width: 1.25rem;
        fill: none;
        stroke: currentColor;
        stroke-linecap: round;
        stroke-width: 1.7;
    }
    .website-name {
        gap: .7rem;
        color: inherit;
        font: bold 1.35rem Arial, sans-serif;
        letter-spacing: -.04em;
        text-decoration: none;
    }
    .website-name::before {
        content: '';
        width: 2.15rem;
        height: 2.15rem;
        background: url('/seven.png') center / contain;
    }
    .link-section { gap: .4rem clamp(.25rem, 1.2vw, 1.25rem); }
    .link {
        padding: .45rem .8rem;
        background: transparent;
        color: inherit;
        border: 1px solid transparent;
        border-radius: 9px;
        font: inherit;
        font-weight: 500;
        cursor: pointer;
        text-decoration: none;
        transition: background-color .16s;
    }
    .link[href="/login"], button.link {
        border-color: var(--control-line);
        padding-inline: 1.25rem;
    }
    .link:hover, .link.router-link-active {
        color: var(--accent);
    }
    .link:not([href="/login"]):not(button) {
        background: linear-gradient(currentColor, currentColor) center bottom / 0 2px no-repeat;
        transition: background-size .2s, color .2s;
    }
    .link:not([href="/login"]):is(:hover, .router-link-active) {
        background-size: 60% 2px;
    }
    .link:disabled { opacity: .6; cursor: wait; }
    main {
        background: radial-gradient(ellipse at 70% 22%, var(--glow), transparent 65%), var(--page);
        isolation: isolate;
        min-width: 0;
        padding-block: clamp(1.25rem, 3.5vw, 3rem);
    }
    footer {
        gap: .25rem 1.5rem;
        padding-block: 1.4rem;
        border-top: 1px solid var(--line);
        font-size: .875rem;
        color: var(--muted);
    }
    footer p { margin: 0; }
    footer p:last-child { margin-left: auto; }
    @media (max-width: 48rem) {
        header { position: static; padding-block: .8rem; justify-content: center; }
        .link-section { width: 100%; justify-content: space-evenly; }
        .link, .link[href="/login"], button.link { padding: .4rem .65rem; font-size: .93rem; }
        footer { flex-direction: column; font-size: .8rem; }
        footer p:last-child { margin-left: 0; }
    }
</style>
