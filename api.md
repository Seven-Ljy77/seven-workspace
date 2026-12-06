# API 

## note 部分

除公开列表、公开详情和公开笔记图片读取外，以下管理接口均要求管理员 Bearer Token。创建笔记必须显式传入 `is_public`，支持直接创建公开或非公开笔记；修改请求暂不携带并发检查时间。

本文描述接口约定，不代表已通过运行测试或部署验收。当前不提供未引用图片查询接口。

### 创建新 note
```
POST /api/note 204

header : 
{
    "Authorization" : "Bearer <access token>"
}
body : 
{
    "title" : str,
    "content" : str,
    "is_public" : bool
}
```

### 修改 note
```
PUT /api/note/{note_id} 204

header : 
{
    "Authorization" : "Bearer <access token>"
}
body : 
{
    "title" : str,
    "content" : str,
    "is_public" : bool
}
```

### 删除 note
```
DELETE /api/note/{note_id} 204

header : 
{
    "Authorization" : "Bearer <access token>"
}
```

删除笔记时，应先取得全部所属图片路径，提交笔记及图片记录的数据库删除后，再逐个清理磁盘文件，包括正文已不再引用的图片。

### 获取公开笔记列表
```
GET /api/note 200

Response:
body : 
[
    {
        "id" : int,
        "title" : str,
        "created_at" : str,
        "updated_at" : str
    },
    {},
    ...
]
```

### 获取公开笔记详情
```
GET /api/note/{note_id} 200

Response : 
body : 
{
    "id" : int,
    "title" : str,
    "content" : str,
    "created_at" : str,
    "updated_at" : str
}
```

### 获取全部笔记列表
```
GET /api/note/private 200
Request :
header : 
{
    "Authorization" : "Bearer <access token>"
}

Response :
body : 
[
    {
        "id" : int,
        "title" : str,
        "is_public" : bool,
        "created_at" : str,
        "updated_at" : str
    },
    {},
    ...
]
```

### 获取全部笔记详情
```
GET /api/note/private/{note_id} 200
Request :
header : 
{
    "Authorization" : "Bearer <access token>"
}

Response : 
body : 
{
    "id" : int,
    "title" : str,
    "content" : str,
    "is_public" : bool,
    "created_at" : str,
    "updated_at" : str
}
```



### (进入配置图片界面时) 获取 note 中图片链接信息
```
GET /api/note/{note_id}/picture 200

header : 
{
    "Authorization" : "Bearer <access token>"
}

Response : 
body : 
{
    "id" : int,
    "title" : str,
    "content" : str,
    "links" : [
        {
            "alt" : str,
            "link" : str,
            "status" : status (Configured , External , PendingUpload),

            "picture_id" : null 或 int
            // 每个条目都有此字段：Configured 时为当前笔记所属图片 ID，其他状态为 null
            // Configured 时 link 即图片接口地址，可用于预览
            // 删除图片时使用 picture_id 构造请求路径
        },
        {...},
        ...
    ]
}
```

### 配置图片（新增和替换都在这里）
```
POST /api/note/{note_id}/picture 204

header :
{
    "Authorization" : "Bearer <access token>",
    "Content-Type" : "multipart/form-data"
}
body : 
{
    "link" : ".../.../.../...", // 这个字段与上个接口中的 link 字段相同
    "picture" : <file>
}
```
每个真实图片引用都提供上传按钮，状态不限制上传：外部链接、待上传引用和已配置图片均可上传覆盖。

- 表单字段为 `link` 和 `picture`；浏览器用 `FormData` 提交，不手动设置 Content-Type，交由浏览器生成包含 boundary 的请求头。
- 图片上限为 10 MiB，允许 JPEG、PNG、WebP，依据文件内容校验格式；服务器生成唯一文件名。
- 每次上传新建图片记录并生成新 ID、接口地址，按当前简化方案使用字符串 `in` 验证及全文 `replace()` 替换原 link；调用方保证该字符串只出现在需要替换的位置。
- 若原地址对应当前笔记的旧图片记录，新增图片、修改正文、删除旧记录在同一数据库事务中提交；失败回滚并清理新文件。
- 提交成功后清理旧文件；清理失败不能撤销已提交的新内容，也不能删除新文件。用户上传前，外部图片保留原引用。
- 上传成功后页面 reload，重新获取正文、状态和预览。


### 删除当前笔记的某一磁盘图片
```
DELETE /api/note/{note_id}/picture/{picture_id} 204
Request :
header : 
{
    "Authorization" : "Bearer <access token>"
}
```


此删除接口只删除当前笔记所属的图片记录及文件，不改写正文；正在引用该图片的正文会留下失效引用，页面需提示管理员。先提交数据库删除，再清理磁盘文件；文件已经不存在时仍允许删除记录。

### 获取图片文件
```
GET /api/note/{note_id}/picture/{picture_id} 200

// 先校验图片归属；公开笔记允许匿名读取，非公开笔记需要管理员 Bearer Token

// 返回二进制
```

图片读取不修改数据库；记录或文件不存在返回 404，响应使用 `Cache-Control: no-store`。
