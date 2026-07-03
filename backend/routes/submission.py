"""提交路由"""

from flask import Blueprint, request

from services.submission_service import SubmissionService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, get_current_user
from utils.validators import validate_request

submission_bp = Blueprint('submission', __name__)


@submission_bp.route('', methods=['GET'])
@login_required
def get_submissions():
    """获取提交列表"""
    assignment_id = request.args.get('assignment_id', type=int)
    project_id = request.args.get('project_id', type=int)
    student_id = request.args.get('student_id', type=int)
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    submissions, total = SubmissionService.get_submissions(
        assignment_id=assignment_id, project_id=project_id,
        student_id=student_id, status=status, page=page, page_size=page_size
    )
    return paginated_response(submissions, total, page, page_size)


@submission_bp.route('/<int:submission_id>', methods=['GET'])
@login_required
def get_submission(submission_id):
    """获取提交详情"""
    submission = SubmissionService.get_submission_by_id(submission_id)
    if not submission:
        return error_response('提交不存在', code=404)

    return success_response(submission.to_dict())


@submission_bp.route('', methods=['POST'])
@login_required
def create_submission():
    """创建提交"""
    data = request.form.to_dict() if request.form else request.get_json() or {}

    valid, err = validate_request(data, {
        'title': {'required': True, 'type': str},
        'assignment_id': {'required': True},
        'project_id': {'required': True},
    })
    if not valid:
        return error_response(err)

    data['assignment_id'] = int(data['assignment_id'])
    data['project_id'] = int(data['project_id'])

    user = get_current_user()
    data['student_id'] = user.id

    submission, error = SubmissionService.create_submission(data)
    if error:
        return error_response(error)

    # 如果有文件，同时提交
    files = request.files.getlist('files') if request.files else None
    if files and any(f.filename for f in files):
        submission, error = SubmissionService.submit_assignment(submission.id, files=files)
        if error:
            return error_response(error)

    return success_response(submission.to_dict(), '创建成功', code=201)


@submission_bp.route('/<int:submission_id>/submit', methods=['POST'])
@login_required
def submit_assignment(submission_id):
    """正式提交作业"""
    files = request.files.getlist('files') if request.files else None

    submission, error = SubmissionService.submit_assignment(submission_id, files=files)
    if error:
        return error_response(error)

    return success_response(submission.to_dict(), '提交成功')


@submission_bp.route('/<int:submission_id>/resubmit', methods=['POST'])
@login_required
def resubmit(submission_id):
    """重新提交（创建新版本）"""
    data = request.form.to_dict() if request.form else {}
    files = request.files.getlist('files') if request.files else None

    submission, error = SubmissionService.resubmit(submission_id, data=data, files=files)
    if error:
        return error_response(error)

    return success_response(submission.to_dict(), '重新提交成功', code=201)


@submission_bp.route('/<int:submission_id>', methods=['PUT'])
@login_required
def update_submission(submission_id):
    """更新提交（仅草稿）"""
    data = request.get_json() or {}
    submission, error = SubmissionService.update_submission(submission_id, data)
    if error:
        return error_response(error)

    return success_response(submission.to_dict(), '更新成功')


@submission_bp.route('/<int:submission_id>', methods=['DELETE'])
@login_required
def delete_submission(submission_id):
    """删除提交"""
    result, error = SubmissionService.delete_submission(submission_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


@submission_bp.route('/files/<int:file_id>', methods=['DELETE'])
@login_required
def delete_file(file_id):
    """删除提交文件"""
    result, error = SubmissionService.delete_submission_file(file_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='文件删除成功')


@submission_bp.route('/stats/<int:assignment_id>', methods=['GET'])
@login_required
def get_submission_stats(assignment_id):
    """获取提交统计"""
    stats, error = SubmissionService.get_submission_stats(assignment_id)
    if error:
        return error_response(error, code=404)

    return success_response(stats)
