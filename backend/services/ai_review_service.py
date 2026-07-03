"""AI智能评阅服务"""

import json
import re
from datetime import datetime

from models.database import db
from models.ai_review import (
    AIReviewConfig, AIRubricItem, AIReviewResult,
    AIReviewDetail, AIReviewStatus
)
from models.submission import Submission, SubmissionFile
from models.assignment import Assignment, AssignmentType
from models.score import TeacherScore


class AIReviewService:
    """AI评阅引擎 - 提供配置管理、AI评分执行、结果查询等功能"""

    # ===== 配置管理 =====

    @staticmethod
    def create_config(data):
        """创建AI评分配置"""
        # 检查同名方案
        existing = AIReviewConfig.query.filter_by(
            name=data['name'],
            course_id=data['course_id'],
            assignment_type=data['assignment_type']
        ).first()
        if existing:
            return None, '该课程下已存在同名同类型的AI评分配置'

        config = AIReviewConfig(
            name=data['name'],
            assignment_type=data['assignment_type'],
            teacher_id=data['teacher_id'],
            course_id=data['course_id'],
            is_enabled=data.get('is_enabled', True),
            total_score=data.get('total_score', 100.0),
            description=data.get('description'),
        )
        db.session.add(config)
        db.session.commit()
        return config, None

    @staticmethod
    def update_config(config_id, data):
        """更新AI评分配置"""
        config = db.session.get(AIReviewConfig, config_id)
        if not config:
            return None, 'AI评分配置不存在'

        updatable = [
            'name', 'is_enabled', 'total_score', 'description'
        ]
        for field in updatable:
            if field in data:
                setattr(config, field, data[field])

        config.updated_at = datetime.now()
        db.session.commit()
        return config, None

    @staticmethod
    def delete_config(config_id):
        """删除AI评分配置"""
        config = db.session.get(AIReviewConfig, config_id)
        if not config:
            return None, 'AI评分配置不存在'

        db.session.delete(config)
        db.session.commit()
        return True, None

    @staticmethod
    def get_configs(assignment_type=None, teacher_id=None, course_id=None,
                    page=1, page_size=20):
        """获取AI评分配置列表"""
        query = AIReviewConfig.query

        if assignment_type:
            query = query.filter_by(assignment_type=assignment_type)
        if teacher_id:
            query = query.filter_by(teacher_id=teacher_id)
        if course_id:
            query = query.filter_by(course_id=course_id)

        total = query.count()
        configs = query.order_by(
            AIReviewConfig.created_at.desc()
        ).offset((page - 1) * page_size).limit(page_size).all()

        return [c.to_dict() for c in configs], total

    @staticmethod
    def get_config_detail(config_id):
        """获取配置详情（含评分点列表）"""
        config = db.session.get(AIReviewConfig, config_id)
        if not config:
            return None, 'AI评分配置不存在'

        return config.to_dict(include_items=True), None

    # ===== 评分点管理 =====

    @staticmethod
    def add_rubric_item(config_id, data):
        """添加评分点"""
        config = db.session.get(AIReviewConfig, config_id)
        if not config:
            return None, 'AI评分配置不存在'

        # 计算当前最大排序值
        max_order = db.session.query(
            db.func.max(AIRubricItem.sort_order)
        ).filter_by(config_id=config_id).scalar() or 0

        item = AIRubricItem(
            config_id=config_id,
            name=data['name'],
            description=data.get('description'),
            max_score=data.get('max_score', 10.0),
            weight=data.get('weight', 0),
            keywords=json.dumps(data.get('keywords', []), ensure_ascii=False),
            regex_patterns=json.dumps(
                data.get('regex_patterns', []), ensure_ascii=False
            ),
            sort_order=data.get('sort_order', max_order + 1),
            min_word_count=data.get('min_word_count', 0),
            check_structure=data.get('check_structure', False),
            structure_keywords=json.dumps(
                data.get('structure_keywords', []), ensure_ascii=False
            ),
        )
        db.session.add(item)
        db.session.commit()
        return item, None

    @staticmethod
    def update_rubric_item(item_id, data):
        """更新评分点"""
        item = db.session.get(AIRubricItem, item_id)
        if not item:
            return None, '评分点不存在'

        updatable = [
            'name', 'description', 'max_score', 'weight',
            'sort_order', 'min_word_count', 'check_structure'
        ]
        for field in updatable:
            if field in data:
                setattr(item, field, data[field])

        if 'keywords' in data:
            item.keywords = json.dumps(data['keywords'], ensure_ascii=False)
        if 'regex_patterns' in data:
            item.regex_patterns = json.dumps(
                data['regex_patterns'], ensure_ascii=False
            )
        if 'structure_keywords' in data:
            item.structure_keywords = json.dumps(
                data['structure_keywords'], ensure_ascii=False
            )

        item.updated_at = datetime.now()
        db.session.commit()
        return item, None

    @staticmethod
    def delete_rubric_item(item_id):
        """删除评分点"""
        item = db.session.get(AIRubricItem, item_id)
        if not item:
            return None, '评分点不存在'

        db.session.delete(item)
        db.session.commit()
        return True, None

    @staticmethod
    def validate_weights(config_id):
        """验证权重和=100%"""
        items = AIRubricItem.query.filter_by(config_id=config_id).all()
        if not items:
            return False, '该配置下没有评分点'

        total_weight = sum(item.weight for item in items)
        is_valid = abs(total_weight - 100.0) < 0.01

        return is_valid, {
            'total_weight': round(total_weight, 2),
            'is_valid': is_valid,
            'item_count': len(items),
            'message': '权重和为100%，配置正确' if is_valid else
                       f'权重和为{total_weight:.2f}%，不等于100%'
        }

    # ===== AI评阅执行 =====

    @staticmethod
    def _extract_submission_text(submission):
        """从提交中提取文档文本内容"""
        text_parts = []

        # 提交内容
        if submission.content:
            text_parts.append(submission.content)

        # 提交文件内容
        files = submission.files.all()
        for file in files:
            if file.original_filename and file.original_filename.lower().endswith('.txt'):
                try:
                    filepath = file.file_path
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        text_parts.append(f.read())
                except (IOError, OSError):
                    pass

        return '\n'.join(text_parts)

    @staticmethod
    def _count_keyword_matches(text, keywords):
        """统计关键词匹配数量和密度"""
        if not keywords or not text:
            return 0, [], 0

        text_lower = text.lower()
        matched = []
        for kw in keywords:
            count = text_lower.count(kw.lower())
            if count > 0:
                matched.append({'keyword': kw, 'count': count})

        match_count = len(matched)
        total_words = len(text.split()) if text.strip() else 1
        density = match_count / total_words if total_words > 0 else 0

        return match_count, matched, density

    @staticmethod
    def _check_regex_patterns(text, patterns):
        """检查正则模式匹配"""
        if not patterns or not text:
            return 0, []

        matched = []
        for pattern in patterns:
            try:
                matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
                if matches:
                    matched.append({
                        'pattern': pattern,
                        'match_count': len(matches),
                        'sample': str(matches[0])[:100] if matches else ''
                    })
            except re.error:
                continue

        return len(matched), matched

    @staticmethod
    def _check_structure(text, structure_keywords):
        """检查文档结构完整性"""
        if not structure_keywords or not text:
            return 0, [], False

        text_lower = text.lower()
        found = []
        missing = []

        for kw in structure_keywords:
            if kw.lower() in text_lower:
                found.append(kw)
            else:
                missing.append(kw)

        total = len(structure_keywords)
        completeness = len(found) / total if total > 0 else 0
        is_complete = len(missing) == 0

        return completeness, found, missing, is_complete

    @staticmethod
    def _check_word_count(text, min_words):
        """检查字数是否达标"""
        if not text or min_words <= 0:
            return True, len(text)

        # 中文字数统计
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        # 英文单词统计
        english_words = len(re.findall(r'[a-zA-Z]+', text))
        total = chinese_chars + english_words

        return total >= min_words, total

    @staticmethod
    def _generate_ai_feedback(total_score, detail_results, assignment_type):
        """生成AI综合评语"""
        type_labels = {
            AssignmentType.VISION_SCOPE: '前景和范围文档',
            AssignmentType.USE_CASE: '用例文档',
            AssignmentType.PROTOTYPE: '原型设计及说明文档',
            AssignmentType.SRS: '需求规格说明书SRS',
        }
        doc_type = type_labels.get(assignment_type, '文档')

        parts = []
        parts.append(f'【AI自动评阅报告 - {doc_type}】')
        parts.append(f'综合评分: {total_score:.1f}/100')

        # 各维度评语
        parts.append('\n各维度分析:')
        for detail in detail_results:
            score_pct = (detail['score'] / detail['max_score'] * 100) if detail['max_score'] > 0 else 0
            level = (
                '优秀' if score_pct >= 85 else
                '良好' if score_pct >= 70 else
                '一般' if score_pct >= 50 else
                '需改进'
            )
            parts.append(
                f'  [{level}] {detail["rubric_name"]}: '
                f'{detail["score"]:.1f}/{detail["max_score"]} '
                f'(权重{detail["weight"]:.0f}%, 加权{detail["weighted_score"]:.2f})'
            )

        # 总体评价
        if total_score >= 85:
            parts.append(f'\n总体评价: 该{doc_type}质量优秀，内容完整、结构清晰。')
        elif total_score >= 70:
            parts.append(f'\n总体评价: 该{doc_type}质量良好，基本满足要求，部分细节可进一步完善。')
        elif total_score >= 50:
            parts.append(f'\n总体评价: 该{doc_type}质量一般，存在较多不足之处，建议重点修改。')
        else:
            parts.append(f'\n总体评价: 该{doc_type}质量较差，需大幅改进。建议重新审视文档结构和内容。')

        parts.append('\n注意: 此为AI自动评分结果，仅供参考，最终成绩以教师评分为准。')

        return '\n'.join(parts)

    @staticmethod
    def execute_ai_review(submission_id, config_id=None):
        """核心AI评阅方法 - 对提交的文档进行自动评分"""
        # 1. 获取提交
        submission = db.session.get(Submission, submission_id)
        if not submission:
            return None, '提交不存在'

        # 2. 获取文档文本
        doc_text = AIReviewService._extract_submission_text(submission)
        if not doc_text:
            return None, '无法提取文档内容，请确认已提交文档'

        # 3. 获取AI评分配置
        if config_id:
            config = db.session.get(AIReviewConfig, config_id)
            if not config:
                return None, 'AI评分配置不存在'
        else:
            # 自动匹配配置
            assignment = submission.assignment
            if not assignment:
                return None, '提交未关联作业'

            config = AIReviewConfig.query.filter_by(
                assignment_type=assignment.assignment_type,
                course_id=assignment.course_id,
                is_enabled=True
            ).first()
            if not config:
                return None, (
                    f'未找到"{assignment.assignment_type.value}"类型的启用的AI评分配置，'
                    f'请先创建或启用配置'
                )

        # 4. 获取评分点
        rubric_items = AIRubricItem.query.filter_by(
            config_id=config.id
        ).order_by(AIRubricItem.sort_order).all()

        if not rubric_items:
            return None, 'AI评分配置下没有评分点，请先添加评分点'

        # 5. 创建评阅结果
        result = AIReviewResult(
            submission_id=submission_id,
            config_id=config.id,
            status=AIReviewStatus.PENDING,
        )
        db.session.add(result)
        db.session.flush()

        # 6. 遍历每个评分点进行规则匹配
        detail_results = []
        total_score = 0.0

        for item in rubric_items:
            keywords = json.loads(item.keywords) if item.keywords else []
            regex_patterns = json.loads(
                item.regex_patterns
            ) if item.regex_patterns else []
            structure_keywords = json.loads(
                item.structure_keywords
            ) if item.structure_keywords else []

            # 6a. 关键词匹配得分 (60%)
            kw_match_count, kw_matched, kw_density = (
                AIReviewService._count_keyword_matches(doc_text, keywords)
            )
            kw_total = len(keywords) if keywords else 1
            kw_score = (kw_match_count / kw_total) * item.max_score * 0.6

            # 6b. 正则模式匹配得分 (25%)
            re_match_count, re_matched = (
                AIReviewService._check_regex_patterns(doc_text, regex_patterns)
            )
            re_total = len(regex_patterns) if regex_patterns else 1
            re_score = (re_match_count / re_total) * item.max_score * 0.25

            # 6c. 结构完整性得分 (15%)
            if item.check_structure and structure_keywords:
                completeness, struct_found, struct_missing, _ = (
                    AIReviewService._check_structure(doc_text, structure_keywords)
                )
                struct_score = completeness * item.max_score * 0.15
            else:
                struct_score = 0
                struct_found = []
                struct_missing = []

            # 6d. 字数检查
            word_count_ok, actual_words = (
                AIReviewService._check_word_count(doc_text, item.min_word_count)
            )

            # 计算该评分点得分
            item_score = kw_score + re_score + struct_score

            # 字数不达标扣分
            if not word_count_ok and item.min_word_count > 0:
                penalty = min(item_score * 0.2, item.max_score * 0.1)
                item_score = max(0, item_score - penalty)

            # 限制不超过满分
            item_score = min(item_score, item.max_score)

            # 计算加权得分
            weight = item.weight
            weighted_score = item_score * (weight / 100.0)

            # 生成该评分点的反馈
            feedback_parts = []
            if keywords:
                feedback_parts.append(
                    f'关键词匹配: {kw_match_count}/{kw_total}个'
                )
            if regex_patterns:
                feedback_parts.append(
                    f'模式匹配: {re_match_count}/{re_total}个'
                )
            if item.check_structure and structure_keywords:
                feedback_parts.append(
                    f'结构检查: 找到{len(struct_found)}/{len(structure_keywords)}个章节'
                )
                if struct_missing:
                    feedback_parts.append(f'缺失章节: {", ".join(struct_missing)}')
            if item.min_word_count > 0:
                status = '达标' if word_count_ok else '未达标'
                feedback_parts.append(
                    f'字数({status}): {actual_words}/{item.min_word_count}'
                )

            item_feedback = '; '.join(feedback_parts) if feedback_parts else None

            # 保存评分明细
            detail = AIReviewDetail(
                result_id=result.id,
                rubric_item_id=item.id,
                score=round(item_score, 2),
                max_score=item.max_score,
                weight=weight,
                weighted_score=round(weighted_score, 2),
                feedback=item_feedback,
                matched_keywords=json.dumps(
                    kw_matched, ensure_ascii=False
                ),
            )
            db.session.add(detail)

            total_score += weighted_score

            detail_results.append({
                'rubric_name': item.name,
                'score': round(item_score, 2),
                'max_score': item.max_score,
                'weight': weight,
                'weighted_score': round(weighted_score, 2),
                'feedback': item_feedback,
            })

        # 7. 汇总总分
        total_score = round(min(total_score, 100.0), 2)

        # 8. 生成AI综合评语
        ai_feedback = AIReviewService._generate_ai_feedback(
            total_score, detail_results,
            submission.assignment.assignment_type if submission.assignment else None
        )

        # 9. 更新结果
        result.total_score = total_score
        result.status = AIReviewStatus.COMPLETED
        result.ai_feedback = ai_feedback
        result.reviewed_at = datetime.now()

        db.session.commit()
        return result, None

    @staticmethod
    def batch_review(submission_ids, config_id=None):
        """批量AI评阅"""
        results = []
        errors = []

        for sid in submission_ids:
            result, error = AIReviewService.execute_ai_review(sid, config_id)
            if error:
                errors.append({'submission_id': sid, 'error': error})
            else:
                results.append(result.to_dict(include_details=True))

        return {
            'success_count': len(results),
            'error_count': len(errors),
            'results': results,
            'errors': errors,
        }, None

    # ===== 结果查询 =====

    @staticmethod
    def get_review_result(submission_id):
        """获取某次提交的AI评阅结果"""
        result = AIReviewResult.query.filter_by(
            submission_id=submission_id
        ).order_by(AIReviewResult.created_at.desc()).first()

        if not result:
            return None, '该提交暂无AI评阅结果'

        return result.to_dict(include_details=True), None

    @staticmethod
    def get_review_results(assignment_id=None, course_id=None,
                           page=1, page_size=20):
        """获取AI评阅结果列表"""
        query = AIReviewResult.query

        if assignment_id:
            query = query.join(
                Submission, AIReviewResult.submission_id == Submission.id
            ).filter(Submission.assignment_id == assignment_id)

        if course_id:
            query = query.join(
                AIReviewConfig, AIReviewResult.config_id == AIReviewConfig.id
            ).filter(AIReviewConfig.course_id == course_id)

        total = query.count()
        results = query.order_by(
            AIReviewResult.created_at.desc()
        ).offset((page - 1) * page_size).limit(page_size).all()

        return [r.to_dict() for r in results], total

    @staticmethod
    def adopt_ai_score(result_id, teacher_id):
        """教师采纳AI评分，自动转为TeacherScore"""
        result = db.session.get(AIReviewResult, result_id)
        if not result:
            return None, 'AI评阅结果不存在'

        if result.is_adopted_by_teacher:
            return None, '该AI评分已被采纳，请勿重复操作'

        submission = result.submission
        if not submission:
            return None, '关联的提交不存在'

        # 创建教师评分记录
        teacher_score = TeacherScore(
            submission_id=result.submission_id,
            teacher_id=teacher_id,
            score=result.total_score,
            comment=f'[AI自动评阅采纳] {result.ai_feedback or ""}',
        )
        db.session.add(teacher_score)

        # 更新采纳状态
        result.is_adopted_by_teacher = True
        result.adopted_teacher_id = teacher_id
        result.adopted_at = datetime.now()

        # 更新提交总分
        submission.total_score = result.total_score
        submission.updated_at = datetime.now()

        db.session.commit()
        return result.to_dict(include_details=True), None
