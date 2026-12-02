<script setup lang="ts">
    import BackButton from "../components/BackButton.vue";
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
    <div class="page-heading">
        <h1>注册</h1>
        <BackButton />
    </div>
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
    .register-section {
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
    .register-input {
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
    .register-button {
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
    .register-button:hover:not(:disabled) {
        background: #16487f;
    }
    .register-button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }
    .register-input:focus-visible, .register-button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    p {
        margin: 0;
        font-size: .9rem;
        color: var(--muted);
    }
    .field-error {
        color: #a22235;
    }
</style>
