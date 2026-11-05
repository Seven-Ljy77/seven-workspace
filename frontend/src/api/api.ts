export const server_url = "http://127.0.0.1:8000"

type ErrorResponse = {
    detail : string
}

// RequestInit 的写法使在传 request 参数时像传 fetch 参数一样
export async function request<T>(path : string , options : RequestInit = {} , auth : boolean = false) : Promise<T> {
    if (auth)
        console.log("auth");

    const response = await fetch(server_url + path , options)
    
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
    const data : T = await response.json()
    return data
}