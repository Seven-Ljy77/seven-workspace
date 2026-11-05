<script setup lang="ts">
    import { ref , onMounted, useTemplateRef } from 'vue';
    import { useRouter } from 'vue-router';
    import { request } from '../api/api';
    import { type Token } from '../types/main';
    import { me } from '../utils/me';
    import currentUser from '../utils/authStatus';

    const router = useRouter()
    function go(path : string) {
        return router.push(path)
    }

    const username = ref<string>("")
    const password = ref<string>("")
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    const usernameInput = useTemplateRef<HTMLInputElement>("usernameInput")

    onMounted(() => {
        usernameInput.value?.focus()
    })

    async function login() {
        try {
            err.value = ""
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

            window.alert("登录成功")
            go("/")
        } catch (error) {
            let msg : string 
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"
            console.log(msg)
            err.value = msg
            
            localStorage.removeItem("access_token")
            localStorage.removeItem("refresh_token")
            localStorage.removeItem("token_type")
            localStorage.removeItem("User")
            currentUser.value = null
        } finally {
            loading.value = false
        }
    }
</script>

<template>
    <h1>登录</h1>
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
        <p v-else-if="err != ''">{{ err }}</p>
    </form>
</template>

<style lang="css" scoped>
    .login-section {
        display: flex;
        flex-direction: column;
        background-color: rgb(235, 253, 252);
        align-items: center;
        margin: auto;
        min-height: 50%;
        max-width: 50%;
    }

    .login-input {
        margin: 10px;
        height: 30px;
        width: 200px;
        padding: 0;
        font-size: 1.2rem;
    }

    .login-button {
        margin: 10px;
        height: 30px;
        width: 200px;
    }
</style>