<script setup lang="ts">
    import { RouterView , RouterLink , useRouter } from 'vue-router';
    import currentUser from './utils/authStatus';
    import { onMounted, ref } from 'vue';
    import { request } from './api/api';
    import Toast from './components/Toast.vue';
    import { showToast, toastInfo } from './utils/toastTrigger.ts';
    import { me } from './utils/me.ts';

    const router = useRouter()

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
                str = localStorage.getItem("User")
                if (str == null)
                    throw new Error("Invalid User")
                currentUser.value = JSON.parse(str)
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
            router.push("/")
        } catch (error) {
            if (error instanceof Error)
                showToast(error.message , true)
            else
                showToast("未知错误" , true)
        } finally {
            logoutLoading.value = false
            localStorage.removeItem("access_token")
            localStorage.removeItem("refresh_token")
            localStorage.removeItem("token_type")
            localStorage.removeItem("User")
            currentUser.value = null
        }
    }   
</script>

<template>
    <Toast v-bind:toast="toastInfo.toast" v-bind:errorMessage="toastInfo.errorMessage" v-if="toastInfo.valid"/>

    <header>
        <RouterLink class="website-name" to="/"><span>Seven's Workspace</span></RouterLink>
        <div class="link-section">
            <RouterLink class="link" to="/projects">项目</RouterLink>
            <RouterLink class="link" to="/login" v-if="currentUser == null" v-show="false">登录</RouterLink>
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

    <main>
        <RouterView />
    </main>

    <footer>
        <p>© 2026 Seven · Seven's Workspace</p>
        <p>记录项目、学习与生活。</p>
        <p>联系地址：<b>liujiayi200701@163.com</b> </p>
    </footer>

</template>

<style lang="css" scoped>
    header, main, footer {
        --ink: #162940;
        --muted: #51677e;
        --accent: #215da6;
        --line: #d9e5f1;
        font-family: system-ui, "Microsoft YaHei", sans-serif;
        color: var(--ink);
        line-height: 1.6;
    }
    header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: .65rem 1.5rem;
        padding: .85rem max(1rem, calc((100% - 72rem) / 2));
        border-bottom: 1px solid var(--line);
        background: #fff;
    }
    .website-name {
        color: var(--ink);
        font-size: 1.2rem;
        font-weight: 750;
        text-decoration: none;
        overflow-wrap: anywhere;
    }
    .link-section {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: .25rem;
        min-width: 0;
    }
    .link {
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
        background: transparent;
        border-color: transparent;
        max-width: 100%;
        overflow-wrap: anywhere;
    }
    .link:hover:not(:disabled), a.link.router-link-active {
        background: #eaf3ff;
        color: var(--accent);
    }
    .link:disabled {
        cursor: not-allowed;
        opacity: .62;
    }
    .link:focus-visible, .website-name:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    main {
        min-width: 0;
        padding: clamp(1.5rem, 5vw, 3.5rem) max(1rem, calc((100% - 72rem) / 2));
        background: #f4f8fc;
        overflow-wrap: anywhere;
    }
    footer {
        display: flex;
        flex-wrap: wrap;
        gap: .25rem 1.5rem;
        padding: 1rem max(1rem, calc((100% - 72rem) / 2));
        background: #fff;
        border-top: 1px solid var(--line);
        font-size: .875rem;
        color: var(--muted);
    }
    footer > p {
        margin: 0;
        min-width: 0;
        overflow-wrap: anywhere;
    }
</style>
