"""学期路由"""

from flask import Blueprint, request

from services.course_service import CourseService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, role_required
from utils.validators import validate_request

semester_bp = Blueprint('semester', __name__)


@semester_bp.route('', methods=['GET'])
@login_required
def get_semesters():
    """获取学期列表"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    semesters, total = CourseService.get_semesters(page=page, page_size=page_size)
    return paginated_response(semesters, total, page, page_size)


@semester_bp.route('/<int:semester_id>', methods=['GET'])
@login_required
def get_semester(semester_id):
    """获取学期详情"""
    semester = CourseService.get_semester_by_id(semester_id)
    if not semester:
        return error_response('学期不存在', code=404)

    return success_response(semester.to_dict())


@semester_bp.route('', methods=['POST'])
@login_required
@role_required('admin')
def create_semester():
    """创建学期"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'name': {'required': True, 'type': str},
        'academic_year': {'required': True, 'type': str},
        'term_order': {'required': True},
        'start_date': {'required': True, 'type': str},
        'end_date': {'required': True, 'type': str},
    })
    if not valid:
        return error_response(err)

    from datetime import datetime
    data['start_date'] = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
    data['end_date'] = datetime.strptime(data['end_date'], '%Y-%m-%d').date()

    semester, error = CourseService.create_semester(data)
    if error:
        return error_response(error)

    return success_response(semester.to_dict(), '创建成功', code=201)


@semester_bp.route('/<int:semester_id>', methods=['PUT'])
@login_required
@role_required('admin')
def update_semester(semester_id):
    """更新学期"""
    data = request.get_json() or {}

    from datetime import datetime
    if 'start_date' in data:
        data['start_date'] = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
    if 'end_date' in data:
        data['end_date'] = datetime.strptime(data['end_date'], '%Y-%m-%d').date()

    semester, error = CourseService.update_semester(semester_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(semester.to_dict(), '更新成功')


@semester_bp.route('/<int:semester_id>', methods=['DELETE'])
@login_required
@role_required('admin')
def delete_semester(semester_id):
    """删除学期"""
    result, error = CourseService.delete_semester(semester_id)
    if error:
        return error_response(error)

    return success_response(message='删除成功')
