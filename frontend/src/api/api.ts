export const server_url = "http://127.0.0.1:8000"

type ErrorResponse = {
    detail : string
}

export async function request<T>(path : string , options : RequestInit = {} , auth : boolean = false) : Promise<T> {
    const headers = new Headers(options.headers)

    if (auth) {
        const accessToken = localStorage.getItem('access_token')
        if (!accessToken)
            throw new Error('请先登录')

        headers.set('Authorization', `Bearer ${accessToken}`)
    }

    const response = await fetch(server_url + path, { ...options, headers })
    
    if (!response.ok) {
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

    const data : T = await response.json()
    return data
}