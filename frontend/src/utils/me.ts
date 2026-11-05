import { request } from "../api/api";
import { type User } from "../types/main";
import currentUser from "./authStatus";

// me 函数与 login 绑定，每次登录都会请求一次 me 用于获取当前用户身份
export async function me() {
    try {
        const data : User = await request<User>("/api/auth/users/me" , {} , true)
        localStorage.setItem("User" , JSON.stringify(data))
        currentUser.value = data
    } catch (error) {
        throw new Error("获取当前用户失败")
    }
}