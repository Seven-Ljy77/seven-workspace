// 将后端返回的 ISO 时间字符串 ( 如 2026-12-08T15:32:30.773276+08:00 ) 格式化为 "2026-12-08 15:32:30"
// 按浏览器所在时区显示 ; 传入空值或无法解析的字符串时 , 返回原值 ( 空值返回空字符串 )
export function formatDateTime(value: string | null | undefined): string {
    if (!value)
        return ""

    const date = new Date(value)
    if (Number.isNaN(date.getTime()))
        return value

    const pad = (n: number) => String(n).padStart(2, "0")

    return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} `
        + `${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`
}

// 杂谈标题为空时使用的默认标题 : 当天日期 , 如 2026-12-08
export function todayTitle(): string {
    return formatDateTime(new Date().toISOString()).slice(0, 10)
}
