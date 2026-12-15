<!--
这个组件有两个 props : content , auth
content 传入原始 markdown 文本 , 未经解析过的 , 在组件内部会通过 renderMarkdown 进行解析
auth 表示是否需要携带 Token 预取每个 img 图片链接
如果 auth = True , 会对解析后的 markdown 中的每个本站图片接口的 <img> 携带 Token 进行预取，并创建 Blob 临时链接，然后通过替换正文中的原链接实现图片渲染
如果 auth = False , 对解析后的 markdown 中的每个本站图片接口的 <img> , 会将其的 src 链接拼接为 服务器地址 + 请求路径
因为后端在上传图片时，替换的图片接口路径都是不含服务器地址的，而浏览器自动请求 src 时不会像 request 一样自动拼接服务器地址
-->


<script setup lang="ts">
    import { watch, onUnmounted , ref , computed } from 'vue';
    import { server_url } from '../../api/api';
    import { request } from '../../api/api';
    // import { showToast } from '../../utils/toastTrigger';
    import { renderMarkdown } from '../../utils/markdown';

    const props = defineProps<{
        content: string
        auth: boolean
    }>()

    const RenderedContent = computed(() => {
        return renderMarkdown(props.content ?? "")
    })

    let previewBlobURLs : string[] = []

    onUnmounted(() => {
        for (const blobUrl of previewBlobURLs)
            URL.revokeObjectURL(blobUrl)

        previewBlobURLs = []
    })

    // 这是最终的 markdown 预览 html 文本 , 是 RenderedContent 经过图片预取后得到的
    const preview_html = ref<string>("")

    // watch 的第二个函数 , 可以默认接受两个参数 : 新值和旧值
    // 因此只写一个 html 参数表示接受 RenderedContent 变化后的新值
    watch(
        [RenderedContent, () => props.auth],
        async ([html , auth]) => {

            for (const blobUrl of previewBlobURLs)
                URL.revokeObjectURL(blobUrl)

            previewBlobURLs = []

            const dom = new DOMParser().parseFromString(html , "text/html") // 将 html 字符串转化为 dom 对象
            const images = dom.querySelectorAll("img")                      // 筛选 <img> 标签

            // 对每个 <img> 标签 , 判断如果是本站接口就执行预取生成 blob
            for (const image of images) {
                const src = image.getAttribute("src")
                if (!src)
                    continue
                
                try {
                    const backendUrl = new URL(server_url || "/", window.location.origin)
                    const url = new URL(src, backendUrl)

                    const isBackend = url.origin === backendUrl.origin
                    const isPictureApi =
                        /^\/api\/essay\/\d+\/picture\/\d+$/.test(url.pathname)

                    if (isBackend && isPictureApi){ // 是本站图片接口
                        if (auth) {
                            const blob = await request<Blob>(
                                url.pathname,
                                {},
                                true,
                                "blob"
                            )

                            const blobUrl = URL.createObjectURL(blob)
                            image.setAttribute("src", blobUrl)
                            previewBlobURLs.push(blobUrl)
                        } else {
                            image.setAttribute("src" , url.href)
                        }
                    }
                } catch (error) {
                    const msg = error instanceof Error ? error.message : "未知错误"
                    // 移除是因为删除图片接口在删除磁盘文件和数据库条目后，不会更改正文内链接内容
                    // 因此只要删除过图片，就会在之后每次进入配置页面时弹 404
                    // 暂时禁用
                    // showToast(msg , true)
                    console.log(msg)
                }
            }

            preview_html.value = dom.body.innerHTML // 将 dom 对象再转化为 html 字符串存入预览
        },
        { immediate : true }
    )
</script>

<template>
    <div
        class="markdown-body"
        v-html="preview_html"
    ></div>
</template>

