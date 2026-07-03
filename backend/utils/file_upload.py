"""文件上传工具"""

import os
import uuid
from datetime import datetime

from flask import current_app
from werkzeug.utils import secure_filename


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in current_app.config.get('ALLOWED_EXTENSIONS', set())


def get_file_extension(filename):
    """获取文件扩展名"""
    if '.' not in filename:
        return ''
    return filename.rsplit('.', 1)[1].lower()


def generate_unique_filename(original_filename):
    """生成唯一文件名"""
    ext = get_file_extension(original_filename)
    unique_name = f"{uuid.uuid4().hex}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    if ext:
        unique_name = f"{unique_name}.{ext}"
    return unique_name


def save_file(file, subfolder=''):
    """保存上传文件"""
    if not file or not file.filename:
        return None, '文件为空'

    if not allowed_file(file.filename):
        return None, '不支持的文件类型'

    # 生成唯一文件名
    unique_filename = generate_unique_filename(file.filename)

    # 创建目标目录
    upload_dir = current_app.config['UPLOAD_FOLDER']
    if subfolder:
        upload_dir = os.path.join(upload_dir, subfolder)
    os.makedirs(upload_dir, exist_ok=True)

    # 保存文件
    file_path = os.path.join(upload_dir, unique_filename)
    file.save(file_path)

    # 返回相对路径
    relative_path = os.path.join(subfolder, unique_filename) if subfolder else unique_filename
    return relative_path, None


def delete_file(file_path):
    """删除文件"""
    if not file_path:
        return False

    full_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file_path)
    if os.path.exists(full_path):
        os.remove(full_path)
        return True
    return False


def get_file_size(file_path):
    """获取文件大小"""
    full_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file_path)
    if os.path.exists(full_path):
        return os.path.getsize(full_path)
    return 0
