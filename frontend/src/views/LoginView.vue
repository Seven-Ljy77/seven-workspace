<script setup lang="ts">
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
    <h1 class="auth-title">登录</h1>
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
    .auth-title::before {
        content: '';
        display: block;
        margin: 0 auto .8rem;
        width: 4rem;
        height: 4rem;
        background: url('/seven.png') center / contain;

    }
    .auth-title {
        margin: 0 0 1.25rem;
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
        text-align: center;
    }
    .login-section {
        display: grid;
        gap: .9rem;
        max-width: 24rem;
        margin: 0 auto;
        padding: clamp(1.25rem, 5vw, 2rem);
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
    }
    .login-input {
        width: 100%;
    }

    .login-input {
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
    .login-input:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }
    .login-input:disabled {
        background-color: var(--soft);
        color: var(--muted);
    }

    .login-button {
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
    .login-button:hover:not(:disabled) {
        background: var(--hover);
    }
    .login-button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .login-button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .login-button {
        background: var(--primary);
        border-color: var(--accent);
        color: #fff;
    }
    .login-button:hover:not(:disabled) {
        background: #2254b8;
    }

    p {
        margin: 0;
        color: var(--muted);
        font-size: .9rem;
        text-align: center;
    }
</style>
