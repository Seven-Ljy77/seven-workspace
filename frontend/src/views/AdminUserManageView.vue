<script setup lang="ts">
    import { onMounted , ref, useTemplateRef } from 'vue';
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
    async function changeAdminStatus(index : number , status : boolean) { // status  True : 修改为管理员  False : 修改为非管理员
        try {
            changeAdminStatusLoading.value = true
            await request<null>(`/api/auth/users/${users.value[index].id}` , {
                method : "PATCH",
                headers : {
                    "content-type" : "application/json"
                },
                body : JSON.stringify({
                    "is_admin" : status
                })
            } , true)
            showToast("修改成功" , false)
            users.value[index].is_admin = status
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
    const userToBeDeletedIndex = ref<number>(0)
    function openDeleteUserDialog(index : number) {
        userToBeDeletedIndex.value = index
        deleteUserDialog.value?.showModal()
    }
    function closeDeleteUserDialog() {
        deleteUserDialog.value?.close()
    }

</script>

<template>
    <p v-if="usersLoading">加载中</p>
    <p v-else-if="err != ''">{{ err }}</p>
    <ol v-else>
        <li v-for="(user, index) in users">
            <p>用户编号：{{ user.id }}</p>
            <p>用户名字：{{ user.username }}</p>
            <div>
                <p>用户身份：</p>
                <button
                    @click="changeAdminStatus(index , true)"
                    :disabled="users[index].is_admin || currentUser?.id == user.id || changeAdminStatusLoading"
                >管理员</button>
                <button
                    @click="changeAdminStatus(index , false)"
                    :disabled="!users[index].is_admin || currentUser?.id == user.id || changeAdminStatusLoading"
                >非管理员</button>
            </div>
            <p>用户创建时间：{{ user.created_at }}</p>
            <button
                :disabled="users[index].id == currentUser?.id"
                @click="openDeleteUserDialog(index)"
            >删除用户</button>
        </li>
    </ol>

    <dialog ref="deleteUserDialog">
        <div v-if="users[userToBeDeletedIndex]">
            <h2>是否确认删除用户</h2>
            <p>用户编号：{{ users[userToBeDeletedIndex].id }}</p>
            <p>用户名字：{{ users[userToBeDeletedIndex].username }}</p>
            <p>用户身份：{{ users[userToBeDeletedIndex].is_admin ? "管理员" : "非管理员" }}</p>
            <p>用户创建时间：{{ users[userToBeDeletedIndex].created_at }}</p>

            <button @click="deleteUser(users[userToBeDeletedIndex].id)" :disabled="deleteUserLoading">确认</button>
            <button @click="closeDeleteUserDialog()">取消</button>
        </div>
    </dialog>
</template>