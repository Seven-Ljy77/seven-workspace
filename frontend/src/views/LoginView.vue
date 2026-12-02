<script setup lang="ts">
    import BackButton from "../components/BackButton.vue";
    import { ref , onMounted, useTemplateRef } from 'vue';
    import { useRouter } from 'vue-router';
    import { request } from '../api/api';
    import { type Token } from '../types/main';
    import { me } from '../utils/me';
    import { clearAuth } from '../utils/authStatus';
    import { showToast } from '../utils/toastTrigger';

    const router = useRouter()
    function go(path : string) {
        return router.push(path)
    }

    const username = ref<string>("")
    const password = ref<string>("")
    const loading = ref<boolean>(false)

    const usernameInput = useTemplateRef<HTMLInputElement>("usernameInput")

    onMounted(() => {
        usernameInput.value?.focus()
    })

    async function login() {
        try {
            loading.value = true
            const data : Token = await request<Token>("/api/auth/login" , {
                method : "POST",
                headers : {
                    "content-type" : "Application/json"
                },
                body : JSON.stringify({
                    "username" : username.value,
                    "password" : password.value
                })
            })
            
            localStorage.setItem("access_token" , data.access_token)
            localStorage.setItem("refresh_token" , data.refresh_token)
            localStorage.setItem("token_type" , data.token_type)

            await me()

            showToast("登录成功" , false)
            go("/")
        } catch (error) {
            let msg : string 
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"
            console.log(msg)
            showToast(msg , true)
            
            clearAuth()
        } finally {
            loading.value = false
        }
    }
</script>

<template>
    <div class="page-heading">
        <h1>登录</h1>
        <BackButton />
    </div>
    <form class="login-section" v-on:submit.prevent="login()">
        <input class="login-input" placeholder="请输入用户名" v-model="username" ref="usernameInput" autocomplete="username">
        <input class="login-input" placeholder="请输入密码" v-model="password" type="password" autocomplete="current-password">
        <button
            type="submit"
            class="login-button"
            v-bind:disabled="loading || !password || !username"
        >
            提交
        </button>
        <p v-if="loading">加载中</p>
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
        min-width: 0;
        margin: 0;
        overflow-wrap: anywhere;
    }

    h1 {
        margin: 0 0 1.25rem;
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
        text-align: center;
    }
    .login-section {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        display: grid;
        gap: .9rem;
        max-width: 24rem;
        margin: 0 auto;
        padding: clamp(1rem, 5vw, 2rem);
    }
    .login-input {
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
    .login-button {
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
        background: var(--accent);
        border-color: var(--accent);
        color: #fff;
    }
    .login-button:hover:not(:disabled) {
        background: #16487f;
    }
    .login-button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }
    .login-input:focus-visible, .login-button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    p {
        margin: 0;
        font-size: .9rem;
        color: var(--muted);
    }
</style>
