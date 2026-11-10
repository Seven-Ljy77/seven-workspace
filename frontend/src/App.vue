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
            <RouterLink class="link" to="/login" v-if="currentUser == null">登录</RouterLink>
            <RouterLink class="link" to="/register" v-if="currentUser == null">注册</RouterLink>
            <RouterLink class="link" to="/" v-if="currentUser != null">你好，{{ currentUser.username }}</RouterLink>
            <RouterLink class="link" to="/admin" v-if="currentUser != null && currentUser.is_admin">后台管理</RouterLink>
            <button class="link" type="button" v-if="currentUser != null" v-on:click="logout()" v-bind:disabled="logoutLoading">退出登录</button>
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
    /* App.vue 头部导航栏 */
    header  {
        padding: 10px;
        display: flex;
        flex-direction: row;
        align-items: center;
        align-content: stretch;
        background-color: rgb(224, 241, 255);
    }

    .website-name {
        flex: 1;
        color: black;
        text-decoration: none;
    }

    .website-name > span {
        color: red;
        font-weight: 500;
        font-size: 2rem;
    }

    .link-section {
        display: flex;
        flex-direction: row;
        justify-content: space-between;
    }

    .link {
        display: block;
        font-size: 1.5rem;
        line-height: 1.5;
        color: black;
        text-decoration: none;
        padding: 0.25rem 0.5rem;
        margin: 0px 10px;

        border: none;
        background-color: transparent;
        font-family: inherit;
        cursor: pointer;
    }

    /* App.vue 底部页脚 */
    footer {
        padding: 10px;
        display: flex;
        flex-wrap: wrap;
        flex-direction: row;
        background-color: rgb(224, 241, 255);
    }

    footer > p {
        display: block;
        margin: 10px;
    }

    main {
        margin: 10px
    }
</style>
