from sqlalchemy import text , select
from sqlalchemy.orm import Session
import jwt
from dotenv import load_dotenv
import os
from datetime import datetime , timezone

from app.models.auth_models import User , RefreshToken
from app.security import hash_refreshtoken

def test_register_and_login_correctness(client , test_engine) :
    payload = {
        "username" : "Alice",
        "password" : "123"
    }
    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 204

    with Session(test_engine) as db :
        data = db.execute(
            select(User).where(User.username == payload["username"])
        ).scalar_one_or_none()

    assert data is not None
    assert data.is_admin == False

    response = client.post("/api/auth/login" , json=payload)
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data["access_token"], str) and data["access_token"]
    assert isinstance(data["refresh_token"], str) and data["refresh_token"]
    assert data["token_type"] == "bearer"

def test_register_repetitive_username(client) :
    payload = {
        "username" : "Alice",
        "password" : "123"
    }

    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 204
    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 409

def test_register_without_field(client) :
    payload = {
        "username" : "Alice"
    }

    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 422

def test_register_with_is_admin_field(client , test_engine) :
    payload = {
        "username" : "Alice",
        "password" : "123",
        "is_admin" : True
    }

    # 即使多传了一个 is_admin 字段，也不会 422
    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 204
    
    with Session(test_engine) as db :
        data = db.execute(
            select(User).where(User.username == payload["username"])
        ).scalar_one_or_none()

    assert data is not None 
    assert data.is_admin == False

def test_wrong_login(client) :
    payload = {
        "username" : "Alice",
        "password" : "123"
    }

    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 204

    payload["username"] = "Peter"
    response = client.post("/api/auth/login" , json=payload)
    assert response.status_code == 401

    payload["username"] = "Alice"
    payload["password"] = "111"
    response = client.post("/api/auth/login" , json=payload)
    assert response.status_code == 401

def test_login_token(client , test_engine) :
    load_dotenv()
    JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
    ALGORITHM = os.environ["ALGORITHM"]

    payload = {
        "username" : "Alice",
        "password" : "123"
    }

    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 204

    response = client.post("/api/auth/login" , json=payload)
    data = response.json()

    decoded = jwt.decode(
        data["access_token"],
        JWT_SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    assert int(decoded["sub"]) == 1
    assert decoded["exp"] > datetime.now(timezone.utc).timestamp()

    with Session(test_engine) as db :
        assert hash_refreshtoken(data["refresh_token"]) == db.execute(
            select(RefreshToken).where(RefreshToken.user_id == 1)
        ).scalar_one_or_none().hashed_refreshtoken

def test_refresh_correctness(client , test_engine) :
    payload = {
        "username" : "Alice",
        "password" : "123"
    }

    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 204
    response = client.post("/api/auth/login" , json=payload)
    assert response.status_code == 200
    data = response.json()

    response = client.post("/api/auth/refresh" , json={
        "refresh_token" : data["refresh_token"]
    })
    assert response.status_code == 200
    response = client.post("/api/auth/refresh" , json={
        "refresh_token" : data["refresh_token"]
    })
    assert response.status_code == 200

    response = client.post("/api/auth/refresh" , json={
        "refresh_token" : "ddd"
    })
    assert response.status_code == 401

    with Session(test_engine) as db :
        refresh_token = db.execute(
            select(RefreshToken).where(RefreshToken.user_id == 1)
        ).scalar_one_or_none()

        assert refresh_token is not None
        refresh_token.is_active = False
        db.commit()

        response = client.post("/api/auth/refresh" , json={
            "refresh_token" : data["refresh_token"]
        })
        assert response.status_code == 401

        refresh_token.is_active = True
        db.commit()

        response = client.post("/api/auth/refresh" , json={
            "aaa" : "aaa"
        })
        assert response.status_code == 422

        user = db.execute(
            select(User).where(User.id == 1)
        ).scalar_one_or_none()

        db.delete(user)
        db.commit()

        response = client.post("/api/auth/refresh" , json={
            "refresh_token" : data["refresh_token"]
        })
        assert response.status_code == 401

def test_logout_correctness(client) :
    payload = {
        "username" : "Alice",
        "password" : "123"
    }
    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 204
    response = client.post("/api/auth/login" , json=payload)
    assert response.status_code == 200
    data = response.json()
    access_token = data["access_token"]
    refresh_token = data["refresh_token"]

    response = client.post(
        "/api/auth/logout",
        headers={
            "Authorization" : f"bearer {access_token}"
        },
        json={
            "refresh_token" : refresh_token
        }
    )

    assert response.status_code == 204

    response = client.post("/api/auth/refresh" , json={
        "refresh_token" : refresh_token
    })
    assert response.status_code == 401

    response = client.post(
        "/api/auth/logout",
        headers={
            "Authorization" : f"bearer {access_token}"
        },
        json={
            "refresh_token" : refresh_token
        }
    )
    assert response.status_code == 401

def test_me(client) :
    payload = {
        "username" : "Alice",
        "password" : "123"
    }
    response = client.post("/api/auth/register" , json=payload)
    assert response.status_code == 204
    response = client.post("/api/auth/login" , json=payload)
    assert response.status_code == 200
    data = response.json()

    response = client.get("/api/auth/users/me" , headers={
        "Authorization" : f"Bearer {data["access_token"]}"
    })

    assert response.status_code == 200
    assert "hashed_password" not in response.json()

    response = client.get("/api/auth/users/me")
    assert response.status_code == 401

def test_modify_user_admin(client , test_engine) :
    payloadA = {
        "username" : "Alice",
        "password" : "123"
    }
    payloadB = {
        "username" : "Peter",
        "password" : "123"
    }

    response = client.post("/api/auth/register" , json=payloadA)
    assert response.status_code == 204
    response = client.post("/api/auth/register" , json=payloadB)
    assert response.status_code == 204
    response = client.post("/api/auth/login" , json=payloadA)
    assert response.status_code == 200
    access_token = response.json()["access_token"]

    response = client.patch("/api/auth/users/2" , headers={
        "Authorization" : f"Bearer {access_token}"
    } , json={
        "is_admin" : True
    })

    assert response.status_code == 403

    with Session(test_engine) as db :
        user = db.execute(
            select(User).where(User.id == 1)
        ).scalar_one_or_none()

        assert user is not None

        user.is_admin = True
        db.commit()

    response = client.patch("/api/auth/users/2" , headers={
        "Authorization" : f"Bearer {access_token}"
    } , json={
        "is_admin" : True
    })

    assert response.status_code == 204