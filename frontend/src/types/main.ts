export type Token = {
    access_token : string,
    refresh_token : string,
    token_type : string
}

export type User = {
    id : number,
    username : string,
    is_admin : boolean,
    created_at : string
}