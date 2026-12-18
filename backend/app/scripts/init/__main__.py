import sys
import json
from pathlib import Path
import shutil
from sqlalchemy import inspect , text
from PIL import Image

from app.database import engine , SessionLocal
from app.models.auth_models import User
from app.models.project_models import TechTag , Project , ProjectPic
from app.models.note_models import Note
from app.models.essay_models import Essay
from app.security import hash_password

inspector = inspect(engine)
table_names = inspector.get_table_names(schema="public")

if "alembic_version" in table_names :
    table_names.remove("alembic_version")

pathroot = Path(__file__).resolve().parent / "../../../uploads"
pathroot = pathroot.resolve()

def truncate() :
    print("即将清空数据库，将会清空以下表：")
    for table_name in table_names :
        print(table_name)
    confirm = input("请确认：[yes/no]  ")

    if confirm == "yes" :
        table_name_str = ", ".join(
            f'public."{table_name}"' for table_name in table_names
        )
        with engine.begin() as connection :
            connection.execute(text(
                f"TRUNCATE {table_name_str} "
                "RESTART IDENTITY"
            ))
        print("数据库已清空 !")
    else :
        print("已终止进程")
        exit(1)


def clearUploadsFolder() :
    print("即将清空 uploads 文件夹")
    if pathroot.exists():
        shutil.rmtree(pathroot)
    print("已清空 uploads 文件夹")

def seed() :
    print("即将开始导入种子数据")

    seed_path = Path(__file__).resolve().parent / "seed.json"
    with seed_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        print("JSON 顶层必须是对象")
        exit(1)

    for table_name in data.keys() :
        if table_name not in table_names :
            print("存在未知表名")
            exit(1)

    techtags = data["techtags"]
    with SessionLocal.begin() as db:
        for techtag in techtags:
            db.add(TechTag(name=techtag["name"].strip()))

    users = data["users"]
    with SessionLocal.begin() as db:
        for user in users :
            db.add(User(
                username = user["username"],
                hashed_password = hash_password(user["password"]),
                is_admin = user["is_admin"]
            ))

    projects = data["projects"]
    with SessionLocal.begin() as db :
        for project in projects :
            db.add(Project(
                title = project["title"],
                summary = project["summary"],
                description = project.get("description"),
                source_url = project.get("source_url"),
                demo_url = project.get("demo_url"),
                is_completed = project["is_completed"],
                progress_note = project.get("progress_note"),
                is_public = project["is_public"]
            ))

    project_techtags = data["project_techtags"]
    with SessionLocal.begin() as db :
        for project_techtag in project_techtags :
            db.execute(text(
                "INSERT INTO public.project_techtags (project_id, techtag_id) "
                "VALUES (:project_id, :techtag_id)"
            ), {
                "project_id" : project_techtag["project_id"],
                "techtag_id" : project_techtag["techtag_id"]
            })

    notes = data["notes"]
    with SessionLocal.begin() as db :
        for note in notes :
            note = Note(
                title = note["title"],
                content = note["content"],
                is_public = note["is_public"]
            )
            db.add(note)

    essays = data["essays"]
    with SessionLocal.begin() as db :
        for essay in essays :
            essay = Essay(
                title = essay["title"],
                content = essay["content"],
                is_public = essay["is_public"]
            )
            db.add(essay)

    projectpics = data["projectpics"]
    (pathroot / "project" / "picture").resolve().mkdir(exist_ok=True , parents=True)
    (pathroot / "project" / "thumbnail").resolve().mkdir(exist_ok=True , parents=True)
    with SessionLocal.begin() as db :
        for pic in projectpics :
            projectpic = ProjectPic(
                path = pic["path"],
                thumb_path = pic["thumb_path"],
                is_cover = pic["is_cover"],
                project_id = pic["project_id"]
            )

            db.add(projectpic)

            picture_path = pathroot / "project" / "picture" / pic["path"]
            thumbnail_path = pathroot / "project" / "thumbnail" / pic["thumb_path"]

            image = Image.new(
                "RGB",
                (1200, 800),
                color="red",
            )
            image.save(picture_path, format="JPEG")

            image = Image.new(
                "RGB",
                (640, 427),
                color="red",
            )
            image.save(thumbnail_path, format="WEBP")
    
    print("导入种子数据成功 !")


def print_usage() :
    print("Usage : python -m app.scripts.init [--reset-only]")
    print("Without arg '--reset-only' : Truncate , Clear uploads folder and Seed ")
    print("With arg '--reset-only' : Truncate and Clear uploads folder only ")
    print("Please prepare the seed data in seed.json")
    exit(1)


def main() :
    arglen = len(sys.argv)
    if arglen == 1 :
        truncate()
        clearUploadsFolder()
        seed()
    elif arglen == 2 :
        if sys.argv[1] != "--reset-only" :
            print_usage()
        truncate()
        clearUploadsFolder()
    else :
        print_usage()


if __name__ == "__main__" :
    main()