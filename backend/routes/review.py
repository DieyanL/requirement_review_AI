"""评阅路由"""

from flask import Blueprint, request

from services.review_service import ReviewService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, role_required, get_current_user
from utils.validators import validate_request

review_bp = Blueprint('review', __name__)


@review_bp.route('', methods=['GET'])
@login_required
def get_reviews():
    """获取评阅列表"""
    submission_id = request.args.get('submission_id', type=int)
    assignment_id = request.args.get('assignment_id', type=int)
    reviewer_id = request.args.get('reviewer_id', type=int)
    is_completed = request.args.get('is_completed')
    if is_completed is not None:
        is_completed = is_completed.lower() == 'true'
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    reviews, total = ReviewService.get_reviews(
        submission_id=submission_id, assignment_id=assignment_id,
        reviewer_id=reviewer_id, is_completed=is_completed,
        page=page, page_size=page_size
    )
    return paginated_response(reviews, total, page, page_size)


@review_bp.route('/<int:review_id>', methods=['GET'])
@login_required
def get_review(review_id):
    """获取评阅详情"""
    review = ReviewService.get_review_by_id(review_id)
    if not review:
        return error_response('评阅不存在', code=404)

    return success_response(review.to_dict())


@review_bp.route('', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def create_review():
    """创建评阅"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'submission_id': {'required': True},
        'assignment_id': {'required': True},
    })
    if not valid:
        return error_response(err)

    user = get_current_user()
    data['reviewer_id'] = user.id

    review, error = ReviewService.create_review(data)
    if error:
        return error_response(error)

    return success_response(review.to_dict(), '创建成功', code=201)


@review_bp.route('/<int:review_id>', methods=['PUT'])
@login_required
def update_review(review_id):
    """更新评阅"""
    data = request.get_json() or {}
    review, error = ReviewService.update_review(review_id, data)
    if error:
        return error_response(error)

    return success_response(review.to_dict(), '更新成功')


@review_bp.route('/<int:review_id>/complete', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def complete_review(review_id):
    """完成评阅"""
    data = request.get_json() or {}
    review, error = ReviewService.complete_review(review_id, data)
    if error:
        return error_response(error)

    return success_response(review.to_dict(), '评阅完成')


@review_bp.route('/<int:review_id>', methods=['DELETE'])
@login_required
@role_required('teacher', 'admin')
def delete_review(review_id):
    """删除评阅"""
    result, error = ReviewService.delete_review(review_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


# ==================== 评阅评论 ====================

@review_bp.route('/<int:review_id>/comments', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def add_comment(review_id):
    """添加评阅评论"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'content': {'required': True, 'type': str},
    })
    if not valid:
        return error_response(err)

    comment, error = ReviewService.add_comment(review_id, data)
    if error:
        return error_response(error)

    return success_response(comment.to_dict(), '评论添加成功', code=201)


@review_bp.route('/comments/<int:comment_id>', methods=['PUT'])
@login_required
@role_required('teacher', 'admin')
def update_comment(comment_id):
    """更新评阅评论"""
    data = request.get_json() or {}
    comment, error = ReviewService.update_comment(comment_id, data)
    if error:
        return error_response(error)

    return success_response(comment.to_dict(), '更新成功')


@review_bp.route('/comments/<int:comment_id>', methods=['DELETE'])
@login_required
@role_required('teacher', 'admin')
def delete_comment(comment_id):
    """删除评阅评论"""
    result, error = ReviewService.delete_comment(comment_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


@review_bp.route('/stats/<int:assignment_id>', methods=['GET'])
@login_required
def get_review_stats(assignment_id):
    """获取评阅统计"""
    stats, error = ReviewService.get_review_stats(assignment_id)
    if error:
        return error_response(error, code=404)

    return success_response(stats)
