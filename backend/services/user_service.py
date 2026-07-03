"""用户服务"""

from datetime import datetime

from werkzeug.security import generate_password_hash, check_password_hash

from models.database import db
from models.user import User, UserRole
from utils.auth import create_access_token, create_refresh_token


class UserService:
    """用户业务逻辑"""

    @staticmethod
    def create_user(data):
        """创建用户"""
        if User.query.filter_by(username=data['username']).first():
            return None, '用户名已存在'

        if data.get('email') and User.query.filter_by(email=data['email']).first():
            return None, '邮箱已存在'

        if data.get('student_id') and User.query.filter_by(student_id=data['student_id']).first():
            return None, '学号已存在'

        try:
            role = UserRole(data.get('role', 'student'))
        except ValueError:
            return None, '无效的角色类型'

        user = User(
            username=data['username'],
            password_hash=generate_password_hash(data['password']),
            real_name=data['real_name'],
            email=data.get('email'),
            phone=data.get('phone'),
            role=role,
            student_id=data.get('student_id'),
            teacher_id=data.get('teacher_id'),
        )
        db.session.add(user)
        db.session.commit()
        return user, None

    @staticmethod
    def authenticate(username, password):
        """用户认证"""
        user = User.query.filter_by(username=username).first()
        if not user:
            return None, '用户名或密码错误'

        if not user.is_active:
            return None, '账户已被禁用'

        if not check_password_hash(user.password_hash, password):
            return None, '用户名或密码错误'

        role_value = user.role.value if user.role else 'student'
        access_token = create_access_token(user.id, role_value)
        refresh_token = create_refresh_token(user.id, role_value)

        return {
            'user': user.to_dict(),
            'access_token': access_token,
            'refresh_token': refresh_token,
        }, None

    @staticmethod
    def refresh_token(token):
        """刷新令牌"""
        from utils.auth import decode_token
        payload = decode_token(token)
        if not payload or payload.get('type') != 'refresh':
            return None, '无效的刷新令牌'

        user = db.session.get(User, payload.get('user_id'))
        if not user or not user.is_active:
            return None, '用户不存在或已禁用'

        role_value = user.role.value if user.role else 'student'
        access_token = create_access_token(user.id, role_value)
        refresh_token = create_refresh_token(user.id, role_value)

        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
        }, None

    @staticmethod
    def get_user_by_id(user_id):
        """根据ID获取用户"""
        return db.session.get(User, user_id)

    @staticmethod
    def get_users(role=None, keyword=None, page=1, page_size=20):
        """获取用户列表"""
        query = User.query.filter_by(is_active=True)

        if role:
            try:
                query = query.filter_by(role=UserRole(role))
            except ValueError:
                pass

        if keyword:
            keyword_filter = f'%{keyword}%'
            query = query.filter(
                db.or_(
                    User.username.like(keyword_filter),
                    User.real_name.like(keyword_filter),
                    User.student_id.like(keyword_filter),
                    User.email.like(keyword_filter),
                )
            )

        total = query.count()
        users = query.order_by(User.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return [u.to_dict() for u in users], total

    @staticmethod
    def update_user(user_id, data):
        """更新用户信息"""
        user = db.session.get(User, user_id)
        if not user:
            return None, '用户不存在'

        # 不允许通过此接口修改角色和密码
        allowed_fields = ['real_name', 'email', 'phone', 'avatar_url', 'is_active']
        for field in allowed_fields:
            if field in data:
                setattr(user, field, data[field])

        user.updated_at = datetime.now()
        db.session.commit()
        return user, None

    @staticmethod
    def change_password(user_id, old_password, new_password):
        """修改密码"""
        user = db.session.get(User, user_id)
        if not user:
            return None, '用户不存在'

        if not check_password_hash(user.password_hash, old_password):
            return None, '原密码错误'

        if len(new_password) < 6:
            return None, '新密码长度不能少于6位'

        user.password_hash = generate_password_hash(new_password)
        user.updated_at = datetime.now()
        db.session.commit()
        return user, None

    @staticmethod
    def reset_password(user_id, new_password):
        """重置密码（管理员操作）"""
        user = db.session.get(User, user_id)
        if not user:
            return None, '用户不存在'

        user.password_hash = generate_password_hash(new_password)
        user.updated_at = datetime.now()
        db.session.commit()
        return user, None

    @staticmethod
    def delete_user(user_id):
        """删除用户（软删除）"""
        user = db.session.get(User, user_id)
        if not user:
            return None, '用户不存在'

        user.is_active = False
        user.updated_at = datetime.now()
        db.session.commit()
        return user, None
