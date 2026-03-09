from flask import Blueprint, render_template, request, session, redirect, url_for
from database import db
from models import FoodNutritionInfo

nutrition_storage_bp = Blueprint('nutrition_storage', __name__,
                                url_prefix='/nutrition')

@nutrition_storage_bp.route('/nutrition_storage')
def nutrition_storage():
    """食物营养成分库"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    search_query = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)
    per_page = 20

    query = FoodNutritionInfo.query

    if search_query:
        query = query.filter(FoodNutritionInfo.food_name.like(f'%{search_query}%'))

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return render_template('nutrition_storage_login/nutrition_storage.html',
                         foods=pagination.items,
                         pagination=pagination,
                         search_query=search_query,
                         per_page=per_page)
