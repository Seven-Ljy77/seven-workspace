import { request } from "../api/api";
import { type User } from "../types/main";

export async function me() {
    try {
        const data : User = await request<User>("/api/auth/users/me" , {} , true)
        localStorage.setItem("User" , JSON.stringify(data))
    } catch (error) {
        throw new Error("获取当前用户失败")
    }
}