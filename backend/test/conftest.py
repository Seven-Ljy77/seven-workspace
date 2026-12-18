import pytest
import shutil
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine , text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url
from fastapi.testclient import TestClient
from app.routers import note_routers , essay_routers , project_routers

from app.database import Base , get_db
from app.main import app
from pathlib import Path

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

@pytest.fixture
def upload_path(monkeypatch):
    """
    调用 upload_path("note") 返回 uploads/note 路径
    调用 upload_path("essay") 返回 uploads/essay 路径
    调用 upload_path("project") 返回 uploads/project 路径

    每次调用时会先清空该路径
    """
    def setup(kind: str):
        if kind != "note" and kind != "essay" and kind != "project" :
            raise ValueError("kind 必须是 note 或 essay 或 project")

        path = Path(__file__).resolve().parent / "uploads" / kind
        path = path.resolve()

        if path.exists():
            shutil.rmtree(path)
        
        path.mkdir(parents=True, exist_ok=True)

        if kind == "note":
            monkeypatch.setattr(note_routers, "pathroot", path)
        elif kind == "essay":
            monkeypatch.setattr(essay_routers, "pathroot", path)
        elif kind == "project":
            monkeypatch.setattr(project_routers, "pathroot", path)

        return path

    return setup

@pytest.fixture
def tmp_path():
    """
    返回一个临时路径，testClient 可以在此生成用于上传的临时文件

    每次调用时会先清空该路径
    """
    path = Path(__file__).resolve().parent / "tmp"
    path = path.resolve()

    if path.exists():
        shutil.rmtree(path)

    path.mkdir(parents=True, exist_ok=True)

    return path