<script setup lang="ts">
    import BackButton from "../components/BackButton.vue";
    import { computed, onMounted , ref, useTemplateRef } from 'vue';
    import { type User } from '../types/main';
    import { request } from '../api/api';
    import { showToast } from '../utils/toastTrigger';
    import currentUser from '../utils/authStatus';
    import { formatDateTime } from '../utils/formatTime';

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
    <ol class="user-list" v-else>
        <li class="user-card" v-for="user in users" :key="user.id">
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
            <p>用户创建时间：{{ formatDateTime(user.created_at) }}</p>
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
            <p>用户创建时间：{{ formatDateTime(userToBeDeleted.created_at) }}</p>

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
        border-left: .25rem solid var(--accent);
        padding-left: .75rem;
        min-width: 0;
        margin: 0;
        overflow-wrap: anywhere;
        font-size: clamp(1.65rem, 4vw, 2.3rem);
        line-height: 1.2;
        letter-spacing: -.025em;
    }

    .page-state {
        margin: 0;
        padding: 1.5rem 1.25rem;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        color: var(--muted);
        text-align: center;
    }
    .page-error {
        border-color: var(--danger-line);
        color: var(--danger);
    }

    .user-list {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(min(100%, 19rem), 1fr));
        gap: 1rem;
        margin: 0;
        padding: 0;
        list-style: none;
    }
    .user-card {
        min-width: 0;
        padding: 1.25rem;
        overflow-wrap: anywhere;
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: var(--shadow);
    }
    .user-card p {
        margin: .35rem 0;
    }
    .status-controls {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
    }
    .status-controls > p {
        margin-right: .5rem;
    }

    .status-controls > button,
    .user-card > button {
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
    .status-controls > button:hover:not(:disabled),
    .user-card > button:hover:not(:disabled) {
        background: var(--hover);
    }
    .status-controls > button:focus-visible,
    .user-card > button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    .status-controls > button:disabled,
    .user-card > button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    .status-controls > button {
        border-radius: 0;
    }
    .status-controls > button:first-of-type {
        border-radius: 8px 0 0 8px;
    }
    .status-controls > button:last-of-type {
        border-radius: 0 8px 8px 0;
        border-left: 0;
    }
    .status-controls > button.status-selected {
        background: var(--selected);
        color: var(--selected-ink);
        opacity: 1;
        cursor: default;
    }
    .user-card > button {
        margin-top: .75rem;
    }

    .user-card > button.danger {
        background: var(--danger-bg);
        border-color: var(--danger-line);
        color: var(--danger);
    }
    .user-card > button.danger:hover:not(:disabled) {
        background: var(--danger-hover);
    }

    /* 确认框 */
    dialog {
        box-sizing: border-box;
        width: min(28rem, calc(100% - 2rem));
        padding: clamp(1rem, 4vw, 1.65rem);
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 16px;
        box-shadow: 0 12px 40px #0006;
        color: var(--ink);
        overflow-wrap: anywhere;
    }
    dialog::backdrop {
        background: #01040ac9;
        backdrop-filter: blur(5px);
    }
    dialog h2 {
        margin: 0 0 .85rem;
        font-size: 1.15rem;
    }
    dialog p {
        margin: 0 0 .85rem;
    }

    dialog button {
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
    dialog button:hover:not(:disabled) {
        background: var(--hover);
    }
    dialog button:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 3px;
    }
    dialog button:disabled {
        cursor: not-allowed;
        opacity: .62;
    }

    dialog button {
        margin: .45rem .5rem 0 0;
    }

    dialog button.danger {
        background: var(--danger-bg);
        border-color: var(--danger-line);
        color: var(--danger);
    }
    dialog button.danger:hover:not(:disabled) {
        background: var(--danger-hover);
    }
</style>
