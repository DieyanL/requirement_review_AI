"""课程模型"""

from datetime import datetime

from .database import db


class Course(db.Model):
    """课程表"""
    __tablename__ = 'courses'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(30), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    semester_id = db.Column(db.Integer, db.ForeignKey('semesters.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    credits = db.Column(db.Float, default=0.0, nullable=False)
    max_students = db.Column(db.Integer, default=0, comment='0表示不限制')
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    # 关系
    semester = db.relationship('Semester', back_populates='courses')
    teacher = db.relationship('User', back_populates='taught_courses')
    enrollments = db.relationship('CourseEnrollment', back_populates='course', lazy='dynamic')
    projects = db.relationship('Project', back_populates='course', lazy='dynamic')
    assignments = db.relationship('Assignment', back_populates='course', lazy='dynamic')
    groups = db.relationship('Group', back_populates='course', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description,
            'semester_id': self.semester_id,
            'teacher_id': self.teacher_id,
            'teacher_name': self.teacher.real_name if self.teacher else None,
            'credits': self.credits,
            'max_students': self.max_students,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def to_brief(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'teacher_name': self.teacher.real_name if self.teacher else None,
            'semester_name': self.semester.name if self.semester else None,
        }

    def __repr__(self):
        return f'<Course {self.code} - {self.name}>'


class CourseEnrollment(db.Model):
    """选课关系表"""
    __tablename__ = 'course_enrollments'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=datetime.now, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    # 关系
    course = db.relationship('Course', back_populates='enrollments')
    student = db.relationship('User', back_populates='enrollments')

    __table_args__ = (
        db.UniqueConstraint('course_id', 'student_id', name='uq_course_student'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'course_id': self.course_id,
            'student_id': self.student_id,
            'student_name': self.student.real_name if self.student else None,
            'student_no': self.student.student_id if self.student else None,
            'enrolled_at': self.enrolled_at.isoformat() if self.enrolled_at else None,
            'is_active': self.is_active,
        }

    def __repr__(self):
        return f'<CourseEnrollment course={self.course_id} student={self.student_id}>'
