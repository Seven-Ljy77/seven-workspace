"""
essay 部分接口代码几乎完整复用 note 部分接口代码，唯一区别在于 essay 表的 title 字段可重名

因此 essay 部分的 pytest 也主要围绕 title 可重名来验证，其他部分的验证，note 部分通过视为 essay 部分通过
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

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

def test_post_duplicate_title_essay(client , test_engine) :
    (t , _) = admin_login(client , test_engine)

    payload = {
        "title" : "title",
        "content" : "content",
        "is_public" : False
    }

    response = client.post("/api/essay" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=payload)
    assert response.status_code == 204
    
    response = client.post("/api/essay" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=payload)
    assert response.status_code == 204

def test_modifying_essay_title_to_exist_title(client , test_engine) :
    (t , _) = admin_login(client , test_engine)

    payload1 = {
        "title" : "title1",
        "content" : "content1",
        "is_public" : False
    }

    payload2 = {
        "title" : "title2",
        "content" : "content2",
        "is_public" : False
    }

    response = client.post("/api/essay" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=payload1)
    assert response.status_code == 204

    response = client.post("/api/essay" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=payload2)
    assert response.status_code == 204

    payload1["title"] = "title2"

    response = client.put("/api/essay/1" , headers={
        "Authorization" : f"Bearer {t}"
    } , json=payload1)
    assert response.status_code == 204