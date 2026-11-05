const server_url = "http://127.0.0.1:8000"

type ErrorResponse = {
    detail : string
}

export async function request<T>(path : string , options : RequestInit = {} , auth : boolean = false) : Promise<T> {
    const response = await fetch(server_url + path , options)
    
    if (!response.ok) {
        const data : ErrorResponse = await response.json()
        throw new Error(`${response.status} : ${data.detail}`)
    }
    const data : T = await response.json()
    return data
}