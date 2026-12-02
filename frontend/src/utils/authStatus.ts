import  { type User } from "../types/main";
import { ref } from "vue";

const currentUser = ref<User | null>(null) 

export default currentUser

export function clearAuth() {
    localStorage.removeItem("User")
    localStorage.removeItem("token_type")
    localStorage.removeItem("access_token")
    localStorage.removeItem("refresh_token")
    currentUser.value = null
}