-- =====================================================
-- 需求分析课程作业提交及在线评改系统 - 数据库初始化脚本
-- 数据库: MySQL 5.7+
-- 字符集: utf8mb4
-- =====================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS `bishe_system`
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE `bishe_system`;

-- =====================================================
-- 1. 用户表
-- =====================================================
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `username` VARCHAR(50) NOT NULL UNIQUE,
  `password_hash` VARCHAR(255) NOT NULL,
  `real_name` VARCHAR(50) NOT NULL,
  `email` VARCHAR(100) UNIQUE,
  `phone` VARCHAR(20),
  `role` ENUM('student', 'teacher', 'admin') NOT NULL DEFAULT 'student',
  `student_id` VARCHAR(30) UNIQUE,
  `teacher_id` VARCHAR(30) UNIQUE,
  `avatar_url` VARCHAR(500),
  `is_active` BOOLEAN NOT NULL DEFAULT TRUE,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX `idx_username` (`username`),
  INDEX `idx_student_id` (`student_id`),
  INDEX `idx_role` (`role`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 2. 学期表
-- =====================================================
DROP TABLE IF EXISTS `semesters`;
CREATE TABLE `semesters` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(50) NOT NULL UNIQUE,
  `academic_year` VARCHAR(20) NOT NULL,
  `term_order` INT NOT NULL COMMENT '1=上学期 2=下学期 3=暑期',
  `start_date` DATE NOT NULL,
  `end_date` DATE NOT NULL,
  `is_current` BOOLEAN NOT NULL DEFAULT FALSE,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 3. 课程表
-- =====================================================
DROP TABLE IF EXISTS `courses`;
CREATE TABLE `courses` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(100) NOT NULL,
  `code` VARCHAR(30) NOT NULL UNIQUE,
  `description` TEXT,
  `semester_id` INT NOT NULL,
  `teacher_id` INT NOT NULL,
  `credits` FLOAT NOT NULL DEFAULT 0.0,
  `max_students` INT NOT NULL DEFAULT 0 COMMENT '0表示不限制',
  `is_active` BOOLEAN NOT NULL DEFAULT TRUE,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX `idx_code` (`code`),
  INDEX `idx_semester` (`semester_id`),
  INDEX `idx_teacher` (`teacher_id`),
  FOREIGN KEY (`semester_id`) REFERENCES `semesters`(`id`),
  FOREIGN KEY (`teacher_id`) REFERENCES `users`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 4. 选课关系表
-- =====================================================
DROP TABLE IF EXISTS `course_enrollments`;
CREATE TABLE `course_enrollments` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `course_id` INT NOT NULL,
  `student_id` INT NOT NULL,
  `enrolled_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `is_active` BOOLEAN NOT NULL DEFAULT TRUE,
  UNIQUE KEY `uq_course_student` (`course_id`, `student_id`),
  FOREIGN KEY (`course_id`) REFERENCES `courses`(`id`),
  FOREIGN KEY (`student_id`) REFERENCES `users`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 5. 分组表
-- =====================================================
DROP TABLE IF EXISTS `groups`;
CREATE TABLE `groups` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(100) NOT NULL,
  `course_id` INT NOT NULL,
  `description` TEXT,
  `max_members` INT NOT NULL DEFAULT 6,
  `is_active` BOOLEAN NOT NULL DEFAULT TRUE,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (`course_id`) REFERENCES `courses`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 6. 分组成员表
-- =====================================================
DROP TABLE IF EXISTS `group_members`;
CREATE TABLE `group_members` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `group_id` INT NOT NULL,
  `user_id` INT NOT NULL,
  `role` ENUM('leader', 'member') NOT NULL DEFAULT 'member',
  `joined_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uq_group_user` (`group_id`, `user_id`),
  FOREIGN KEY (`group_id`) REFERENCES `groups`(`id`),
  FOREIGN KEY (`user_id`) REFERENCES `users`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 7. 项目表
-- =====================================================
DROP TABLE IF EXISTS `projects`;
CREATE TABLE `projects` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(200) NOT NULL,
  `description` TEXT,
  `course_id` INT NOT NULL,
  `group_id` INT,
  `status` VARCHAR(20) NOT NULL DEFAULT 'active' COMMENT 'active/inactive/completed',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (`course_id`) REFERENCES `courses`(`id`),
  FOREIGN KEY (`group_id`) REFERENCES `groups`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 8. 功能点表
-- =====================================================
DROP TABLE IF EXISTS `feature_points`;
CREATE TABLE `feature_points` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(200) NOT NULL,
  `description` TEXT,
  `category` VARCHAR(50),
  `priority` INT NOT NULL DEFAULT 0 COMMENT '0=普通 1=重要 2=核心',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 9. 创新点表
-- =====================================================
DROP TABLE IF EXISTS `innovation_points`;
CREATE TABLE `innovation_points` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(200) NOT NULL,
  `description` TEXT,
  `category` VARCHAR(50),
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 10. 项目-功能点关联表
-- =====================================================
DROP TABLE IF EXISTS `project_features`;
CREATE TABLE `project_features` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `project_id` INT NOT NULL,
  `feature_point_id` INT NOT NULL,
  `custom_description` TEXT,
  `implementation_status` VARCHAR(20) NOT NULL DEFAULT 'pending' COMMENT 'pending/in_progress/completed',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uq_project_feature` (`project_id`, `feature_point_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`feature_point_id`) REFERENCES `feature_points`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 11. 项目-创新点关联表
-- =====================================================
DROP TABLE IF EXISTS `project_innovations`;
CREATE TABLE `project_innovations` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `project_id` INT NOT NULL,
  `innovation_point_id` INT NOT NULL,
  `custom_description` TEXT,
  `implementation_status` VARCHAR(20) NOT NULL DEFAULT 'pending' COMMENT 'pending/in_progress/completed',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY `uq_project_innovation` (`project_id`, `innovation_point_id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects`(`id`) ON DELETE CASCADE,
  FOREIGN KEY (`innovation_point_id`) REFERENCES `innovation_points`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 12. 作业表
-- =====================================================
DROP TABLE IF EXISTS `assignments`;
CREATE TABLE `assignments` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `title` VARCHAR(200) NOT NULL,
  `description` TEXT,
  `course_id` INT NOT NULL,
  `assignment_type` ENUM('vision_scope', 'use_case', 'prototype', 'srs') NOT NULL,
  `max_score` FLOAT NOT NULL DEFAULT 100.0,
  `weight` FLOAT NOT NULL DEFAULT 25.0 COMMENT '在总成绩中的权重%',
  `due_date` DATETIME NOT NULL,
  `allow_late_submission` BOOLEAN NOT NULL DEFAULT FALSE,
  `late_penalty` FLOAT NOT NULL DEFAULT 10.0 COMMENT '迟交扣分比例%',
  `template_file` VARCHAR(500),
  `status` VARCHAR(20) NOT NULL DEFAULT 'draft' COMMENT 'draft/published/closed',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (`course_id`) REFERENCES `courses`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 13. 提交表
-- =====================================================
DROP TABLE IF EXISTS `submissions`;
CREATE TABLE `submissions` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `assignment_id` INT NOT NULL,
  `project_id` INT NOT NULL,
  `student_id` INT NOT NULL,
  `title` VARCHAR(200) NOT NULL,
  `content` TEXT COMMENT '提交说明/文本内容',
  `status` ENUM('draft', 'submitted', 'reviewing', 'reviewed', 'returned') NOT NULL DEFAULT 'draft',
  `submit_time` DATETIME,
  `is_late` BOOLEAN NOT NULL DEFAULT FALSE,
  `version` INT NOT NULL DEFAULT 1 COMMENT '提交版本号',
  `total_score` FLOAT COMMENT '总得分',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (`assignment_id`) REFERENCES `assignments`(`id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects`(`id`),
  FOREIGN KEY (`student_id`) REFERENCES `users`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 14. 提交文件表
-- =====================================================
DROP TABLE IF EXISTS `submission_files`;
CREATE TABLE `submission_files` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `submission_id` INT NOT NULL,
  `filename` VARCHAR(255) NOT NULL,
  `original_filename` VARCHAR(255) NOT NULL,
  `file_path` VARCHAR(500) NOT NULL,
  `file_size` BIGINT NOT NULL,
  `file_type` VARCHAR(50),
  `upload_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`submission_id`) REFERENCES `submissions`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 15. 评阅表
-- =====================================================
DROP TABLE IF EXISTS `reviews`;
CREATE TABLE `reviews` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `submission_id` INT NOT NULL,
  `assignment_id` INT NOT NULL,
  `reviewer_id` INT NOT NULL,
  `score` FLOAT COMMENT '评阅分数',
  `content` TEXT COMMENT '总体评语',
  `is_completed` BOOLEAN NOT NULL DEFAULT FALSE,
  `review_time` DATETIME,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (`submission_id`) REFERENCES `submissions`(`id`),
  FOREIGN KEY (`assignment_id`) REFERENCES `assignments`(`id`),
  FOREIGN KEY (`reviewer_id`) REFERENCES `users`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 16. 评阅评论表
-- =====================================================
DROP TABLE IF EXISTS `review_comments`;
CREATE TABLE `review_comments` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `review_id` INT NOT NULL,
  `dimension` VARCHAR(100) COMMENT '评分维度',
  `line_number` INT COMMENT '行号（文档内联评论）',
  `content` TEXT NOT NULL,
  `score` FLOAT COMMENT '该维度分数',
  `max_score` FLOAT COMMENT '该维度满分',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`review_id`) REFERENCES `reviews`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 17. 评分维度表
