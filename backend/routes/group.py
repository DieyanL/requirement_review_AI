"""分组路由"""

from flask import Blueprint, request

from services.group_service import GroupService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, role_required, get_current_user
from utils.validators import validate_request

group_bp = Blueprint('group', __name__)


@group_bp.route('', methods=['GET'])
@login_required
def get_groups():
    """获取分组列表"""
    course_id = request.args.get('course_id', type=int)
    keyword = request.args.get('keyword')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    groups, total = GroupService.get_groups(
        course_id=course_id, keyword=keyword, page=page, page_size=page_size
    )
    return paginated_response(groups, total, page, page_size)


@group_bp.route('/<int:group_id>', methods=['GET'])
@login_required
def get_group(group_id):
    """获取分组详情"""
    group = GroupService.get_group_by_id(group_id)
    if not group:
        return error_response('分组不存在', code=404)

    return success_response(group.to_dict())


@group_bp.route('', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def create_group():
    """创建分组"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'name': {'required': True, 'type': str},
        'course_id': {'required': True},
    })
    if not valid:
        return error_response(err)

    group, error = GroupService.create_group(data)
    if error:
        return error_response(error)

    return success_response(group.to_dict(), '创建成功', code=201)


@group_bp.route('/<int:group_id>', methods=['PUT'])
@login_required
@role_required('teacher', 'admin')
def update_group(group_id):
    """更新分组"""
    data = request.get_json() or {}
    group, error = GroupService.update_group(group_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(group.to_dict(), '更新成功')


@group_bp.route('/<int:group_id>', methods=['DELETE'])
@login_required
@role_required('teacher', 'admin')
def delete_group(group_id):
    """删除分组"""
    result, error = GroupService.delete_group(group_id)
    if error:
        return error_response(error)

    return success_response(message='删除成功')


# ==================== 成员管理 ====================

@group_bp.route('/<int:group_id>/members', methods=['GET'])
@login_required
def get_group_members(group_id):
    """获取分组成员列表"""
    members = GroupService.get_group_members(group_id)
    return success_response(members)


@group_bp.route('/<int:group_id>/members', methods=['POST'])
@login_required
def add_member(group_id):
    """添加成员"""
    data = request.get_json() or {}
    user_id = data.get('user_id')

    if not user_id:
        return error_response('缺少用户ID')

    member, error = GroupService.add_member(group_id, user_id)
    if error:
        return error_response(error)

    return success_response(member.to_dict(), '添加成功', code=201)


@group_bp.route('/<int:group_id>/members/<int:user_id>', methods=['DELETE'])
@login_required
def remove_member(group_id, user_id):
    """移除成员"""
    result, error = GroupService.remove_member(group_id, user_id)
    if error:
        return error_response(error)

    return success_response(message='移除成功')


@group_bp.route('/<int:group_id>/leader/<int:user_id>', methods=['PUT'])
@login_required
@role_required('teacher', 'admin')
def set_leader(group_id, user_id):
    """设置组长"""
    member, error = GroupService.set_leader(group_id, user_id)
    if error:
        return error_response(error, code=404)

    return success_response(member.to_dict(), '组长设置成功')


@group_bp.route('/my-groups', methods=['GET'])
@login_required
def get_my_groups():
    """获取我所在的分组"""
    user = get_current_user()
    groups = GroupService.get_user_groups(user.id)
    return success_response(groups)
