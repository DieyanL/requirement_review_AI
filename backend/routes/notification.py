"""通知路由"""

from flask import Blueprint, request

from services.notification_service import NotificationService
from utils.response import success_response, error_response, paginated_response
from utils.auth import login_required, role_required, get_current_user
from utils.validators import validate_request

notification_bp = Blueprint('notification', __name__)


@notification_bp.route('', methods=['GET'])
@login_required
def get_notifications():
    """获取通知列表"""
    is_read = request.args.get('is_read')
    if is_read is not None:
        is_read = is_read.lower() == 'true'
    notification_type = request.args.get('notification_type')
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)

    user = get_current_user()

    notifications, total = NotificationService.get_notifications(
        recipient_id=user.id, is_read=is_read,
        notification_type=notification_type, page=page, page_size=page_size
    )
    return paginated_response(notifications, total, page, page_size)


@notification_bp.route('/unread-count', methods=['GET'])
@login_required
def get_unread_count():
    """获取未读通知数量"""
    user = get_current_user()
    count = NotificationService.get_unread_count(user.id)
    return success_response({'count': count})


@notification_bp.route('/<int:notification_id>/read', methods=['POST'])
@login_required
def mark_as_read(notification_id):
    """标记通知为已读"""
    notification, error = NotificationService.mark_as_read(notification_id)
    if error:
        return error_response(error, code=404)

    return success_response(notification.to_dict(), '已标记为已读')


@notification_bp.route('/read-all', methods=['POST'])
@login_required
def mark_all_as_read():
    """标记所有通知为已读"""
    user = get_current_user()
    result, error = NotificationService.mark_all_as_read(user.id)
    if error:
        return error_response(error)

    return success_response(message='已全部标记为已读')


@notification_bp.route('/<int:notification_id>', methods=['DELETE'])
@login_required
def delete_notification(notification_id):
    """删除通知"""
    result, error = NotificationService.delete_notification(notification_id)
    if error:
        return error_response(error, code=404)

    return success_response(message='删除成功')


@notification_bp.route('/send', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def send_notification():
    """发送通知"""
    data = request.get_json() or {}

    valid, err = validate_request(data, {
        'recipient_id': {'required': True},
        'title': {'required': True, 'type': str},
        'content': {'required': True, 'type': str},
    })
    if not valid:
        return error_response(err)

    user = get_current_user()
    data['sender_id'] = user.id

    notification, error = NotificationService.create_notification(data)
    if error:
        return error_response(error)

    return success_response(notification.to_dict(), '发送成功', code=201)


@notification_bp.route('/send-batch', methods=['POST'])
@login_required
@role_required('teacher', 'admin')
def send_batch_notification():
    """批量发送通知"""
    data = request.get_json() or {}

    if not data.get('recipient_ids') or not isinstance(data['recipient_ids'], list):
        return error_response('缺少接收人ID列表')

    user = get_current_user()

    notifications = NotificationService.send_batch_notification(
        recipient_ids=data['recipient_ids'],
        title=data.get('title', '系统通知'),
        content=data.get('content', ''),
        sender_id=user.id,
        notification_type=data.get('notification_type', 'system'),
        related_id=data.get('related_id'),
        related_type=data.get('related_type'),
    )

    return success_response(
        [n.to_dict() for n in notifications],
        f'成功发送{len(notifications)}条通知',
        code=201
    )
