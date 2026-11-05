<script setup lang="ts">
    import { RouterView , RouterLink } from 'vue-router';
    import currentUser from './utils/authStatus';
    import { onMounted } from 'vue';

    onMounted(() => {
        const str = localStorage.getItem("User")
        if (str == null)
            currentUser.value = null
        else {
            try {
                currentUser.value = JSON.parse(str) 
            } catch (error) {
                currentUser.value = null
            }
        }
    })
</script>

<template>

    <header>
        <RouterLink class="website-name" to="/"><span>Seven's Workspace</span></RouterLink>
        <div class="link-section">
            <RouterLink class="link" to="/projects">项目</RouterLink>
            <RouterLink class="link" to="/login" v-if="currentUser == null">登录</RouterLink>
            <RouterLink class="link" to="/register" v-if="currentUser == null">注册</RouterLink>
            <RouterLink class="link" to="/" v-if="currentUser != null">你好，{{ currentUser.username }}</RouterLink>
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

// 缺少组件：管理员控制台总页面，用户个人主页