"""认证路由"""

from flask import Blueprint, request

from services.user_service import UserService
from utils.response import success_response, error_response
from utils.auth import login_required, get_current_user
from utils.validators import validate_request

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'username': {'required': True, 'type': str},
        'password': {'required': True, 'type': str, 'min_length': 6},
    })
    if not valid:
        return error_response(err)

    result, error = UserService.authenticate(data['username'], data['password'])
    if error:
        return error_response(error, code=401)

    return success_response(result, '登录成功')


@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'username': {'required': True, 'type': str, 'min_length': 3, 'max_length': 50},
        'password': {'required': True, 'type': str, 'min_length': 6},
        'real_name': {'required': True, 'type': str},
    })
    if not valid:
        return error_response(err)

    user, error = UserService.create_user(data)
    if error:
        return error_response(error)

    return success_response(user.to_dict(), '注册成功', code=201)


@auth_bp.route('/refresh', methods=['POST'])
def refresh_token():
    """刷新令牌"""
    data = request.get_json() or {}
    token = data.get('refresh_token')

    if not token:
        return error_response('缺少刷新令牌')

    result, error = UserService.refresh_token(token)
    if error:
        return error_response(error, code=401)

    return success_response(result, '令牌刷新成功')


@auth_bp.route('/me', methods=['GET'])
@login_required
def get_current_user_info():
    """获取当前用户信息"""
    user = get_current_user()
    if not user:
        return error_response('用户不存在', code=404)

    return success_response(user.to_dict())


@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    """修改密码"""
    user = get_current_user()
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'old_password': {'required': True, 'type': str},
        'new_password': {'required': True, 'type': str, 'min_length': 6},
    })
    if not valid:
        return error_response(err)

    user, error = UserService.change_password(
        user.id, data['old_password'], data['new_password']
    )
    if error:
        return error_response(error)

    return success_response(message='密码修改成功')
