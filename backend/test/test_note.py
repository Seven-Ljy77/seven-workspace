from sqlalchemy import select
from sqlalchemy.orm import Session
from textwrap import dedent
from io import BytesIO
from PIL import Image
from pathlib import Path

from app.models.note_models import Note , NotePic
from app.models.auth_models import User

def admin_login(client , test_engine) :
    payload = {
        "username" : "Alice",
        "password" : "123"
    }
    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 204

    with Session(test_engine) as db :
        user = db.execute(
            select(User).where(User.id == 1)
        ).scalar_one_or_none()

        assert user is not None

        user.is_admin = True
        db.commit()

    response = client.post("/api/auth/login" , json=payload)
    assert response.status_code == 200

    data = response.json()

    return (data["access_token"] , data["refresh_token"])

def test_note_create_correctness(client , test_engine) :
    (access_token , refresh_token) = admin_login(client , test_engine)

    payload = {
        "title" : "# Sqlalchemy",
        "content" : "### Part A \n ### Part B",
        "is_public" : False
    }

    response = client.post("/api/note" , json=payload , headers={
        "Authorization" : f"Bearer {access_token}"
    })
    assert response.status_code == 204

    with Session(test_engine) as db :
        note = db.execute(
            select(Note).where(Note.id == 1)
        ).scalar_one_or_none()

        assert note.is_public == False
        assert note.title == payload["title"]
        assert note.content == payload["content"]
        assert note.created_at and note.updated_at

    response = client.post("/api/note" , json=payload , headers={
        "Authorization" : f"Bearer {access_token}"
    })
    assert response.status_code == 409

def test_note_create_without_admin(client , test_engine) :
    payload = {
        "title" : "# Sqlalchemy",
        "content" : "### Part A \n ### Part B",
        "is_public" : False
    }

    response = client.post("/api/note" , json=payload)
    assert response.status_code == 401

