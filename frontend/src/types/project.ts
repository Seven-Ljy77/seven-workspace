export type PublicProject = {
    id : number,
    title : string,
    summary : string,
    is_completed : boolean,
    project_techtags : string[],
    created_at : string,
    updated_at : string
}

export type PublicDetailedProject = {
    id : number,
    title : string,
    summary : string,
    description : string | null,
    source_url : string | null,
    demo_url : string | null,
    is_completed : boolean,
    progress_note : string | null,
    created_at : string,
    updated_at : string,
    project_techtags : string[],
    pictures : ProjectPicture[]
}

export type PrivateProject = {
    id : number,
    title : string,
    summary : string,
    is_completed : boolean,
    is_public : boolean,
    project_techtags : string[],
    created_at : string,
    updated_at : string
}

export type PrivateDetailedProject = {
    id : number,
    title : string,
    summary : string,
    description : string | null,
    source_url : string | null,
    demo_url : string | null,
    is_completed : boolean,
    progress_note : string | null,
    created_at : string,
    updated_at : string,
    is_public : boolean,
    project_techtags : string[],
    pictures : ProjectPicture[]
}

export type ProjectPicture = {
    id : number ,
    is_cover : boolean
}

export type TechTag = {
    id : number,
    name : string
}