-- =====================================================
DROP TABLE IF EXISTS `score_dimensions`;
CREATE TABLE `score_dimensions` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(100) NOT NULL,
  `description` TEXT,
  `max_score` FLOAT NOT NULL DEFAULT 100.0,
  `score_type` ENUM('group_leader', 'peer_review', 'teacher') NOT NULL,
  `weight` FLOAT NOT NULL DEFAULT 1.0 COMMENT '该维度权重',
  `sort_order` INT NOT NULL DEFAULT 0,
  `is_active` BOOLEAN NOT NULL DEFAULT TRUE,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 18. 组长评分表
-- =====================================================
DROP TABLE IF EXISTS `group_leader_scores`;
CREATE TABLE `group_leader_scores` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `group_id` INT NOT NULL,
  `scorer_id` INT NOT NULL COMMENT '组长ID',
  `target_id` INT NOT NULL COMMENT '被评分组员ID',
  `submission_id` INT,
  `dimension_id` INT,
  `score` FLOAT NOT NULL,
  `comment` TEXT,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (`group_id`) REFERENCES `groups`(`id`),
  FOREIGN KEY (`scorer_id`) REFERENCES `users`(`id`),
  FOREIGN KEY (`target_id`) REFERENCES `users`(`id`),
  FOREIGN KEY (`submission_id`) REFERENCES `submissions`(`id`),
  FOREIGN KEY (`dimension_id`) REFERENCES `score_dimensions`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 19. 组员互评表
