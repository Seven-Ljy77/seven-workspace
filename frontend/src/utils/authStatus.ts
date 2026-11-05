import  { type User } from "../types/main";
import { ref } from "vue";

const currentUser = ref<User | null>(null) 

export default currentUser