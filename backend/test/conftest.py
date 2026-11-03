import pytest
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine , text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url
from fastapi.testclient import TestClient

from app.database import Base , get_db
from app.main import app

load_dotenv()
TEST_DATABASE_URL = os.environ["TEST_DATABASE_URL"]

@pytest.fixture
def client(test_engine) :
    TestSessionLocal = sessionmaker(bind=test_engine)

    def get_test_db() :
        db = TestSessionLocal()
        try :
            yield db
        finally :
            db.close()

    app.dependency_overrides[get_db] = get_test_db

    # 初始插入一条管理员数据  admin - 123
    with test_engine.begin() as connection :
        connection.execute(
            text(
                "INSERT INTO users (username , hashed_password , is_admin , created_at) VALUES ('admin' , '$argon2id$v=19$m=65536,t=3,p=4$ZzRDDAeDLuXmrFUPdTEasA$bAOGkdDWNQ9pwAu/KgeuU1XjFqYZGgf+VlMAYo+3M30' , TRUE , NOW())"
            )
        )

    try :
        with TestClient(app) as c :
            yield c
    finally :
        app.dependency_overrides.pop(get_db , None)

@pytest.fixture
def test_engine() :
    assert make_url(TEST_DATABASE_URL).database == "seven_workspace_test"
    test_engine = create_engine(TEST_DATABASE_URL)

    try :
        with test_engine.begin() as connection :
            database_name = connection.execute(
                text("select current_database()")
            ).scalar_one()

        assert database_name == "seven_workspace_test"

        Base.metadata.drop_all(bind=test_engine)
        Base.metadata.create_all(bind=test_engine)

        try :
            yield test_engine
        finally :
            Base.metadata.drop_all(bind=test_engine)
    finally :
        test_engine.dispose()