import sys
import json
from pathlib import Path
from sqlalchemy import inspect , text

from app.database import engine , SessionLocal
from app.models.auth_models import User
from app.models.project_models import TechTag
from app.security import hash_password

inspector = inspect(engine)
table_names = inspector.get_table_names(schema="public")

if "alembic_version" in table_names :
    table_names.remove("alembic_version")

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
    
        
    print("导入种子数据成功 !")

    
def print_usage() :
    print("Usage : python -m app.scripts.init.init [--reset-only]")
    print("Without arg '--reset-only' : Truncate and Seed ")
    print("With arg '--reset-only' : Truncate only ")
    print("Please prepare the seed data in seed.json")
    exit(1)

def main() :
    arglen = len(sys.argv)
    if arglen == 1 :
        truncate()
        seed()
    elif arglen == 2 :
        if sys.argv[1] != "--reset-only" :
            print_usage()
        truncate()
    else :
        print_usage()


if __name__ == "__main__" :
    main()