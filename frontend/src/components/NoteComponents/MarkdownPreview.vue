<!--
这个组件有两个 props : content , auth
content 传入原始 markdown 文本 , 未经解析过的 , 在组件内部会通过 renderMarkdown 进行解析
auth 表示是否需要携带 Token 预取每个 img 图片链接
如果 auth = True , 会对解析后的 markdown 中的每个本站图片接口的 <img> 携带 Token 进行预取，并创建 Blob 临时链接，然后通过替换正文中的原链接实现图片渲染
如果 auth = False , 对解析后的 markdown 中的每个本站图片接口的 <img> , 会将其的 src 链接拼接为 服务器地址 + 请求路径
因为后端在上传图片时，替换的图片接口路径都是不含服务器地址的，而浏览器自动请求 src 时不会像 request 一样自动拼接服务器地址
-->


<script setup lang="ts">
    import { defineProps, watch, onUnmounted , ref , computed } from 'vue';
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
                    const backendUrl = new URL(server_url)
                    const url = new URL(src, backendUrl)

                    const isBackend = url.origin === backendUrl.origin
                    const isPictureApi =
                        /^\/api\/note\/\d+\/picture\/\d+$/.test(url.pathname)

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

</style>