-- =====================================================
DROP TABLE IF EXISTS `peer_reviews`;
CREATE TABLE `peer_reviews` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `group_id` INT NOT NULL,
  `reviewer_id` INT NOT NULL COMMENT '评分人',
  `target_id` INT NOT NULL COMMENT '被评分人',
  `submission_id` INT,
  `dimension_id` INT,
  `score` FLOAT NOT NULL,
  `comment` TEXT,
  `is_anonymous` BOOLEAN NOT NULL DEFAULT TRUE,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (`group_id`) REFERENCES `groups`(`id`),
  FOREIGN KEY (`reviewer_id`) REFERENCES `users`(`id`),
  FOREIGN KEY (`target_id`) REFERENCES `users`(`id`),
  FOREIGN KEY (`submission_id`) REFERENCES `submissions`(`id`),
  FOREIGN KEY (`dimension_id`) REFERENCES `score_dimensions`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 20. 教师评分表
-- =====================================================
DROP TABLE IF EXISTS `teacher_scores`;
CREATE TABLE `teacher_scores` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `submission_id` INT NOT NULL,
  `teacher_id` INT NOT NULL,
  `dimension_id` INT,
  `score` FLOAT NOT NULL,
  `comment` TEXT,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (`submission_id`) REFERENCES `submissions`(`id`),
  FOREIGN KEY (`teacher_id`) REFERENCES `users`(`id`),
  FOREIGN KEY (`dimension_id`) REFERENCES `score_dimensions`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 21. 最终成绩表
