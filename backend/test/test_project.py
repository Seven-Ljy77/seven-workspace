from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.auth_models import User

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

def test_delete_project(client , test_engine) : 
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

    response = client.delete("/api/project/1" , headers={
        "Authorization" : f"Bearer {access_token}"
    })
    assert response.status_code == 204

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