def test_note_modification(client , test_engine) :
    (t , _) = admin_login(client , test_engine)

    payload = {
        "title" : "title1",
        "content" : "content0",
        "is_public" : False
    }

    response = client.post("/api/note" , json=payload , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    payload["content"] = "content1"
    payload["is_public"] = True

    response = client.put("/api/note/1" , json=payload , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    payload = {
        "title" : "title2",
        "content" : "content2",
        "is_public" : False
    }

    response = client.post("/api/note" , json=payload , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    payload["title"] = "title2"
    payload["is_public"] = True

    response = client.put("/api/note/1" , json=payload , headers={
        "Authorization" : f"Bearer {t}"
    })

    assert response.status_code == 409

    response = client.get("/api/note/3")
    assert response.status_code == 404

    payload = {
        "title" : "title1",
        "content" : "AAA",
        "is_public" : False
    }

    response = client.put("/api/note/1" , json=payload)
    assert response.status_code == 401

    response = client.put("/api/note/1" , json=payload , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    response = client.get("/api/note/1")
    assert response.status_code == 404

    response = client.get("/api/note")
    assert response.status_code == 200

def test_note_list_and_detail(client , test_engine) :
    (t , _) = admin_login(client , test_engine)

    payloadA = {
        "title" : "A",
        "content" : "A",
        "is_public" : False
    }

    payloadB = {
        "title" : "B",
        "content" : "B",
        "is_public" : False
    }

    response = client.post("/api/note" , json=payloadA , headers={
        "Authorization" : f"Bearer {t}"
    })

    assert response.status_code == 204

    response = client.post("/api/note" , json=payloadB , headers={
        "Authorization" : f"Bearer {t}"
    })

    assert response.status_code == 204

    response = client.get("/api/note")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 0

    payloadA["is_public"] = True
    response = client.put("/api/note/1" , json=payloadA , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    response = client.get("/api/note")
    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert "content" not in data[0].keys()

    response = client.get("/api/note/1")
    assert response.status_code == 200
    data = response.json()
    assert "content" in data.keys()
    assert "is_public" not in data.keys()

    response = client.get("/api/note/2")
    assert response.status_code == 404
    response = client.get("/api/note/3")
    assert response.status_code == 404

    response = client.get("/api/note/private" , headers= {
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2 and "is_public" in data[1].keys()

    response = client.get("/api/note/private/2" , headers= {
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()
    assert "is_public" in data.keys()

    response = client.get("/api/note/private/3" , headers= {
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 404

    response = client.get("/api/note/private/2")
    assert response.status_code == 401

def test_image_link_detect(client , test_engine) :
    (t , _) = admin_login(client , test_engine)

    """
    这里先测试三种链接：
    1. 公网链接 , 应为 External
    2. 本地路径 , 应为 PendingUpload
    3. api 路径形式 , 但是不存在 notepics 数据库条目 , 应为 PendingUpload

    然后再测试第四种
    4. api 路径形式 , 且存在 notepics 数据库条目，此时不论是否存在对应本地图片文件，都会返回 Configured 并返回 picture_id

    ! 这个 test 不测试图片上传，只测试 info 接口的正确性
    """

    payload = {
        "title" : "title",
        "content": dedent("""\
        ### Image Link
        ![alt text](https://127.0.0.1:1145)
        ![second alt text](../../a.png)
        ![third alt text](/api/note/1/picture/1)
        ```
        ![inline code](/api/note/1/picture/1)
        ```
        """),
        "is_public" : False
    }

    response = client.post("/api/note" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=payload)
    assert response.status_code == 204

    response = client.get("/api/note/1/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    tmp = {
        "id" : 1,
        "title" : payload["title"],
        "content" : payload["content"],
        "links" : [
            {
                "alt" : "alt text",
                "link" : "https://127.0.0.1:1145",
                "status" : "External",
                "picture_id" : None
            },
            {
                "alt" : "second alt text",
                "link" : "../../a.png",    # 实际转义解码方式
                "status" : "PendingUpload",
                "picture_id" : None
            },
            {
                'alt': 'third alt text',
                'link': '/api/note/1/picture/1',
                'status': 'PendingUpload',
                'picture_id': None,
            },
        ]
    }

    assert data == tmp

    # 之前数据库中没有插入 1.png 条目，现在插入后再测试一次，对应 ![]() 应该为 Configured
    with Session(test_engine) as db :
        notepic = NotePic(
            path = "1.png",
            note_id = 1
        )

        db.add(notepic)
        db.commit()

    response = client.get("/api/note/1/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    tmp = {
        "id" : 1,
        "title" : payload["title"],
        "content" : payload["content"],
        "links" : [
            {
                "alt" : "alt text",
                "link" : "https://127.0.0.1:1145",
                "status" : "External",
                "picture_id" : None
            },
            {
                "alt" : "second alt text",
                "link" : "../../a.png",    # 实际转义解码方式
                "status" : "PendingUpload",
                "picture_id" : None
            },
            {
                'alt': 'third alt text',
                'link': '/api/note/1/picture/1',
                'status': 'Configured',
                'picture_id': 1,
            },
        ]
    }

    assert data == tmp

    response = client.get("/api/note/1/picture")
    assert response.status_code == 401

def test_image_upload(client , test_engine , upload_path , tmp_path) :
    """
    测试图片上传，包括
    Part A : 无旧图片，配置新图片
        1. 0 字节图片文件
        2. 超过 10 MB 图片文件
        3. 损坏的文件
        4. 后缀不符的文件
        5. 正常上传图片

    Part B : 存在旧图片，上传后覆盖旧图片
        主要检查上传一个合法图片文件后，数据库条目，服务器 uploads/ 文件是否更新
    """

    pathroot = upload_path("note")

    (t , _) = admin_login(client , test_engine)

    payload = {
        "title" : "title",
        "content" : dedent("""\
        ![alt text](./pic.png)
        """),
        "is_public" : False
    }

    response = client.post("/api/note" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=payload)

    assert response.status_code == 204

    response = client.get("/api/note/1/picture" , headers= {
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    info = response.json()

    assert len(info["links"]) == 1 and info["links"][0]["alt"] == "alt text" and info["links"][0]["status"] == "PendingUpload"

    """
    {
        "id" : 1,
        "title" : "title",
        "content" : "![alt text](./pic.png)",
        "links" : [
            {
                "alt" : "alt text",
                "link" : "./pic.png",
                "status" : "PendingUpload",
                "picture_id" : None
            }
        ]
    }
    """

    # A.1 零字节上传文件
    file_path = tmp_path / "1.jpeg"
    file_path.touch()

    with file_path.open("rb") as file: # rb 二进制只读形式打开文件
        response = client.post(
            "/api/note/1/picture",
            headers={"Authorization": f"Bearer {t}"},
            data={
                "link" : "./pic.png",
                "alt" : "alt text"
            },
            files={
                "picture": ("1.jpeg", file, "image/png"),
            },
        )

        assert response.status_code == 400
        data = response.json()
        assert data["detail"] == "图片不能为空"

    # A.2 超过 10 MB 图片文件
    data = b"t" * 12 * 1024 * 1024     # 12 MB 大小
    file_path.write_bytes(data)

    with file_path.open("rb") as file:
        response = client.post(
            "/api/note/1/picture",
            headers={"Authorization": f"Bearer {t}"},
            data={
                "link" : "./pic.png",
                "alt" : "alt text"
            },
            files={
                "picture": ("1.jpeg", file, "image/png"),
            },
        )

        assert response.status_code == 413
        data = response.json()
        assert data["detail"] == "图片超过大小限制"

    # A.3 损坏的文件
    file_path.unlink(missing_ok = True)
    data = b"t" * 5 * 1024 * 1024     # 5 MB 大小
    file_path.write_bytes(data)

    with file_path.open("rb") as file:
        response = client.post(
            "/api/note/1/picture",
            headers={"Authorization": f"Bearer {t}"},
            data={
                "link" : "./pic.png",
                "alt" : "alt text"
            },
            files={
                "picture": ("1.csv", file, "image/png"),
            },
        )

        assert response.status_code == 400
        data = response.json()
        assert data["detail"] == "图片无法识别或文件已损坏"

    # A.4 后缀不符的文件
    buffer = BytesIO()
    Image.new("RGB", (1, 1)).save(buffer, format="GIF")

    response = client.post(
        "/api/note/1/picture",
        headers={"Authorization": f"Bearer {t}"},
        data={"link": "./pic.png" , "alt" : "alt text"},
        files={"picture": ("test.gif", buffer.getvalue(), "image/gif")},
    )

    assert response.status_code == 415

    # A.5 正常上传图片
    file_path.unlink(missing_ok=True)

    image = Image.new(
        "RGB",
        (100, 100),
        color="red",
    )

    image.save(file_path, format="JPEG")

    with file_path.open("rb") as file:
        response = client.post(
            "/api/note/1/picture",
            headers={"Authorization": f"Bearer {t}"},
            data={
                "link" : "./pic.png",
                "alt" : "alt text"
            },
            files={
                "picture": ("1.jpeg", file, "image/png"),
            },
        )

        assert response.status_code == 204

    # B 存在旧图片，上传后覆盖旧图片
    files = [item for item in pathroot.iterdir() if item.is_file()]
    assert len(files) == 1
    old_file_path = files[0]

    response = client.get("/api/note/1/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    with file_path.open("rb") as file:
        response = client.post(
            "/api/note/1/picture",
            headers={"Authorization": f"Bearer {t}"},
            data={
                "link" : data["links"][0]["link"],
                "alt" : "alt text"
            },
            files={
                "picture": ("1.jpeg", file, "image/jpeg"),
            },
        )

        assert response.status_code == 204
        
    files = [item for item in pathroot.iterdir() if item.is_file()]
    assert len(files) == 1
    new_file_path = files[0]

    assert new_file_path != old_file_path

def test_picture_response(client , test_engine , upload_path , tmp_path) :
    (t , _) = admin_login(client , test_engine)

    pathroot = upload_path("note")

    note1 = {
        "title" : "1",
        "content" : "![note1](http://127.0.0.1:8080)",
        "is_public" : False
    }

    note2 = {
        "title" : "2",
        "content" : "![note2](http://127.0.0.1:8080)",
        "is_public" : True
    }

    response = client.post("/api/note" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=note1)
    assert response.status_code == 204
    response = client.post("/api/note" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=note2)
    assert response.status_code == 204

    file_path = tmp_path / "1.png"
    
    image = Image.new(
        "RGB",
        (100, 100),
        color="red",
    )

    image.save(file_path, format="PNG")

    response = client.get("/api/note/1/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    with file_path.open("rb") as file:
        response = client.post(
            "/api/note/1/picture",
            headers={"Authorization": f"Bearer {t}"},
            data={
                "link" : data["links"][0]["link"],
                "alt" : "note1"
            },
            files={
                "picture": ("1.png", file, "image/png"),
            },
        )

        assert response.status_code == 204

    response = client.get("/api/note/1/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    response = client.get(f"/api/note/1/picture/{data["links"][0]["picture_id"]}")
    assert response.status_code == 401
    response = client.get(f"/api/note/1/picture/{data["links"][0]["picture_id"]}" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200

    # ============================================================

    response = client.get("/api/note/2/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    with file_path.open("rb") as file:
        response = client.post(
            "/api/note/2/picture",
            headers={"Authorization": f"Bearer {t}"},
            data={
                "link" : data["links"][0]["link"],
                "alt" : "note2"
            },
            files={
                "picture": ("1.png", file, "image/png"),
            },
        )

        assert response.status_code == 204

    response = client.get("/api/note/2/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    response = client.get(f"/api/note/2/picture/{data["links"][0]["picture_id"]}")
    assert response.status_code == 200
    response = client.get(f"/api/note/2/picture/{data["links"][0]["picture_id"]}" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"

def test_picture_note_delete(client , test_engine , upload_path , tmp_path) :
    (t , _) = admin_login(client , test_engine)

    pathroot : Path = upload_path("note")

    file_path = tmp_path / "1.png"
        
    image = Image.new(
        "RGB",
        (100, 100),
        color="red",
    )

    image.save(file_path, format="PNG")

    payload = {
        "title" : "title",
        "content" : "![alt text](https://www.baidu.com) ![alt test](https://127.0.0.1:8080)",
        "is_public" : False
    }

    response = client.post("/api/note" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=payload)
    assert response.status_code == 204

    response = client.get("/api/note/1/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    with file_path.open("rb") as file:
        response = client.post(
            "/api/note/1/picture",
            headers={"Authorization": f"Bearer {t}"},
            data={
                "link" : data["links"][0]["link"],
                "alt" : "alt text"
            },
            files={
                "picture": ("1.png", file, "image/png"),
            },
        )

        assert response.status_code == 204

        response = client.post(
            "/api/note/1/picture",
            headers={"Authorization": f"Bearer {t}"},
            data={
                "link" : data["links"][1]["link"],
                "alt" : "alt test"
            },
            files={
                "picture": ("1.png", file, "image/png"),
            },
        )

        assert response.status_code == 204

    # 尝试删除图片 1
    response = client.get("/api/note/1/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    with Session(test_engine) as db :
        pic = db.execute(
            select(NotePic).where(NotePic.id == data["links"][0]["picture_id"])
        ).scalar_one_or_none()
        assert pic is not None
        file_path1 = pathroot / pic.path
        assert file_path1.is_file()
        
        pic = db.execute(
            select(NotePic).where(NotePic.id == data["links"][1]["picture_id"])
        ).scalar_one_or_none()
        assert pic is not None
        file_path2 = pathroot / pic.path
        assert file_path2.is_file()

    response = client.delete(f"/api/note/1/picture/{data["links"][0]["picture_id"]}" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    with Session(test_engine) as db :
        pic = db.execute(
            select(NotePic).where(NotePic.id == data["links"][0]["picture_id"])
        ).scalar_one_or_none()

        assert pic is None
        assert not file_path1.is_file()

    # 重新上传图片 1
    response = client.get("/api/note/1/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    with file_path.open("rb") as file:
        response = client.post(
            "/api/note/1/picture",
            headers={"Authorization": f"Bearer {t}"},
            data={
                "link" : data["links"][0]["link"],
                "alt" : "alt text"
            },
            files={
                "picture": ("1.png", file, "image/png"),
            },
        )

        assert response.status_code == 204

    response = client.get("/api/note/1/picture" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 200
    data = response.json()

    # 尝试删除整个 note1 , 测试两个数据库条目和两个磁盘文件是否都消失
    with Session(test_engine) as db :
        pic = db.execute(
            select(NotePic).where(NotePic.id == data["links"][0]["picture_id"])
        ).scalar_one_or_none()
        assert pic is not None
        file_path1 = pathroot / pic.path
        assert file_path1.is_file()
        
        pic = db.execute(
            select(NotePic).where(NotePic.id == data["links"][1]["picture_id"])
        ).scalar_one_or_none()
        assert pic is not None
        file_path2 = pathroot / pic.path
        assert file_path2.is_file()

    response = client.delete("/api/note/1" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    assert not file_path1.is_file()
    assert not file_path2.is_file()

    with Session(test_engine) as db :
        pic = db.execute(
            select(NotePic).where(NotePic.note_id == 1)
        ).scalars().all()
        assert len(pic) == 0