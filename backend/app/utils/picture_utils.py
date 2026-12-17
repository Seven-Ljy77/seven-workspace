"""
包含接受网络图片，检查图片大小，保存图片的工具
"""

from fastapi import HTTPException , UploadFile , status
from PIL import Image , UnidentifiedImageError , ImageOps
from pathlib import Path
import shutil

MAX_PICTURE_SIZE = 10 * 1024 * 1024 # 图片文件最大 10 MB

def check_picture_size(picture : UploadFile) -> None :
    
    """
    该函数用于检查图片是否非空，大小是否小于 10 MB
    如果检查失败直接抛出 HTTPExeception , 检查正常也不返回
    """

    """
    UploadFile 是一个 Fastapi 类 , 是上传文件的封装对象 , 有以下字段

        picture.filename      # 原文件名
        picture.content_type  # 客户端声明的 MIME 类型，如 image/png
        picture.file          # 底层二进制临时文件对象

    读取二进制时需要

        chunk = picture.file.read(1024)

    .seek() 用于移动读取文件的游标位置

        picture.file.seek(偏移量, 参考位置)

    参考位置为 0 , 1 , 2 分别表示移动到文件开头 , 当前游标位置 , 文件末尾
    """

    picture.file.seek(0, 2)     # 游标移动至文件末尾
    size = picture.file.tell()  # 获取当前游标位置 , 即返回文件大小字节数

    picture.file.seek(0)        # 游标回到文件开头

    if size == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="图片不能为空")

    if size > MAX_PICTURE_SIZE:
        raise HTTPException(status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail="图片超过大小限制")


allowed_formats = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp",
}


def check_image_format(picture : UploadFile) -> str :

    """
    该函数通过 Pillow 库 (即 PIL 导入) 校验文件格式以及是否损坏，返回得到的文件后缀
    """

    try:
        with Image.open(picture.file) as image:
            image_format = image.format

            # 检查后缀名
            if image_format not in allowed_formats:
                raise HTTPException(
                    status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                    detail="仅支持 JPEG、PNG、WebP 图片",
                )

            # 检查是否有可识别的损坏
            image.verify()

    except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="图片无法识别或文件已损坏",
        )

    except Image.DecompressionBombError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="图片像素尺寸过大",
        )

    finally:
        picture.file.seek(0)
    
    return allowed_formats[image_format]



def save_picture(target_path : Path , picture : UploadFile) -> None :

    """
    将 Fastapi UploadFile 类的文件存到本地路径中 , 路径用 Path 类表示
    """

    with target_path.open("xb") as output:

        """
        shutil 库用于复制、删除、移动文件或目录

        在 target_path 路径新建一个二进制文件并打开

        x : 只允许创建新文件，如果文件已存在则报 FileExistsError
        b : binary 二进制文件
        """

        try:
            # 每次最多读取 1 MiB，再写入目标文件，循环直到整个文件复制完成
            shutil.copyfileobj(
                picture.file,
                output,
                length=1024 * 1024,
            )
        except Exception:
            # 如果写入文件异常才会进入这个 except
            # 写入过程中发生异常，需要删除损坏的文件
            output.close()
            target_path.unlink(missing_ok=True)
            raise


def save_clean_picture(target_path : Path , picture : UploadFile , ext : str) -> None :

    """
    转正图片方向，去掉 EXIF 后保存到 target_path
    ext 是 check_image_format 返回的后缀，如 ".jpg"
    """

    formats = {".jpg": "JPEG", ".png": "PNG", ".webp": "WEBP"}
    image_format = formats[ext]

    picture.file.seek(0)
    try:
        with Image.open(picture.file) as image:
            # 按 EXIF 方向转正，返回的是一张新图，新图不带方向标记
            image = ImageOps.exif_transpose(image)

            options = {}
            # 保留颜色配置文件，否则广色域照片颜色会略微变化；它不含位置信息
            icc = image.info.get("icc_profile")
            if icc:
                options["icc_profile"] = icc
            if image_format in ("JPEG", "WEBP"):
                options["quality"] = 95

            # 不传 exif 参数，Pillow 就不会写入 EXIF
            # open 失败（如文件已存在）直接抛出，不会删除已有文件；只清理本次创建的文件
            with target_path.open("xb") as output:
                try:
                    image.save(output , format=image_format , **options)
                except Exception:
                    output.close()
                    target_path.unlink(missing_ok=True)
                    raise
    finally:
        picture.file.seek(0)


THUMB_SIZE = (640 , 640)
def save_thumbnail(target_path : Path , picture : UploadFile) -> None :

    """
    生成缩略图并保存为 WebP 到 target_path，target_path 的后缀应为 .webp
    长边不超过 640 像素，保持比例，小图不会被放大
    """

    picture.file.seek(0)
    try:
        with Image.open(picture.file) as image:
            image = ImageOps.exif_transpose(image)

            # thumbnail 直接修改这张图，只缩小不放大，保持比例
            image.thumbnail(THUMB_SIZE)

            # WebP 只接受 RGB 和 RGBA，其他模式（灰度、调色板、CMYK）先转换
            if image.mode not in ("RGB" , "RGBA"):
                has_alpha = "A" in image.getbands() or "transparency" in image.info
                image = image.convert("RGBA" if has_alpha else "RGB")

            # open 失败（如文件已存在）直接抛出，不会删除已有文件；只清理本次创建的文件
            with target_path.open("xb") as output:
                try:
                    image.save(output , format="WEBP" , quality=80)
                except Exception:
                    output.close()
                    target_path.unlink(missing_ok=True)
                    raise
    finally:
        picture.file.seek(0)