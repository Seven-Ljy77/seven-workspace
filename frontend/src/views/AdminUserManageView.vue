<script setup lang="ts">
    import BackButton from "../components/BackButton.vue";
    import { computed, onMounted , ref, useTemplateRef } from 'vue';
    import { type User } from '../types/main';
    import { request } from '../api/api';
    import { showToast } from '../utils/toastTrigger';
    import currentUser from '../utils/authStatus';

    const users = ref<User[]>([])
    const usersLoading = ref<boolean>(false)
    const err = ref<string>("")

    onMounted(async() => {
        await loadUsers()
    })

    async function loadUsers() {
        try {
            usersLoading.value = true
            err.value = ""
            users.value = await request<User[]>("/api/auth/users" , {} , true)
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            err.value = msg
            console.log(msg)
            showToast(msg , true)
        } finally {
            usersLoading.value = false
        }
    }

    const changeAdminStatusLoading = ref<boolean>(false)
    async function changeAdminStatus(user_id : number , status : boolean) { // status  True : 修改为管理员  False : 修改为非管理员
        try {
            changeAdminStatusLoading.value = true
            await request<null>(`/api/auth/users/${user_id}` , {
                method : "PATCH",
                headers : {
                    "content-type" : "application/json"
                },
                body : JSON.stringify({
                    "is_admin" : status
                })
            } , true)
            showToast("修改成功" , false)
            const user = users.value.find(item => item.id == user_id)
            if(user)
                user.is_admin = status
        } catch (error) {
            const msg = error instanceof Error ? error.message : "未知错误"
            showToast(msg , true)
        } finally {
            changeAdminStatusLoading.value = false
        }
    }

    const deleteUserLoading = ref<boolean>(false)
    async function deleteUser(user_id : number) {
        try {
            deleteUserLoading.value = true
            await request<null>(`/api/auth/users/${user_id}` , {
                method : "DELETE"
            } , true)

            showToast("删除用户成功" , false)
            users.value = users.value.filter(item => item.id != user_id)
            deleteUserDialog.value?.close()
        } catch (error) {
            const msg : string = error instanceof Error ? error.message : "未知错误"
            showToast(msg , true)
            console.log(msg)
        } finally {
            deleteUserLoading.value = false
        }
    }

    const deleteUserDialog = useTemplateRef<HTMLDialogElement>("deleteUserDialog")
    const userToBeDeletedID = ref<number>(0)
    const userToBeDeleted = computed(() => {
        const user = users.value.find(item => item.id == userToBeDeletedID.value)
        if (user)
            return user
        return null
    })
    function openDeleteUserDialog(user_id : number) {
        userToBeDeletedID.value = user_id
        deleteUserDialog.value?.showModal()
    }
    function closeDeleteUserDialog() {
        deleteUserDialog.value?.close()
    }

</script>

<template>
    <div class="page-heading">
        <h1>用户管理</h1>
        <BackButton />
    </div>
    <p class="page-state" v-if="usersLoading">加载中</p>
    <p class="page-state page-error" v-else-if="err != ''">{{ err }}</p>
    <p class="page-state" v-else-if="users.length === 0">暂无用户</p>
    <ol v-else>
        <li v-for="user in users" :key="user.id">
            <p>用户编号：{{ user.id }}</p>
            <p>用户名字：{{ user.username }}</p>
            <div class="status-controls">
                <p>用户身份：</p>
                <button
                    :class="{ 'status-selected': user.is_admin }"
                    @click="changeAdminStatus(user.id , true)"
                    :disabled="user.is_admin || currentUser?.id == user.id || changeAdminStatusLoading"
                >管理员</button>
                <button
                    :class="{ 'status-selected': !user.is_admin }"
                    @click="changeAdminStatus(user.id , false)"
                    :disabled="!user.is_admin || currentUser?.id == user.id || changeAdminStatusLoading"
                >非管理员</button>
            </div>
            <p>用户创建时间：{{ user.created_at }}</p>
            <button class="danger"
                :disabled="user.id == currentUser?.id"
                @click="openDeleteUserDialog(user.id)"
            >删除用户</button>
        </li>
    </ol>

    <dialog ref="deleteUserDialog">
        <div v-if="userToBeDeleted">
            <h2>是否确认删除用户</h2>
            <p>用户编号：{{ userToBeDeleted.id }}</p>
            <p>用户名字：{{ userToBeDeleted.username }}</p>
            <p>用户身份：{{ userToBeDeleted.is_admin ? "管理员" : "非管理员" }}</p>
            <p>用户创建时间：{{ userToBeDeleted.created_at }}</p>

            <button class="danger" @click="deleteUser(userToBeDeleted.id)" :disabled="deleteUserLoading">确认</button>
            <button @click="closeDeleteUserDialog()">取消</button>
        </div>
    </dialog>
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
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
    }

    ol {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr));
        gap: 1rem;
        margin: 1rem 0 0;
        padding: 0;
        list-style: none;
    }
    li {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        min-width: 0;
        padding: clamp(1rem, 3vw, 1.5rem);
    }
    .page-state {
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        padding: 1rem 1.25rem;
        color: var(--muted);
    }
    .page-error {
        color: #a22235;
    }
    dialog {
        box-sizing: border-box;
        width: min(28rem, calc(100% - 2rem));
        padding: clamp(1rem, 4vw, 1.65rem);
        background: #fff;
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 6px 22px #183b5b0a;
        color: var(--ink);
        overflow-wrap: anywhere;
    }
    dialog::backdrop {
        background: #13243b88;
    }
    dialog p {
        margin: 0 0 .85rem;
    }
    dialog button {
        margin: .45rem .35rem 0 0;
    }
    button {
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
    }
    button:hover:not(:disabled) {
        background: #edf5ff;
    }
    button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }
    button.danger {
        color: #a22235;
        background: #fff2f3;
        border-color: #efc3ca;
    }
    button.danger:hover:not(:disabled) {
        background: #ffe4e8;
    }
    li p {
        margin: .35rem 0;
    }
    .status-controls > button {
        margin: 0 .35rem .25rem 0;
    }
    .status-controls > .status-selected {
        background: #dbeafe;
        color: #174b87;
        border-color: #93b5de;
        opacity: 1;
        cursor: default;
    }
    li > button {
        margin-top: .65rem;
    }
    dialog h2 {
        margin: 0 0 .85rem;
        font-size: 1.25rem;
    }
</style>
