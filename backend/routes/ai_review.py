"""AI智能评改路由"""

from flask import Blueprint, request

from services.ai_review_service import AIReviewService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, role_required, get_current_user
from utils.validators import validate_request
from models.assignment import AssignmentType

ai_review_bp = Blueprint('ai_review', __name__)


# ==================== 配置管理 ====================

@ai_review_bp.route('/configs', methods=['GET'])
@login_required
def get_configs():
    """获取AI评分配置列表"""
    assignment_type = request.args.get('assignment_type')
    teacher_id = request.args.get('teacher_id', type=int)
    course_id = request.args.get('course_id', type=int)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    configs, total = AIReviewService.get_configs(
        assignment_type=assignment_type,
        teacher_id=teacher_id,
        course_id=course_id,
        page=page,
        page_size=page_size
    )
    return paginated_response(configs, total, page, page_size)


@ai_review_bp.route('/configs', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def create_config():
    """创建AI评分配置"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'name': {'required': True, 'type': str},
        'assignment_type': {'required': True, 'type': str},
        'course_id': {'required': True, 'type': int},
    })
    if not valid:
        return error_response(err)

    # 验证作业类型枚举值
    try:
        assignment_type = AssignmentType(data['assignment_type'])
    except ValueError:
        valid_types = [t.value for t in AssignmentType]
        return error_response(f'无效的作业类型，有效值: {valid_types}')

    user = get_current_user()
    config, error = AIReviewService.create_config({
        'name': data['name'],
        'assignment_type': assignment_type,
        'teacher_id': user.id,
        'course_id': data['course_id'],
        'is_enabled': data.get('is_enabled', True),
        'total_score': data.get('total_score', 100.0),
        'description': data.get('description'),
    })
    if error:
        return error_response(error)

    return success_response(config.to_dict(), 'AI评分配置创建成功', code=201)


@ai_review_bp.route('/configs/<int:config_id>', methods=['GET'])
@login_required
def get_config_detail(config_id):
    """获取AI评分配置详情（含评分点列表）"""
    config, error = AIReviewService.get_config_detail(config_id)
    if error:
        return error_response(error, code=404)

    return success_response(config)


@ai_review_bp.route('/configs/<int:config_id>', methods=['PUT'])
@login_required
@role_required('teacher', 'admin')
def update_config(config_id):
    """更新AI评分配置"""
    data = request.get_json() or {}

    config, error = AIReviewService.update_config(config_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(config.to_dict(), '更新成功')


@ai_review_bp.route('/configs/<int:config_id>', methods=['DELETE'])
@login_required
@role_required('teacher', 'admin')
def delete_config(config_id):
    """删除AI评分配置"""
    result, error = AIReviewService.delete_config(config_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


# ==================== 评分点管理 ====================

@ai_review_bp.route('/configs/<int:config_id>/items', methods=['GET'])
@login_required
def get_rubric_items(config_id):
    """获取评分点列表"""
    config, error = AIReviewService.get_config_detail(config_id)
    if error:
        return error_response(error, code=404)

    return success_response(config.get('rubric_items', []))


@ai_review_bp.route('/configs/<int:config_id>/items', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def add_rubric_item(config_id):
    """添加评分点"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'name': {'required': True, 'type': str},
        'weight': {'required': True, 'type': (int, float)},
    })
    if not valid:
        return error_response(err)

    item, error = AIReviewService.add_rubric_item(config_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(item.to_dict(), '评分点添加成功', code=201)


@ai_review_bp.route('/items/<int:item_id>', methods=['PUT'])
@login_required
@role_required('teacher', 'admin')
def update_rubric_item(item_id):
    """更新评分点"""
    data = request.get_json() or {}

    item, error = AIReviewService.update_rubric_item(item_id, data)
    if error:
        return error_response(error, code=404)

    return success_response(item.to_dict(), '评分点更新成功')


@ai_review_bp.route('/items/<int:item_id>', methods=['DELETE'])
@login_required
@role_required('teacher', 'admin')
def delete_rubric_item(item_id):
    """删除评分点"""
    result, error = AIReviewService.delete_rubric_item(item_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


@ai_review_bp.route('/configs/<int:config_id>/validate', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def validate_weights(config_id):
    """验证评分点权重"""
    is_valid, data = AIReviewService.validate_weights(config_id)
    if not isinstance(data, dict):
        return error_response(data)

    return success_response(data, '权重验证完成')


# ==================== AI评阅执行 ====================

@ai_review_bp.route('/execute/<int:submission_id>', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def execute_review(submission_id):
    """执行AI评阅"""
    data = request.get_json() or {}
    config_id = data.get('config_id')

    result, error = AIReviewService.execute_ai_review(submission_id, config_id)
    if error:
        return error_response(error)

    return success_response(
        result.to_dict(include_details=True),
        f'AI评阅完成，总分: {result.total_score}',
        code=201
    )


@ai_review_bp.route('/batch-execute', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def batch_execute_review():
    """批量AI评阅"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'submission_ids': {'required': True, 'type': list},
    })
    if not valid:
        return error_response(err)

    submission_ids = data['submission_ids']
    config_id = data.get('config_id')

    result, error = AIReviewService.batch_review(submission_ids, config_id)
    if error:
        return error_response(error)

    return success_response(result, '批量评阅完成', code=201)


# ==================== 结果查询 ====================

@ai_review_bp.route('/results/<int:submission_id>', methods=['GET'])
@login_required
def get_review_result(submission_id):
    """获取某次提交的AI评阅结果"""
    result, error = AIReviewService.get_review_result(submission_id)
    if error:
        return error_response(error, code=404)

    return success_response(result)


@ai_review_bp.route('/results', methods=['GET'])
@login_required
def get_review_results():
    """获取AI评阅结果列表"""
    assignment_id = request.args.get('assignment_id', type=int)
    course_id = request.args.get('course_id', type=int)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    results, total = AIReviewService.get_review_results(
        assignment_id=assignment_id,
        course_id=course_id,
        page=page,
        page_size=page_size
    )
    return paginated_response(results, total, page, page_size)


@ai_review_bp.route('/results/<int:result_id>/adopt', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def adopt_ai_score(result_id):
    """教师采纳AI评分"""
    user = get_current_user()
    result, error = AIReviewService.adopt_ai_score(result_id, user.id)
    if error:
        return error_response(error)

    return success_response(result, 'AI评分已采纳，已生成教师评分记录')
