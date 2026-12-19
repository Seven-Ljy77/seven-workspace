// 背景音乐歌单
// 加歌 : 把 mp3 和封面图放进 public/music/ , 再在下面的数组里加一项

export type Track = {
    title : string,
    artist : string,
    src : string,
    cover : string
}

export const playlist : Track[] = [
    {
        title : "ふたつの影 (两道身影)",
        artist : "春風まゆき",
        src : "/music/futatsu-no-kage.mp3",
        cover : "/music/futatsu-no-kage.jpg"
    },
    {
        title : "恋ひ恋う縁 (Piano Version)",
        artist : "Famishin",
        src : "/music/koi-kou-enishi-piano.mp3",
        cover : "/music/koi-kou-enishi-piano.jpg"
    },
    {
        title : "春日影 (MyGO!!!!! ver.)",
        artist : "MyGO!!!!!",
        src : "/music/haruhikage.mp3",
        cover : "/music/haruhikage.jpg"
    }
]
