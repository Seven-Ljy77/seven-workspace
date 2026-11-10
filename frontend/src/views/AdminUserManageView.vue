<script setup lang="ts">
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
    <p v-if="usersLoading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <p v-else-if="users.length === 0">暂无用户</p>
    <ol v-else>
        <li v-for="user in users" :key="user.id">
            <p>用户编号：{{ user.id }}</p>
            <p>用户名字：{{ user.username }}</p>
            <div>
                <p>用户身份：</p>
                <button
                    @click="changeAdminStatus(user.id , true)"
                    :disabled="user.is_admin || currentUser?.id == user.id || changeAdminStatusLoading"
                >管理员</button>
                <button
                    @click="changeAdminStatus(user.id , false)"
                    :disabled="!user.is_admin || currentUser?.id == user.id || changeAdminStatusLoading"
                >非管理员</button>
            </div>
            <p>用户创建时间：{{ user.created_at }}</p>
            <button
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

            <button @click="deleteUser(userToBeDeleted.id)" :disabled="deleteUserLoading">确认</button>
            <button @click="closeDeleteUserDialog()">取消</button>
        </div>
    </dialog>
</template>