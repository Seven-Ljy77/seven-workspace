from sqlalchemy import text

def test_login(client , test_engine) :
    payload = {
        "username" : "admin",
        "password" : "111"
    }

    response = client.post(
        "/api/auth/login",
        json=payload
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["access_token"], str) and data["access_token"]
    assert isinstance(data["refresh_token"], str) and data["refresh_token"]
    assert data["token_type"] == "bearer"

    with test_engine.begin() as connection :
        data = connection.execute(text(
            "select username from users where username = 'admin';"
        )).scalar_one_or_none()

        assert data == "admin"

def test_wrong_login(client) :
    payloadA = {
        "username" : "admin",
        "password" : "123"
    }
    payloadB = {
        "username" : "aaa",
        "password" : "111"
    }

    response = client.post("/api/auth/login" , json=payloadA)
    assert response.status_code == 401
    response = client.post("/api/auth/login" , json=payloadB)
    assert response.status_code == 401

def test_refresh_and_logout(client) :
    payload = {
        "username" : "admin",
        "password" : "111"
    }

    response = client.post(
        "/api/auth/login",
        json=payload
    )

    assert response.status_code == 200

    data = response.json()
    refresh_token = data["refresh_token"]

    response = client.post("/api/auth/refresh" , json={
        "refresh_token" : refresh_token
    })

    assert response.status_code == 200

    data = response.json()

    access_token = data["access_token"]

    response = client.post("/api/auth/logout" ,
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

def test_double_refresh(client) :
    payload = {
        "username" : "admin",
        "password" : "111"
    }

    response = client.post(
        "/api/auth/login",
        json=payload
    )

    assert response.status_code == 200

    data = response.json()
    refresh_token = data["refresh_token"]

    response = client.post("/api/auth/refresh" , json={
        "refresh_token" : refresh_token
    })

    assert response.status_code == 200

    response = client.post("/api/auth/refresh" , json={
        "refresh_token" : refresh_token
    })

    assert response.status_code == 200