-- =====================================================
DROP TABLE IF EXISTS `final_scores`;
CREATE TABLE `final_scores` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `student_id` INT NOT NULL,
  `project_id` INT NOT NULL,
  `course_id` INT NOT NULL,
  `leader_score` FLOAT COMMENT '组长评分加权结果',
  `peer_score` FLOAT COMMENT '组员互评加权结果',
  `teacher_score` FLOAT COMMENT '教师评分加权结果',
  `total_score` FLOAT COMMENT '最终总分',
  `grade` VARCHAR(5) COMMENT '等级 A/B/C/D/F',
  `comment` TEXT,
  `calculated_at` DATETIME,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (`student_id`) REFERENCES `users`(`id`),
  FOREIGN KEY (`project_id`) REFERENCES `projects`(`id`),
  FOREIGN KEY (`course_id`) REFERENCES `courses`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 22. 通知表
-- =====================================================
DROP TABLE IF EXISTS `notifications`;
CREATE TABLE `notifications` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `recipient_id` INT NOT NULL,
  `sender_id` INT,
  `title` VARCHAR(200) NOT NULL,
  `content` TEXT NOT NULL,
  `notification_type` ENUM('system', 'assignment', 'submission', 'review', 'group', 'score', 'course') NOT NULL DEFAULT 'system',
  `is_read` BOOLEAN NOT NULL DEFAULT FALSE,
  `read_at` DATETIME,
  `related_id` INT COMMENT '关联业务ID',
  `related_type` VARCHAR(50) COMMENT '关联业务类型',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (`recipient_id`) REFERENCES `users`(`id`),
  FOREIGN KEY (`sender_id`) REFERENCES `users`(`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =====================================================
-- 初始化数据
-- =====================================================

-- 默认管理员账户 (密码: admin123456)
INSERT INTO `users` (`username`, `password_hash`, `real_name`, `email`, `role`)
VALUES ('admin', 'pbkdf2:sha256:600000$salt$hash', '系统管理员', 'admin@bishe.com', 'admin');

-- 默认评分维度
INSERT INTO `score_dimensions` (`name`, `description`, `max_score`, `score_type`, `weight`, `sort_order`) VALUES
('团队协作', '评估成员在团队中的协作能力、沟通能力和贡献度', 20, 'group_leader', 0.2, 1),
('任务完成度', '评估分配任务的完成质量和及时性', 30, 'group_leader', 0.3, 2),
('技术能力', '评估成员的技术水平和解决问题的能力', 25, 'group_leader', 0.25, 3),
('创新贡献', '评估成员在项目中的创新想法和贡献', 25, 'group_leader', 0.25, 4),
('参与积极性', '评估成员参与讨论和活动的积极性', 20, 'peer_review', 0.2, 5),
('协作配合度', '评估成员在合作中的配合度和支持度', 25, 'peer_review', 0.25, 6),
('任务质量', '评估成员完成任务的质量水平', 30, 'peer_review', 0.3, 7),
('沟通能力', '评估成员在团队中的沟通表达能力', 25, 'peer_review', 0.25, 8),
('文档完整性', '评估提交文档的完整性和规范性', 20, 'teacher', 0.2, 9),
('需求分析质量', '评估需求分析的深度和准确性', 30, 'teacher', 0.3, 10),
('设计合理性', '评估系统设计的合理性和可行性', 25, 'teacher', 0.25, 11),
('创新性', '评估项目的创新程度和特色', 25, 'teacher', 0.25, 12);
