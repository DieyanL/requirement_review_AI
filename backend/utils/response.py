"""统一响应工具"""

from flask import jsonify


def success_response(data=None, message='操作成功', code=200):
    """成功响应"""
    response = {
        'success': True,
        'code': code,
        'message': message,
    }
    if data is not None:
        response['data'] = data
    return jsonify(response), code


def error_response(message='操作失败', code=400, data=None):
    """错误响应"""
    response = {
        'success': False,
        'code': code,
        'message': message,
    }
    if data is not None:
        response['data'] = data
    return jsonify(response), code


def paginated_response(items, total, page, page_size, message='查询成功'):
    """分页响应"""
    return jsonify({
        'success': True,
        'code': 200,
        'message': message,
        'data': {
            'items': items,
            'pagination': {
                'total': total,
                'page': page,
                'page_size': page_size,
                'total_pages': (total + page_size - 1) // page_size if page_size > 0 else 0,
            }
        }
    }), 200
