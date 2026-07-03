"""JWT认证工具"""

from datetime import datetime, timedelta
from functools import wraps

import jwt
from flask import request, current_app, g

from models.database import db
from models.user import User


def create_access_token(user_id, role, expires_delta=None):
    """创建JWT访问令牌"""
    if expires_delta is None:
        expires_delta = current_app.config.get('JWT_ACCESS_TOKEN_EXPIRES', timedelta(hours=24))

    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.utcnow() + expires_delta,
        'iat': datetime.utcnow(),
        'type': 'access',
    }
    token = jwt.encode(
        payload,
        current_app.config['JWT_SECRET_KEY'],
        algorithm=current_app.config.get('JWT_ALGORITHM', 'HS256')
    )
    return token


def create_refresh_token(user_id, role):
    """创建JWT刷新令牌"""
    expires_delta = current_app.config.get('JWT_REFRESH_TOKEN_EXPIRES', timedelta(days=30))
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.utcnow() + expires_delta,
        'iat': datetime.utcnow(),
        'type': 'refresh',
    }
    token = jwt.encode(
        payload,
        current_app.config['JWT_SECRET_KEY'],
        algorithm=current_app.config.get('JWT_ALGORITHM', 'HS256')
    )
    return token


def decode_token(token):
    """解码JWT令牌"""
    try:
        payload = jwt.decode(
            token,
            current_app.config['JWT_SECRET_KEY'],
            algorithms=[current_app.config.get('JWT_ALGORITHM', 'HS256')]
        )
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def get_token_from_header():
    """从请求头获取令牌"""
    auth_header = request.headers.get('Authorization', '')
    if not auth_header:
        return None

    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        return None

    return parts[1]


def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = get_token_from_header()
        if not token:
            from utils.response import error_response
            return error_response('未提供认证令牌', code=401)

        payload = decode_token(token)
        if not payload:
            from utils.response import error_response
            return error_response('令牌无效或已过期', code=401)

        if payload.get('type') != 'access':
            from utils.response import error_response
            return error_response('令牌类型错误', code=401)

        user = db.session.get(User, payload.get('user_id'))
        if not user or not user.is_active:
            from utils.response import error_response
            return error_response('用户不存在或已被禁用', code=401)

        g.current_user = user
        g.current_user_id = user.id
        g.current_user_role = user.role.value if user.role else None

        return f(*args, **kwargs)

    return decorated


def role_required(*roles):
    """角色验证装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(g, 'current_user'):
                from utils.response import error_response
                return error_response('请先登录', code=401)

            user_role = g.current_user.role.value if g.current_user.role else None
            if user_role not in roles:
                from utils.response import error_response
                return error_response('权限不足', code=403)

            return f(*args, **kwargs)

        return decorated

    return decorator


def get_current_user():
    """获取当前登录用户"""
    if hasattr(g, 'current_user'):
        return g.current_user
    return None
