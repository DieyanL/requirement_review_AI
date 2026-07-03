"""数据验证工具"""

import re

from .response import error_response


def validate_required(data, fields):
    """验证必填字段"""
    for field in fields:
        if field not in data or data[field] is None or (
            isinstance(data[field], str) and not data[field].strip()
        ):
            return False, f'缺少必填字段: {field}'
    return True, None


def validate_email(email):
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False
    return True


def validate_length(value, min_len=None, max_len=None):
    """验证字符串长度"""
    if min_len is not None and len(value) < min_len:
        return False
    if max_len is not None and len(value) > max_len:
        return False
    return True


def validate_request(data, rules):
    """通用请求数据验证

    rules = {
        'username': {'required': True, 'type': str, 'min_length': 3, 'max_length': 50},
        'email': {'required': True, 'type': str, 'validator': validate_email},
    }
    """
    for field, rule in rules.items():
        # 检查必填
        if rule.get('required', False):
            if field not in data or data[field] is None:
                return False, f'缺少必填字段: {field}'
            if isinstance(data[field], str) and not data[field].strip():
                return False, f'字段不能为空: {field}'

        if field not in data or data[field] is None:
            continue

        value = data[field]

        # 类型检查
        expected_type = rule.get('type')
        if expected_type and not isinstance(value, expected_type):
            return False, f'字段类型错误: {field}'

        # 长度检查
        if isinstance(value, str):
            min_len = rule.get('min_length')
            max_len = rule.get('max_length')
            if min_len and len(value) < min_len:
                return False, f'字段长度不能小于{min_len}: {field}'
            if max_len and len(value) > max_len:
                return False, f'字段长度不能大于{max_len}: {field}'

        # 自定义验证器
        validator = rule.get('validator')
        if validator and callable(validator):
            if not validator(value):
                return False, f'字段验证失败: {field}'

    return True, None
