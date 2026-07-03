"""评分路由"""

from flask import Blueprint, request

from services.score_service import ScoreService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, role_required, get_current_user
from utils.validators import validate_request

score_bp = Blueprint('score', __name__)


# ==================== 评分维度管理 ====================

@score_bp.route('/dimensions', methods=['GET'])
@login_required
def get_dimensions():
    """获取评分维度列表"""
    score_type = request.args.get('score_type')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 50, type=int)

    items, total = ScoreService.get_dimensions(
        score_type=score_type, page=page, page_size=page_size
    )
    return paginated_response(items, total, page, page_size)


@score_bp.route('/dimensions', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def create_dimension():
    """创建评分维度"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'name': {'required': True, 'type': str},
        'score_type': {'required': True, 'type': str},
    })
    if not valid:
        return error_response(err)

    dimension, error = ScoreService.create_dimension(data)
    if error:
        return error_response(error)

    return success_response(dimension.to_dict(), '创建成功', code=201)


@score_bp.route('/dimensions/<int:dimension_id>', methods=['PUT'])
@login_required
@role_required('teacher', 'admin')
def update_dimension(dimension_id):
    """更新评分维度"""
    data = request.get_json() or {}
    dimension, error = ScoreService.update_dimension(dimension_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(dimension.to_dict(), '更新成功')


@score_bp.route('/dimensions/<int:dimension_id>', methods=['DELETE'])
@login_required
@role_required('teacher', 'admin')
def delete_dimension(dimension_id):
    """删除评分维度"""
    result, error = ScoreService.delete_dimension(dimension_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


# ==================== 组长评分 ====================

@score_bp.route('/leader', methods=['POST'])
@login_required
@role_required('student')
def submit_leader_score():
    """提交组长评分"""
    data = request.get_json() or {}

    if isinstance(data, list):
        results, error = ScoreService.batch_submit_leader_scores(data)
        if error:
            return error_response(error)
        return success_response([r.to_dict() for r in results], '批量提交成功', code=201)

    user = get_current_user()
    data['scorer_id'] = user.id

    score, error = ScoreService.submit_leader_score(data)
    if error:
        return error_response(error)

    return success_response(score.to_dict(), '提交成功', code=201)


@score_bp.route('/leader', methods=['GET'])
@login_required
def get_leader_scores():
    """获取组长评分列表"""
    group_id = request.args.get('group_id', type=int)
    target_id = request.args.get('target_id', type=int)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    scores, total = ScoreService.get_leader_scores(
        group_id=group_id, target_id=target_id, page=page, page_size=page_size
    )
    return paginated_response(scores, total, page, page_size)


# ==================== 组员互评 ====================

@score_bp.route('/peer', methods=['POST'])
@login_required
@role_required('student')
def submit_peer_review():
    """提交组员互评"""
    data = request.get_json() or {}

    if isinstance(data, list):
        results, error = ScoreService.batch_submit_peer_reviews(data)
        if error:
            return error_response(error)
        return success_response([r.to_dict() for r in results], '批量提交成功', code=201)

    user = get_current_user()
    data['reviewer_id'] = user.id

    review, error = ScoreService.submit_peer_review(data)
    if error:
        return error_response(error)

    return success_response(review.to_dict(), '提交成功', code=201)


@score_bp.route('/peer', methods=['GET'])
@login_required
def get_peer_reviews():
    """获取组员互评列表"""
    group_id = request.args.get('group_id', type=int)
    target_id = request.args.get('target_id', type=int)
    reviewer_id = request.args.get('reviewer_id', type=int)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    reviews, total = ScoreService.get_peer_reviews(
        group_id=group_id, target_id=target_id,
        reviewer_id=reviewer_id, page=page, page_size=page_size
    )
    return paginated_response(reviews, total, page, page_size)


# ==================== 教师评分 ====================

@score_bp.route('/teacher', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def submit_teacher_score():
    """提交教师评分"""
    data = request.get_json() or {}

    if isinstance(data, list):
        results, error = ScoreService.batch_submit_teacher_scores(data)
        if error:
            return error_response(error)
        return success_response([r.to_dict() for r in results], '批量提交成功', code=201)

    user = get_current_user()
    data['teacher_id'] = user.id

    score, error = ScoreService.submit_teacher_score(data)
    if error:
        return error_response(error)

    return success_response(score.to_dict(), '提交成功', code=201)


@score_bp.route('/teacher', methods=['GET'])
@login_required
def get_teacher_scores():
    """获取教师评分列表"""
    submission_id = request.args.get('submission_id', type=int)
    teacher_id = request.args.get('teacher_id', type=int)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    scores, total = ScoreService.get_teacher_scores(
        submission_id=submission_id, teacher_id=teacher_id,
        page=page, page_size=page_size
    )
    return paginated_response(scores, total, page, page_size)


# ==================== 最终成绩 ====================

@score_bp.route('/final/calculate', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def calculate_final_score():
    """计算最终成绩"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'student_id': {'required': True},
        'project_id': {'required': True},
        'course_id': {'required': True},
    })
    if not valid:
        return error_response(err)

    final, error = ScoreService.calculate_final_score(
        data['student_id'], data['project_id'], data['course_id']
    )
    if error:
        return error_response(error)

    return success_response(final.to_dict(), '计算成功')


@score_bp.route('/final', methods=['GET'])
@login_required
def get_final_scores():
    """获取最终成绩列表"""
    project_id = request.args.get('project_id', type=int)
    student_id = request.args.get('student_id', type=int)
    course_id = request.args.get('course_id', type=int)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    scores, total = ScoreService.get_final_scores(
        project_id=project_id, student_id=student_id,
        course_id=course_id, page=page, page_size=page_size
    )
    return paginated_response(scores, total, page, page_size)
