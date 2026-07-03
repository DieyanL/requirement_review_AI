"""项目路由"""

from flask import Blueprint, request

from services.project_service import ProjectService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, role_required
from utils.validators import validate_request

project_bp = Blueprint('project', __name__)


# ==================== 项目管理 ====================

@project_bp.route('', methods=['GET'])
@login_required
def get_projects():
    """获取项目列表"""
    course_id = request.args.get('course_id', type=int)
    group_id = request.args.get('group_id', type=int)
    keyword = request.args.get('keyword')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    projects, total = ProjectService.get_projects(
        course_id=course_id, group_id=group_id,
        keyword=keyword, page=page, page_size=page_size
    )
    return paginated_response(projects, total, page, page_size)


@project_bp.route('/<int:project_id>', methods=['GET'])
@login_required
def get_project(project_id):
    """获取项目详情"""
    project = ProjectService.get_project_by_id(project_id)
    if not project:
        return error_response('项目不存在', code=404)

    return success_response(project.to_dict())


@project_bp.route('', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def create_project():
    """创建项目"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'name': {'required': True, 'type': str},
        'course_id': {'required': True},
    })
    if not valid:
        return error_response(err)

    project, error = ProjectService.create_project(data)
    if error:
        return error_response(error)

    return success_response(project.to_dict(), '创建成功', code=201)


@project_bp.route('/<int:project_id>', methods=['PUT'])
@login_required
@role_required('teacher', 'admin')
def update_project(project_id):
    """更新项目"""
    data = request.get_json() or {}
    project, error = ProjectService.update_project(project_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(project.to_dict(), '更新成功')


@project_bp.route('/<int:project_id>', methods=['DELETE'])
@login_required
@role_required('teacher', 'admin')
def delete_project(project_id):
    """删除项目"""
    result, error = ProjectService.delete_project(project_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


# ==================== 功能点管理 ====================

@project_bp.route('/features', methods=['GET'])
@login_required
def get_feature_points():
    """获取功能点列表"""
    keyword = request.args.get('keyword')
    category = request.args.get('category')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 50, type=int)

    items, total = ProjectService.get_feature_points(
        keyword=keyword, category=category, page=page, page_size=page_size
    )
    return paginated_response(items, total, page, page_size)


@project_bp.route('/features', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def create_feature_point():
    """创建功能点"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'name': {'required': True, 'type': str},
    })
    if not valid:
        return error_response(err)

    fp, error = ProjectService.create_feature_point(data)
    if error:
        return error_response(error)

    return success_response(fp.to_dict(), '创建成功', code=201)


@project_bp.route('/features/<int:fp_id>', methods=['PUT'])
@login_required
@role_required('teacher', 'admin')
def update_feature_point(fp_id):
    """更新功能点"""
    data = request.get_json() or {}
    fp, error = ProjectService.update_feature_point(fp_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(fp.to_dict(), '更新成功')


@project_bp.route('/features/<int:fp_id>', methods=['DELETE'])
@login_required
@role_required('teacher', 'admin')
def delete_feature_point(fp_id):
    """删除功能点"""
    result, error = ProjectService.delete_feature_point(fp_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


# ==================== 创新点管理 ====================

@project_bp.route('/innovations', methods=['GET'])
@login_required
def get_innovation_points():
    """获取创新点列表"""
    keyword = request.args.get('keyword')
    category = request.args.get('category')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 50, type=int)

    items, total = ProjectService.get_innovation_points(
        keyword=keyword, category=category, page=page, page_size=page_size
    )
    return paginated_response(items, total, page, page_size)


@project_bp.route('/innovations', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def create_innovation_point():
    """创建创新点"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'name': {'required': True, 'type': str},
    })
    if not valid:
        return error_response(err)

    ip, error = ProjectService.create_innovation_point(data)
    if error:
        return error_response(error)

    return success_response(ip.to_dict(), '创建成功', code=201)


@project_bp.route('/innovations/<int:ip_id>', methods=['PUT'])
@login_required
@role_required('teacher', 'admin')
def update_innovation_point(ip_id):
    """更新创新点"""
    data = request.get_json() or {}
    ip, error = ProjectService.update_innovation_point(ip_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(ip.to_dict(), '更新成功')


@project_bp.route('/innovations/<int:ip_id>', methods=['DELETE'])
@login_required
@role_required('teacher', 'admin')
def delete_innovation_point(ip_id):
    """删除创新点"""
    result, error = ProjectService.delete_innovation_point(ip_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


# ==================== 项目-功能点关联 ====================

@project_bp.route('/<int:project_id>/features/<int:feature_id>', methods=['POST'])
@login_required
def add_feature_to_project(project_id, feature_id):
    """为项目添加功能点"""
    data = request.get_json() or {}
    pf, error = ProjectService.add_feature_to_project(
        project_id, feature_id, data.get('custom_description')
    )
    if error:
        return error_response(error)

    return success_response(pf.to_dict(), '关联成功', code=201)


@project_bp.route('/<int:project_id>/features/<int:feature_id>', methods=['DELETE'])
@login_required
def remove_feature_from_project(project_id, feature_id):
    """从项目移除功能点"""
    result, error = ProjectService.remove_feature_from_project(project_id, feature_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='移除成功')


@project_bp.route('/features/<int:pf_id>/status', methods=['PUT'])
@login_required
def update_project_feature_status(pf_id):
    """更新项目功能点状态"""
    data = request.get_json() or {}
    pf, error = ProjectService.update_project_feature(pf_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(pf.to_dict(), '更新成功')


# ==================== 项目-创新点关联 ====================

@project_bp.route('/<int:project_id>/innovations/<int:innovation_id>', methods=['POST'])
@login_required
def add_innovation_to_project(project_id, innovation_id):
    """为项目添加创新点"""
    data = request.get_json() or {}
    pi, error = ProjectService.add_innovation_to_project(
        project_id, innovation_id, data.get('custom_description')
    )
    if error:
        return error_response(error)

    return success_response(pi.to_dict(), '关联成功', code=201)


@project_bp.route('/<int:project_id>/innovations/<int:innovation_id>', methods=['DELETE'])
@login_required
def remove_innovation_from_project(project_id, innovation_id):
    """从项目移除创新点"""
    result, error = ProjectService.remove_innovation_from_project(project_id, innovation_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='移除成功')


@project_bp.route('/innovations/<int:pi_id>/status', methods=['PUT'])
@login_required
def update_project_innovation_status(pi_id):
    """更新项目创新点状态"""
    data = request.get_json() or {}
    pi, error = ProjectService.update_project_innovation(pi_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(pi.to_dict(), '更新成功')