<style lang="css" scoped>
    /*
     * markdown 渲染结果是 v-html 插入的 , 里面的元素没有 scoped 属性 ,
     * 所以所有子元素选择器都必须用 :deep() 包起来
     * 本组件只负责正文排版 , 外框 ( 卡片 , 边框 , 高度 ) 由使用它的页面决定
     */
    .markdown-body {
        min-width: 0;
        color: var(--ink);
        font-size: 1.0625rem;
        line-height: 1.9;
        overflow-wrap: anywhere;
    }
    .markdown-body > :deep(:first-child) {
        margin-top: 0;
    }
    .markdown-body > :deep(:last-child) {
        margin-bottom: 0;
    }

    /* 标题 */
    .markdown-body :deep(h1),
    .markdown-body :deep(h2),
    .markdown-body :deep(h3),
    .markdown-body :deep(h4),
    .markdown-body :deep(h5),
    .markdown-body :deep(h6) {
        margin: 1.8em 0 .7em;
        color: var(--ink);
        font-weight: 750;
        line-height: 1.35;
        letter-spacing: -.01em;
    }
    .markdown-body :deep(h1) {
        padding-bottom: .35em;
        border-bottom: 1px solid var(--line);
        font-size: 1.85rem;
    }
    .markdown-body :deep(h2) {
        padding-bottom: .3em;
        border-bottom: 1px solid var(--line);
        font-size: 1.5rem;
    }
    .markdown-body :deep(h3) {
        font-size: 1.25rem;
    }
    .markdown-body :deep(h4) {
        font-size: 1.1rem;
    }
    .markdown-body :deep(h5),
    .markdown-body :deep(h6) {
        color: var(--muted);
        font-size: 1rem;
    }

    /* 段落 , 列表 */
    .markdown-body :deep(p) {
        margin: 0 0 1em;
    }
    .markdown-body :deep(ul),
    .markdown-body :deep(ol) {
        margin: 0 0 1em;
        padding-left: 1.6em;
    }
    .markdown-body :deep(li) {
        margin: .25em 0;
    }
    .markdown-body :deep(li > ul),
    .markdown-body :deep(li > ol) {
        margin: .25em 0;
    }
    .markdown-body :deep(li::marker) {
        color: var(--accent);
    }

    /* 链接 */
    .markdown-body :deep(a) {
        color: var(--accent);
        text-underline-offset: .18em;
    }
    .markdown-body :deep(a:hover) {
        color: var(--ink);
    }

    /* 行内代码 */
    .markdown-body :deep(code) {
        padding: .15em .4em;
        border-radius: 5px;
        background: var(--soft);
        color: var(--selected-ink);
        font-family: Consolas, "SFMono-Regular", "Cascadia Mono", monospace;
        font-size: .88em;
    }

    /* 代码块：深色背景 , 过长的行在块内部横向滚动 , 不撑宽页面 */
    .markdown-body :deep(pre) {
        box-sizing: border-box;
        max-width: 100%;
        margin: 0 0 1.2em;
        padding: 1rem 1.15rem;
        overflow-x: auto;
        border-radius: 12px;
        background: var(--code-bg);
        color: var(--code-ink);
        line-height: 1.65;
    }
    .markdown-body :deep(pre code) {
        padding: 0;
        border-radius: 0;
        background: none;
        color: inherit;
        font-size: .9rem;
        overflow-wrap: normal;
        white-space: pre;
    }

    /* 引用 */
    .markdown-body :deep(blockquote) {
        margin: 0 0 1.1em;
        padding: .6em 1.1em;
        border-left: 4px solid #498aca;
        border-radius: 0 8px 8px 0;
        background: var(--soft);
        color: var(--muted);
    }
    .markdown-body :deep(blockquote > :last-child) {
        margin-bottom: 0;
    }

    /* 分割线 */
    .markdown-body :deep(hr) {
        margin: 2em 0;
        border: 0;
        border-top: 1px solid var(--line);
    }

    /* 表格 : 过宽时在自身内部滚动 */
    .markdown-body :deep(table) {
        display: block;
        max-width: 100%;
        margin: 0 0 1.2em;
        overflow-x: auto;
        border-collapse: collapse;
        font-size: .95rem;
    }
    .markdown-body :deep(th),
    .markdown-body :deep(td) {
        padding: .55em .9em;
        border: 1px solid var(--line);
    }
    .markdown-body :deep(th) {
        background: var(--soft);
        font-weight: 700;
        text-align: left;
    }
    .markdown-body :deep(tbody tr:nth-child(even)) {
        background: var(--soft);
    }

    /* 图片 */
    .markdown-body :deep(img) {
        display: block;
        max-width: 100%;
        height: auto;
        margin: 1.2em 0;
        border-radius: 8px;
    }
</style>