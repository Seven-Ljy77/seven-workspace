import router from "../routers/main"
import { clearAuth } from "../utils/authStatus"

// export const server_url = ""
export const server_url : string = import.meta.env.VITE_SERVER_URL ?? ""

type ErrorResponse = {
    detail : string
}

export async function request<T>(
        path : string ,
        options : RequestInit = {} ,
        auth : boolean = false ,
        responseType: "json" | "blob" = "json"
    ) : Promise<T> {
        
    const headers = new Headers(options.headers)

    if (auth) {
        const accessToken = localStorage.getItem('access_token')
        const tokenType = localStorage.getItem('token_type')
        if (!accessToken || !tokenType) {
            clearAuth()
            await router.push("/")
            throw new Error("登录状态失效，请先登录")
        }

        headers.set('Authorization', `${tokenType} ${accessToken}`)
    }

    const response = await fetch(server_url + path, { ...options, headers })
    
    if (!response.ok) {
        // 只要后端返回 401 就 refresh + 递归请求
        if (response.status == 401 && auth == true) {
            await refresh()
            return request<T>(path , options , auth , responseType)
        }

        if (response.status == 500) 
            throw new Error("服务器内部错误")

        let msg : string = `HTTP ${response.status}`
        try {
            const data : ErrorResponse = await response.json()
            if (!data.detail || !(data.detail.length > 0))
                throw new Error()
            msg += ` : ${data.detail}`
        } catch (error) {
            // HTTP 请求成功但 json 解析失败
        }
        throw new Error(msg)
    }

    // 处理 204
    // 这里很傻逼，如果直接 return null 会被 tsc 因为 Promise<T> 而报错，因此必须强行指定返回 T 类型的 null
    if(response.status == 204)
        return null as T

    if (responseType === "blob")
        return await response.blob() as T

    const data : T = await response.json()
    return data
}

type RefreshResponseToken = {
    "access_token" : string,
    "token_type" : string
}

async function refresh() {
    const refresh_token = localStorage.getItem("refresh_token")
    
    if (!refresh_token) {
        clearAuth()
        await router.push("/")
        throw new Error("登录状态失效，请先登录")
    }

    try {
        const data : RefreshResponseToken = await request<RefreshResponseToken>("/api/auth/refresh" , {
            method : "POST",
            headers : {
                "content-type" : "application/json"
            } , 
            body : JSON.stringify({
                "refresh_token": refresh_token
            })
        })
        localStorage.setItem("access_token" , data.access_token)
        localStorage.setItem("token_type" , data.token_type)
        return true
    } catch (error) {
        clearAuth()
        await router.push("/")

        throw new Error('登录状态失效，请先登录')
    }
}
