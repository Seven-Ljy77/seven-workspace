from markdown_it import MarkdownIt

md = MarkdownIt("commonmark", {"html": False})

def extract_images_from_md(content: str) -> list[dict[str, str]]:
    """
    输入 markdown 文本 , 提取其中的 ![]() 格式 , 返回格式如下
    [
        {"alt" : "替换文本" , "link" : "链接"},
        {"alt" : "替换文本" , "link" : "链接"},
        ...
    ]
    """
    images = []

    for block in md.parse(content):
        if block.type != "inline":
            continue

        for token in block.children or []:
            if token.type == "image":
                images.append({
                    "alt": token.content,
                    "link": token.attrGet("src") or "",
                })

    return images