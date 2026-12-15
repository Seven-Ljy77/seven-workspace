<script setup lang="ts">
    import { ref , onMounted, useTemplateRef } from 'vue';
    import { request } from '../api/api';
    import { useRouter } from 'vue-router';
    import { showToast } from '../utils/toastTrigger';

    const router = useRouter()
    function go(path : string) {
        return router.push(path)
    }

    const username = ref<string>("")
    const password = ref<string>("")
    const password_again = ref<string>("")
    const loading = ref<boolean>(false)

    const usernameInput = useTemplateRef<HTMLInputElement>("usernameInput")

    onMounted(() => {
        usernameInput.value?.focus()
    })

    async function register() {
        try {
            loading.value = true
            await request<null>("/api/auth/register" , {
                method : "POST",
                headers : {
                    "content-type" : "Application/json"
                },
                body : JSON.stringify({
                    "username" : username.value,
                    "password" : password.value
                })
            })
            showToast("注册成功，请前往登录" , false)
            go("/login")
        } catch (error) {
            let msg : string 
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"
            console.log(msg)
            showToast(msg , true)
        } finally {
            loading.value = false
        }
    }
</script>

<template>
    <h1 class="auth-title">注册</h1>
    <form class="register-section" v-on:submit.prevent="register()">
        <input class="register-input" placeholder="请输入用户名" v-model="username" ref="usernameInput" autocomplete="username">
        <input class="register-input" placeholder="请输入密码" v-model="password" type="password" autocomplete="new-password">
        <input class="register-input" placeholder="请再次输入密码" v-model="password_again" type="password" autocomplete="new-password">
        <p class="field-error" v-if="password_again && password != password_again">两次密码输入不一致 !</p>
        <button
            type="submit"
            class="register-button"
            v-bind:disabled="loading || (password != password_again) || !password || !username"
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
    .register-section {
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
    .register-input {
        width: 100%;
    }

    .register-input {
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
    .register-input:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }
    .register-input:disabled {
        background-color: var(--soft);
        color: var(--muted);
    }

    .register-button {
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
    .register-button:hover:not(:disabled) {
        background: var(--hover);
    }
    .register-button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .register-button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .register-button {
        background: var(--primary);
        border-color: var(--accent);
        color: #fff;
    }
    .register-button:hover:not(:disabled) {
        background: #2254b8;
    }

    p {
        margin: 0;
        color: var(--muted);
        font-size: .9rem;
        text-align: center;
    }

    .field-error {
        color: var(--danger);
    }
</style>
