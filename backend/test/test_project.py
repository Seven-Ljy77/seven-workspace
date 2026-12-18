from sqlalchemy import select
from sqlalchemy.orm import Session
from PIL import Image
from io import BytesIO
from pathlib import Path

from app.models.auth_models import User
from app.models.project_models import ProjectPic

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

def test_project_correctness(client , test_engine) :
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
    access_token = response.json()["access_token"]

    payload_project = {
        "title" : "title",
        "summary" : "summary",
        "description" : "desc",
        "source_url" : "source_url",
        "demo_url" : "demo_url",
        "is_completed" : True,
        "is_public" : False,
        "techtags" : []
    }

    response = client.post("/api/project/" , headers={
        "Authorization" : f"Bearer {access_token}"
    } , json=payload_project)

    assert response.status_code == 204

    response = client.get("/api/project/public")
    assert response.status_code == 200
    assert response.json() == []

    response = client.get("/api/project/public/1")
    assert response.status_code == 404

    response = client.get("/api/project/private" , headers={
        "Authorization" : f"Bearer {access_token}"
    })
    assert response.status_code == 200
    assert len(response.json()) == 1

    response = client.get("/api/project/private/1" , headers={
        "Authorization" : f"Bearer {access_token}"
    })
    assert response.status_code == 200
    assert response.json()["is_public"] == False

    payload_project["is_public"] = True

    response = client.put("/api/project/1" , headers={
        "Authorization" : f"Bearer {access_token}"
    } , json=payload_project)
    assert response.status_code == 204

    response = client.get("/api/project/public")
    assert response.status_code == 200
    assert len(response.json()) == 1

    response = client.get("/api/project/public/1")
    assert response.status_code == 200
    assert "is_public" not in response.json()

def test_delete_project(client , test_engine , upload_path , tmp_path) :
    pathroot = upload_path("project")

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
    t = response.json()["access_token"]

    payload_project = {
        "title" : "title",
        "summary" : "summary",
        "description" : "desc",
        "source_url" : "source_url",
        "demo_url" : "demo_url",
        "is_completed" : True,
        "is_public" : False,
        "techtags" : []
    }

    response = client.post("/api/project/" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=payload_project)

    assert response.status_code == 204

    file_path = tmp_path / "1.jpeg"
    file_path = file_path.resolve()

    image = Image.new(
        "RGB",
        (100, 100),
        color="red",
    )

    image.save(file_path, format="JPEG")
    with file_path.open("rb") as file:
        response = client.post("/api/project/1/picture" , headers={
            "Authorization" : f"Bearer {t}"
        } , files={
            "picture": ("1.jpeg", file, "image/jpeg"),
        })

        assert response.status_code == 204

        assert sum(1 for p in (pathroot / "picture").iterdir() if p.is_file()) == 1
        assert sum(1 for p in (pathroot / "thumbnail").iterdir() if p.is_file()) == 1

        response = client.delete("/api/project/1" , headers={
            "Authorization" : f"Bearer {t}"
        })
        assert response.status_code == 204
        
        assert sum(1 for p in (pathroot / "picture").iterdir() if p.is_file()) == 0
        assert sum(1 for p in (pathroot / "thumbnail").iterdir() if p.is_file()) == 0


def test_techtag_correctness(client , test_engine) :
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
    access_token = response.json()["access_token"]

    response = client.get("/api/project/techtag")
    assert response.status_code == 200
    assert response.json() == []

    response = client.post("/api/project/techtag" , headers={
        "Authorization" : f"Bearer {access_token}"
    } , json={
        "name" : "Vue"
    })
    assert response.status_code == 204
    
    response = client.get("/api/project/techtag")
    assert response.status_code == 200
    assert response.json()[0].get("id") == 1

