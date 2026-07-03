"""通知服务"""

from datetime import datetime

from models.database import db
from models.notification import Notification, NotificationType


class NotificationService:
    """通知业务逻辑"""

    @staticmethod
    def create_notification(data):
        """创建通知"""
        try:
            ntype = NotificationType(data.get('notification_type', 'system'))
        except ValueError:
            ntype = NotificationType.SYSTEM

        notification = Notification(
            recipient_id=data['recipient_id'],
            sender_id=data.get('sender_id'),
            title=data['title'],
            content=data['content'],
            notification_type=ntype,
            related_id=data.get('related_id'),
            related_type=data.get('related_type'),
        )
        db.session.add(notification)
        db.session.commit()
        return notification, None

    @staticmethod
    def send_system_notification(recipient_id, title, content, related_id=None,
                                 related_type=None):
        """发送系统通知"""
        return NotificationService.create_notification({
            'recipient_id': recipient_id,
            'title': title,
            'content': content,
            'notification_type': 'system',
            'related_id': related_id,
            'related_type': related_type,
        })

    @staticmethod
    def send_batch_notification(recipient_ids, title, content, sender_id=None,
                                notification_type='system', related_id=None,
                                related_type=None):
        """批量发送通知"""
        notifications = []
        for rid in recipient_ids:
            notification = Notification(
                recipient_id=rid,
                sender_id=sender_id,
                title=title,
                content=content,
                notification_type=NotificationType(notification_type),
                related_id=related_id,
                related_type=related_type,
            )
            db.session.add(notification)
            notifications.append(notification)

        db.session.commit()
        return notifications

    @staticmethod
    def get_notifications(recipient_id=None, is_read=None,
                          notification_type=None, page=1, page_size=20):
        """获取通知列表"""
        query = Notification.query

        if recipient_id:
            query = query.filter_by(recipient_id=recipient_id)
        if is_read is not None:
            query = query.filter_by(is_read=is_read)
        if notification_type:
            try:
                ntype = NotificationType(notification_type)
                query = query.filter_by(notification_type=ntype)
            except ValueError:
                pass

        total = query.count()
        notifications = query.order_by(Notification.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return [n.to_dict() for n in notifications], total

    @staticmethod
    def mark_as_read(notification_id):
        """标记通知为已读"""
        notification = db.session.get(Notification, notification_id)
        if not notification:
            return None, '通知不存在'

        notification.is_read = True
        notification.read_at = datetime.now()
        db.session.commit()
        return notification, None

    @staticmethod
    def mark_all_as_read(recipient_id):
        """标记所有通知为已读"""
        Notification.query.filter_by(
            recipient_id=recipient_id, is_read=False
        ).update({
            'is_read': True,
            'read_at': datetime.now(),
        })
        db.session.commit()
        return True, None

    @staticmethod
    def delete_notification(notification_id):
        """删除通知"""
        notification = db.session.get(Notification, notification_id)
        if not notification:
            return None, '通知不存在'

        db.session.delete(notification)
        db.session.commit()
        return True, None

    @staticmethod
    def get_unread_count(recipient_id):
        """获取未读通知数量"""
        count = Notification.query.filter_by(
            recipient_id=recipient_id, is_read=False
        ).count()
        return count
