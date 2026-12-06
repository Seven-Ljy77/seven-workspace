# Init Module Description

本模块用于初始化开发数据库

初始化过程如下：

1. 清空除 `alembic_version` 外的所有表

2. 导入种子数据

其中，种子数据包含以下内容：

- 初始管理员数据：
    ```
    {
        "username" : "admin",
        "password" : "111",
        "is_admin" : True
    }
    ```
- `18` 个初始 `TechTag`
- `1` 个初始 `Project`
- `3` 个初始项目的标签关联
- `1` 个初始 `note`，其中包含 `3` 个 `![]()`