export type NotePayload = {
    title : string,
    content : string,
    is_public : boolean
}

export type PublicNote = {
    id : number,
    title : string,
    created_at : string,
    updated_at : string
}

export type PublicDetailedNote = {
    id : number,
    title : string,
    content : string,
    created_at : string,
    updated_at : string
}

export type PrivateNote = {
    id : number,
    title : string,
    is_public : boolean,
    created_at : string,
    updated_at : string
}

export type PrivateDetailedNote = {
    id : number,
    title : string,
    content : string,
    is_public : boolean,
    created_at : string,
    updated_at : string
}

export type NotePictureInfo = {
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