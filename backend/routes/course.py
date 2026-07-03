"""课程路由"""

from flask import Blueprint, request

from services.course_service import CourseService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, role_required, get_current_user
from utils.validators import validate_request

course_bp = Blueprint('course', __name__)


@course_bp.route('', methods=['GET'])
@login_required
def get_courses():
    """获取课程列表"""
    semester_id = request.args.get('semester_id', type=int)
    teacher_id = request.args.get('teacher_id', type=int)
    keyword = request.args.get('keyword')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    courses, total = CourseService.get_courses(
        semester_id=semester_id, teacher_id=teacher_id,
        keyword=keyword, page=page, page_size=page_size
    )
    return paginated_response(courses, total, page, page_size)


@course_bp.route('/<int:course_id>', methods=['GET'])
@login_required
def get_course(course_id):
    """获取课程详情"""
    course = CourseService.get_course_by_id(course_id)
    if not course:
        return error_response('课程不存在', code=404)

    return success_response(course.to_dict())


@course_bp.route('', methods=['POST'])
@login_required
@role_required('admin', 'teacher')
def create_course():
    """创建课程"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'name': {'required': True, 'type': str},
        'code': {'required': True, 'type': str},
        'semester_id': {'required': True},
        'teacher_id': {'required': True},
    })
    if not valid:
        return error_response(err)

    course, error = CourseService.create_course(data)
    if error:
        return error_response(error)

    return success_response(course.to_dict(), '创建成功', code=201)


@course_bp.route('/<int:course_id>', methods=['PUT'])
@login_required
@role_required('admin', 'teacher')
def update_course(course_id):
    """更新课程"""
    data = request.get_json() or {}
    course, error = CourseService.update_course(course_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(course.to_dict(), '更新成功')


@course_bp.route('/<int:course_id>', methods=['DELETE'])
@login_required
@role_required('admin')
def delete_course(course_id):
    """删除课程"""
    result, error = CourseService.delete_course(course_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


# ==================== 选课管理 ====================

@course_bp.route('/<int:course_id>/enroll', methods=['POST'])
@login_required
@role_required('student')
def enroll_course(course_id):
    """学生选课"""
    user = get_current_user()
    enrollment, error = CourseService.enroll_student(course_id, user.id)
    if error:
        return error_response(error)

    return success_response(enrollment.to_dict(), '选课成功', code=201)


@course_bp.route('/<int:course_id>/unenroll', methods=['POST'])
@login_required
@role_required('student')
def unenroll_course(course_id):
    """退选课程"""
    user = get_current_user()
    result, error = CourseService.unenroll_student(course_id, user.id)
    if error:
        return error_response(error)

    return success_response(message='退选成功')


@course_bp.route('/<int:course_id>/students', methods=['GET'])
@login_required
def get_course_students(course_id):
    """获取课程学生列表"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 50, type=int)

    students, total = CourseService.get_course_students(course_id, page=page, page_size=page_size)
    return paginated_response(students, total, page, page_size)


@course_bp.route('/my-courses', methods=['GET'])
@login_required
@role_required('student')
def get_my_courses():
    """获取我的课程列表（学生）"""
    user = get_current_user()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    courses, total = CourseService.get_student_courses(user.id, page=page, page_size=page_size)
    return paginated_response(courses, total, page, page_size)


@course_bp.route('/teaching', methods=['GET'])
@login_required
@role_required('teacher')
def get_teaching_courses():
    """获取我的授课列表（教师）"""
    user = get_current_user()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    courses, total = CourseService.get_teacher_courses(user.id, page=page, page_size=page_size)
    return paginated_response(courses, total, page, page_size)
