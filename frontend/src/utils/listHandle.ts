// 用于执行搜索、筛选、排序等操作
export default function listHandle<arrT>(
    arr : arrT[],
    filterFunc : ((item : arrT) => boolean) | null,
    sortFunc : ((a : arrT , b : arrT) => number) | null
) : arrT[] {
    let result = [...arr]
    if (filterFunc)
        result = result.filter(filterFunc)
    if (sortFunc)
        result.sort(sortFunc)

    return result
}