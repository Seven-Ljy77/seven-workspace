import { ref } from "vue"

type ToastInfo = {
    valid: boolean
    toast: string
    errorMessage: boolean
}

export const toastInfo = ref<ToastInfo>({
    valid: false,
    toast: "",
    errorMessage: false,
})

let hideTimer: ReturnType<typeof setTimeout> | undefined

export function showToast(toast : string , errorMessage : boolean) {
    toastInfo.value.valid = true
    toastInfo.value.toast = toast
    toastInfo.value.errorMessage = errorMessage

    clearTimeout(hideTimer)
    hideTimer = setTimeout(() => {
        toastInfo.value.valid = false
    }, 2000)
}