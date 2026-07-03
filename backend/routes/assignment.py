"""作业路由"""

from flask import Blueprint, request

from services.assignment_service import AssignmentService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, role_required
from utils.validators import validate_request

assignment_bp = Blueprint('assignment', __name__)


@assignment_bp.route('', methods=['GET'])
@login_required
def get_assignments():
    """获取作业列表"""
    course_id = request.args.get('course_id', type=int)
    assignment_type = request.args.get('assignment_type')
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    assignments, total = AssignmentService.get_assignments(
        course_id=course_id, assignment_type=assignment_type,
        status=status, page=page, page_size=page_size
    )
    return paginated_response(assignments, total, page, page_size)


@assignment_bp.route('/<int:assignment_id>', methods=['GET'])
@login_required
def get_assignment(assignment_id):
    """获取作业详情"""
    assignment = AssignmentService.get_assignment_by_id(assignment_id)
    if not assignment:
        return error_response('作业不存在', code=404)

    return success_response(assignment.to_dict())


@assignment_bp.route('', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def create_assignment():
    """创建作业"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'title': {'required': True, 'type': str},
        'course_id': {'required': True},
        'assignment_type': {'required': True, 'type': str},
        'due_date': {'required': True, 'type': str},
    })
    if not valid:
        return error_response(err)

    from datetime import datetime
    data['due_date'] = datetime.fromisoformat(data['due_date'])

    assignment, error = AssignmentService.create_assignment(data)
    if error:
        return error_response(error)

    return success_response(assignment.to_dict(), '创建成功', code=201)


@assignment_bp.route('/<int:assignment_id>', methods=['PUT'])
@login_required
@role_required('teacher', 'admin')
def update_assignment(assignment_id):
    """更新作业"""
    data = request.get_json() or {}

    if 'due_date' in data:
        from datetime import datetime
        data['due_date'] = datetime.fromisoformat(data['due_date'])

    assignment, error = AssignmentService.update_assignment(assignment_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(assignment.to_dict(), '更新成功')


@assignment_bp.route('/<int:assignment_id>', methods=['DELETE'])
@login_required
@role_required('teacher', 'admin')
def delete_assignment(assignment_id):
    """删除作业"""
    result, error = AssignmentService.delete_assignment(assignment_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


@assignment_bp.route('/<int:assignment_id>/publish', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def publish_assignment(assignment_id):
    """发布作业"""
    assignment, error = AssignmentService.publish_assignment(assignment_id)
    if error:
        return error_response(error, code=404)

    return success_response(assignment.to_dict(), '发布成功')


@assignment_bp.route('/<int:assignment_id>/close', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def close_assignment(assignment_id):
    """关闭作业"""
    assignment, error = AssignmentService.close_assignment(assignment_id)
    if error:
        return error_response(error, code=404)

    return success_response(assignment.to_dict(), '已关闭')


@assignment_bp.route('/types', methods=['GET'])
@login_required
def get_assignment_types():
    """获取作业类型列表"""
    types = AssignmentService.get_assignment_types()
    return success_response(types)
