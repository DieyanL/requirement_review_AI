"""用户路由"""

from flask import Blueprint, request

from services.user_service import UserService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, role_required
from utils.validators import validate_request

user_bp = Blueprint('user', __name__)


@user_bp.route('', methods=['GET'])
@login_required
@role_required('admin')
def get_users():
    """获取用户列表"""
    role = request.args.get('role')
    keyword = request.args.get('keyword')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    users, total = UserService.get_users(role=role, keyword=keyword, page=page, page_size=page_size)
    return paginated_response(users, total, page, page_size)


@user_bp.route('/<int:user_id>', methods=['GET'])
@login_required
def get_user(user_id):
    """获取用户详情"""
    user = UserService.get_user_by_id(user_id)
    if not user:
        return error_response('用户不存在', code=404)

    return success_response(user.to_dict())


@user_bp.route('', methods=['POST'])
@login_required
@role_required('admin')
def create_user():
    """创建用户（管理员）"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'username': {'required': True, 'type': str, 'min_length': 3, 'max_length': 50},
        'password': {'required': True, 'type': str, 'min_length': 6},
        'real_name': {'required': True, 'type': str},
        'role': {'required': True, 'type': str},
    })
    if not valid:
        return error_response(err)

    user, error = UserService.create_user(data)
    if error:
        return error_response(error)

    return success_response(user.to_dict(), '创建成功', code=201)


@user_bp.route('/<int:user_id>', methods=['PUT'])
@login_required
def update_user(user_id):
    """更新用户信息"""
    data = request.get_json() or {}
    user, error = UserService.update_user(user_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(user.to_dict(), '更新成功')


@user_bp.route('/<int:user_id>', methods=['DELETE'])
@login_required
@role_required('admin')
def delete_user(user_id):
    """删除用户"""
    user, error = UserService.delete_user(user_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


@user_bp.route('/<int:user_id>/reset-password', methods=['POST'])
@login_required
@role_required('admin')
def reset_password(user_id):
    """重置密码（管理员）"""
    data = request.get_json() or {}
    new_password = data.get('new_password')

    if not new_password or len(new_password) < 6:
        return error_response('新密码长度不能少于6位')

    user, error = UserService.reset_password(user_id, new_password)
    if error:
        return error_response(error, code=404)

    return success_response(message='密码重置成功')