def test_image_upload(client , test_engine , upload_path , tmp_path) : 
    pathroot = upload_path("project")

    (t , _) = admin_login(client , test_engine)

    payload = {
        "title" : "title",
        "summary" : "summary",
        "description" : "desc",
        "source_url" : "source_url",
        "demo_url" : "demo_url",
        "is_completed" : True,
        "is_public" : False,
        "techtags" : []
    }

    response = client.post("/api/project" , json=payload , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    """
    先测试正常上传图片
    """
    file_path = tmp_path / "1.jpeg"
    file_path = file_path.resolve()

    image = Image.new(
        "RGB",
        (100, 100),
        color="red",
    )

    image.save(file_path, format="JPEG")

    with file_path.open("rb") as file:
        response = client.post("/api/project/1/picture" , headers={
            "Authorization" : f"Bearer {t}"
        } , files={
            "picture": ("1.jpeg", file, "image/jpeg"),
        })

        assert response.status_code == 204

        assert sum(1 for p in (pathroot / "picture").iterdir() if p.is_file()) == 1
        assert sum(1 for p in (pathroot / "thumbnail").iterdir() if p.is_file()) == 1
        with Session(test_engine) as db : 
            projectpic = db.execute(
                select(ProjectPic)
            ).scalar_one_or_none()

            assert projectpic.is_cover == True

    """
    测试上传一张带 GPS , 非正的图片上传后是否清除 exif
    """
    exif = Image.Exif()
    exif[0x0112] = 6
    gps = exif.get_ifd(0x8825)
    gps[1] = "N"
    gps[2] = (30.0 , 0.0 , 0.0)
    buf = BytesIO()
    Image.new("RGB" , (200 , 100) , "red").save(buf , format="JPEG" , exif=exif)
    data = buf.getvalue()

    response = client.post(
        "/api/project/1/picture",
        headers={"Authorization": f"Bearer {t}"},
        files={"picture": ("1.jpg", data, "image/jpeg")}
    )
    assert response.status_code == 204
    with Session(test_engine) as db :
        result = db.execute(
            select(ProjectPic).where(ProjectPic.id == 2)
        ).scalar_one_or_none()
        assert result.is_cover == False

        file_path = (Path(pathroot) / "picture" / result.path).resolve()
        assert file_path.is_file()

        with Image.open(file_path) as im :
            assert im.size == (100 , 200)
            assert not im.getexif().get_ifd(0x8825)

    """
    项目不存在 404 , 未登录 401
    """
    file_path = tmp_path / "1.jpeg"
    file_path = file_path.resolve()

    with file_path.open("rb") as file:
        response = client.post("/api/project/1/picture" , files={
            "picture": ("1.jpg", data, "image/jpeg")
        })
        assert response.status_code == 401

        response = client.post("/api/project/2/picture" , headers={
            "Authorization": f"Bearer {t}"
        } , files={
            "picture": ("1.jpg", data, "image/jpeg")
        })
        assert response.status_code == 404

def test_set_cover(client , test_engine , upload_path , tmp_path) :
    (t , _) = admin_login(client , test_engine)

    upload_path("project")

    payload = {
        "title" : "title",
        "summary" : "summary",
        "description" : "desc",
        "source_url" : "source_url",
        "demo_url" : "demo_url",
        "is_completed" : True,
        "is_public" : False,
        "techtags" : []
    }

    response = client.post("/api/project" , json=payload , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    file_path = tmp_path / "1.jpeg"
    file_path = file_path.resolve()

    image = Image.new(
        "RGB",
        (100, 100),
        color="red",
    )

    image.save(file_path, format="JPEG")


    """
    测试正常上传两张图片，第一张是封面，第二张不是
    """
    with file_path.open("rb") as file:
        response = client.post("/api/project/1/picture" , headers={
            "Authorization" : f"Bearer {t}"
        } , files={
            "picture": ("1.jpeg", file, "image/jpeg"),
        })
        assert response.status_code == 204
        response = client.post("/api/project/1/picture" , headers={
            "Authorization" : f"Bearer {t}"
        } , files={
            "picture": ("1.jpeg", file, "image/jpeg"),
        })
        assert response.status_code == 204

    with Session(test_engine) as db :
        pic = db.execute(select(ProjectPic).where(ProjectPic.id == 1)).scalar_one_or_none()
        assert pic.is_cover == True
        pic = db.execute(select(ProjectPic).where(ProjectPic.id == 2)).scalar_one_or_none()
        assert pic.is_cover == False

    """
    设置第二张为封面，测试正确性
    """
    response = client.patch(f"/api/project/1/picture/2/cover" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    with Session(test_engine) as db :
        pic = db.execute(select(ProjectPic).where(ProjectPic.id == 1)).scalar_one_or_none()
        assert pic.is_cover == False
        pic = db.execute(select(ProjectPic).where(ProjectPic.id == 2)).scalar_one_or_none()
        assert pic.is_cover == True


    """
    对已经是封面的图片，再设置一次仍是封面
    """
    response = client.patch(f"/api/project/1/picture/2/cover" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    with Session(test_engine) as db :
        pic = db.execute(select(ProjectPic).where(ProjectPic.id == 1)).scalar_one_or_none()
        assert pic.is_cover == False
        pic = db.execute(select(ProjectPic).where(ProjectPic.id == 2)).scalar_one_or_none()
        assert pic.is_cover == True

    """
    不同项目设置封面不影响
    """
    payload = {
        "title" : "title2",
        "summary" : "summary2",
        "description" : "desc2",
        "source_url" : "source_url2",
        "demo_url" : "demo_url2",
        "is_completed" : True,
        "is_public" : False,
        "techtags" : []
    }
    response = client.post("/api/project" , json=payload , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    with file_path.open("rb") as file:
        response = client.post("/api/project/2/picture" , headers={
            "Authorization" : f"Bearer {t}"
        } , files={
            "picture": ("1.jpeg", file, "image/jpeg"),
        })
        assert response.status_code == 204

    response = client.patch("/api/project/1/picture/1/cover" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    with Session(test_engine) as db :
        pic = db.execute(select(ProjectPic).where(ProjectPic.project_id == 1 , ProjectPic.is_cover == True)).scalar_one_or_none()
        assert pic.id == 1
        pic = db.execute(select(ProjectPic).where(ProjectPic.project_id == 2 , ProjectPic.is_cover == True)).scalar_one_or_none()
        assert pic.id == 3

    """
    测试 project_id 和 picture_id 不对应
    """
    response = client.patch("/api/project/1/picture/3/cover" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 404
    with Session(test_engine) as db :
        pic = db.execute(select(ProjectPic).where(ProjectPic.project_id == 1 , ProjectPic.is_cover == True)).scalar_one()
        assert pic.id == 1

    """
    测试未登录
    """
    response = client.patch("/api/project/1/picture/1/cover")
    assert response.status_code == 401

    """
    项目不存在、图片不存在
    """
    response = client.patch("/api/project/99/picture/1/cover" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 404
    response = client.patch("/api/project/1/picture/99/cover" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 404

def test_delete_picture(client , test_engine , upload_path , tmp_path) :
    pathroot = upload_path("project")

    (t , _) = admin_login(client , test_engine)

    payload = {
        "title" : "title",
        "summary" : "summary",
        "description" : "desc",
        "source_url" : "source_url",
        "demo_url" : "demo_url",
        "is_completed" : True,
        "is_public" : False,
        "techtags" : []
    }

    response = client.post("/api/project" , json=payload , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    file_path = tmp_path / "1.jpeg"
    file_path = file_path.resolve()

    image = Image.new(
        "RGB",
        (100, 100),
        color="red",
    )

    image.save(file_path, format="JPEG")

    with file_path.open("rb") as file:
        response = client.post("/api/project/1/picture" , headers={
            "Authorization" : f"Bearer {t}"
        } , files={
            "picture": ("1.jpeg", file, "image/jpeg"),
        })
        assert response.status_code == 204
        response = client.post("/api/project/1/picture" , headers={
            "Authorization" : f"Bearer {t}"
        } , files={
            "picture": ("1.jpeg", file, "image/jpeg"),
        })
        assert response.status_code == 204

    with Session(test_engine) as db :
        pic = db.execute(select(ProjectPic).where(ProjectPic.id == 1)).scalar_one_or_none()
        assert pic.is_cover == True
        pic = db.execute(select(ProjectPic).where(ProjectPic.id == 2)).scalar_one_or_none()
        assert pic.is_cover == False

    payload = {
        "title" : "title2",
        "summary" : "summary2",
        "description" : "desc2",
        "source_url" : "source_url2",
        "demo_url" : "demo_url2",
        "is_completed" : True,
        "is_public" : False,
        "techtags" : []
    }

    response = client.post("/api/project" , json=payload , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    with file_path.open("rb") as file:
        response = client.post("/api/project/2/picture" , headers={
            "Authorization" : f"Bearer {t}"
        } , files={
            "picture": ("1.jpeg", file, "image/jpeg"),
        })
        assert response.status_code == 204

    response = client.delete("/api/project/1/picture/2")
    assert response.status_code == 401
    response = client.delete("/api/project/99/picture/1" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 404

    response = client.delete("/api/project/1/picture/2" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204
    with Session(test_engine) as db :
        result = db.execute(select(ProjectPic).where(ProjectPic.project_id == 1)).scalar_one_or_none()
        assert result.is_cover == True

    with file_path.open("rb") as file:
        response = client.post("/api/project/1/picture" , headers={
            "Authorization" : f"Bearer {t}"
        } , files={
            "picture": ("1.jpeg", file, "image/jpeg"),
        })
        assert response.status_code == 204

    response = client.delete("/api/project/1/picture/1" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204

    with Session(test_engine) as db :
        result = db.execute(select(ProjectPic).where(ProjectPic.project_id == 1)).scalar_one_or_none()
        assert result.is_cover == True

    response = client.delete("/api/project/1/picture/4" , headers={
        "Authorization" : f"Bearer {t}"
    })
    assert response.status_code == 204
    assert sum(1 for p in (pathroot / "picture").iterdir() if p.is_file()) == 1
    assert sum(1 for p in (pathroot / "thumbnail").iterdir() if p.is_file()) == 1