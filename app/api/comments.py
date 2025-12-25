from flask import jsonify, request
from flask_login import login_required, current_user

from app import db
from app.api import bp
from app.models import Comment, Image

def comment_to_dict(cmt):
    return {
        'id': cmt.id,
        'content': cmt.content,
        'user_id': cmt.user_id,
        'image_id': cmt.image_id,
        'created_at': cmt.created_at.isoformat() if cmt.created_at else None
    }

@bp.route('/images/<int:image_id>/comments', methods=['GET'])
def get_comments(image_id):
    image = Image.query.get_or_404(image_id)

    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 50, type=int), 100)

    comments = Comment.query.filter_by(image_id=image_id)\
                           .order_by(Comment.created_at.asc())\
                           .paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'comments': [comment_to_dict(comment) for comment in comments.items],
        'meta': {
            'page': comments.page,
            'per_page': comments.per_page,
            'total_pages': comments.pages,
            'total_items': comments.total,
            'has_next': comments.has_next,
            'has_prev': comments.has_prev
        }
    })

@bp.route('/images/<int:image_id>/comments', methods=['POST'])
@login_required
def create_comment(image_id):
    #image = Image.query.get_or_404(image_id)


    data = request.get_json()
    if not data or 'content' not in data:
        return jsonify({'error': 'Content is required'}), 400

    content = data['content'].strip()
    if not content:
        return jsonify({'error': 'Content cannot be empty'}), 400

    if len(content) > 500:
        return jsonify({'error': 'Content too long (max 500 characters)'}), 400

    comment = Comment(
        content=content,
        user_id=current_user.id,
        image_id=image_id
    )

    db.session.add(comment)
    db.session.commit()

    return jsonify(comment_to_dict(comment)), 201

@bp.route('/comments/<int:id>', methods=['PUT'])
@login_required
def update_comment(id):
    comment = Comment.query.get_or_404(id)

    if comment.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': 'Access denied'}), 403

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Data is required'}), 400

    if 'content' in data:
        content = data['content'].strip()
        if not content:
            return jsonify({'error': 'Content cannot be empty'}), 400
        if len(content) > 500:
            return jsonify({'error': 'Content too long (max 500 characters)'}), 400
        comment.content = content

    db.session.commit()

    return jsonify(comment_to_dict(comment))

@bp.route('/comments/<int:id>', methods=['DELETE'])
@login_required
def delete_comment(id):
    comment = Comment.query.get_or_404(id)

    if comment.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': 'Access denied'}), 403

    db.session.delete(comment)
    db.session.commit()

    return jsonify({'message': 'Comment deleted successfully'}), 200
