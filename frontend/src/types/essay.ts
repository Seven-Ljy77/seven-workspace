export type EssayPayload = {
    title : string,
    content : string,
    is_public : boolean
}

export type PublicEssay = {
    id : number,
    title : string,
    created_at : string,
    updated_at : string
}

export type PublicDetailedEssay = {
    id : number,
    title : string,
    content : string,
    created_at : string,
    updated_at : string
}

export type PrivateEssay = {
    id : number,
    title : string,
    is_public : boolean,
    created_at : string,
    updated_at : string
}

export type PrivateDetailedEssay = {
    id : number,
    title : string,
    content : string,
    is_public : boolean,
    created_at : string,
    updated_at : string
}

export type EssayPictureInfo = {
    id : number,
    title : string,
    content : string,
    links : {
        alt : string,
        link : string,
        status : "PendingUpload" | "External" | "Configured",
        picture_id : number | null
    }[]
}