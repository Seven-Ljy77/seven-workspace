#!/usr/bin/env bash
# 备份数据库 , 上传的图片和 env 配置到 ~/backup/seven-workspace/日期/
# 手动运行 : bash deploy/backup.sh
set -euo pipefail
umask 077   # 备份里有密钥 , 只允许自己读写

# 切到脚本所在的 deploy 目录 , 保证 cron 里运行时相对路径和 docker compose 也正确
cd "$(dirname "$(readlink -f "$0")")"

backup_dir="$HOME/backup/seven-workspace"
today=$(date +%F)
dir="$backup_dir/$today"
tmp="$backup_dir/.tmp-$today"   # 先写临时目录 , 全部成功后再改名

if [ -e "$dir" ]; then
    echo "当日备份目录已存在 : $dir"
    exit 1
fi

mkdir -p "$backup_dir"
chmod 700 "$backup_dir"
rm -rf -- "$tmp"
mkdir "$tmp"
trap 'rm -rf -- "$tmp"' EXIT   # 中途失败时清掉半成品

docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' > "$tmp/db.dump"
docker compose exec -T backend tar -C /services -czf - uploads > "$tmp/uploads.tar.gz"
cp ../backend/.env "$tmp/backend.env"
cp .env.db "$tmp/db.env"

# 导出结果为空视为失败
for f in db.dump uploads.tar.gz; do
    if [ ! -s "$tmp/$f" ]; then
        echo "备份文件为空 : $f"
        exit 1
    fi
done

mv "$tmp" "$dir"
echo "备份完成 : $dir"

# 备份成功后才清理 7 天以前的旧备份 , 只删名字是日期的目录
limit=$(date -d '7 days ago' +%F)
for d in "$backup_dir"/*/; do
    [ -d "$d" ] || continue
    name=$(basename "$d")
    if [[ $name =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ && $name < $limit ]]; then
        rm -rf -- "$d"
        echo "已删除旧备份 : $name"
    fi
done
