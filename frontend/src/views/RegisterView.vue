<script setup lang="ts">
    import { ref , onMounted, useTemplateRef } from 'vue';
    import { request } from '../api/api';
    import { useRouter } from 'vue-router';

    const router = useRouter()
    function go(path : string) {
        return router.push(path)
    }

    const username = ref<string>("")
    const password = ref<string>("")
    const password_again = ref<string>("")
    const loading = ref<boolean>(false)
    const err = ref<string>("")

    const usernameInput = useTemplateRef<HTMLInputElement>("usernameInput")

    onMounted(() => {
        usernameInput.value?.focus()
    })

    async function register() {
        try {
            err.value = ""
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
            window.alert("注册成功，请前往登录")
            go("/login")
        } catch (error) {
            let msg : string 
            if (error instanceof Error)
                msg = error.message
            else
                msg = "未知错误"
            console.log(msg)
            err.value = msg
        } finally {
            loading.value = false
        }
    }
</script>

<template>
    <h1>注册</h1>
    <form class="register-section" v-on:submit.prevent="register()">
        <input class="register-input" placeholder="请输入用户名" v-model="username" ref="usernameInput" autocomplete="username">
        <input class="register-input" placeholder="请输入密码" v-model="password" type="password" autocomplete="new-password">
        <input class="register-input" placeholder="请再次输入密码" v-model="password_again" type="password" autocomplete="new-password">
        <p v-if="password_again && password != password_again">两次密码输入不一致 !</p>
        <button
            type="submit"
            class="register-button"
            v-bind:disabled="loading || (password != password_again) || !password || !username"
        >
            提交
        </button>
        <p v-if="loading">加载中</p>
        <p v-else-if="err != ''">{{ err }}</p>
    </form>
</template>

<style lang="css" scoped>
    .register-section {
        display: flex;
        flex-direction: column;
        background-color: rgb(235, 253, 252);
        align-items: center;
        margin: auto;
        min-height: 50%;
        max-width: 50%;
    }

    .register-input {
        margin: 10px;
        height: 30px;
        width: 200px;
        padding: 0;
        font-size: 1.2rem;
    }

    .register-button {
        margin: 10px;
        height: 30px;
        width: 200px;
    }
</style>