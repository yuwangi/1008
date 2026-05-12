import os
from flask import Flask, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Article, Category
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from datetime import datetime
import logging

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app, supports_credentials=True)
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Logging setup
logging.basicConfig(level=logging.INFO)

with app.app_context():
    db.create_all()
    # Add default admin if not exists
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            password_hash=generate_password_hash('123456'),
            role='admin'
        )
        db.session.add(admin)
        
    # Add some categories
    if not Category.query.first():
        categories = ['技术', '生活', '随笔', '公告']
        for name in categories:
            db.session.add(Category(name=name))
        db.session.commit()

    # Add sample articles
    if not Article.query.first():
        admin = User.query.filter_by(username='admin').first()
        tech_cat = Category.query.filter_by(name='技术').first()
        life_cat = Category.query.filter_by(name='生活').first()
        
        samples = [
            Article(title='欢迎来到我的极简博客', content='这是系统的第一篇文章。基于 Flask 和 SQLAlchemy 构建，支持夜间模式和响应式设计。', author_id=admin.id, category_id=tech_cat.id, status='approved', views=10),
            Article(title='探索现代 Web 开发', content='现代 Web 开发不仅仅是 HTML 和 CSS。我们需要考虑性能、用户体验和设计美学。', author_id=admin.id, category_id=tech_cat.id, status='approved', views=42),
            Article(title='生活随想录', content='在繁忙的代码世界里，偶尔也需要停下来看看窗外的风景。', author_id=admin.id, category_id=life_cat.id, status='approved', views=15),
            Article(title='Flask 框架的魅力', content='简洁、灵活、易于扩展。这是为什么我选择 Flask 来构建这个项目。', author_id=admin.id, category_id=tech_cat.id, status='approved', views=88),
            Article(title='如何提升 UI 美感', content='留白、对比、圆角、阴影。这些简单的元素能让你的界面焕然一新。', author_id=admin.id, category_id=tech_cat.id, status='approved', views=33),
            Article(title='待审核的博文', content='这是一篇需要管理员审核才能显示在首页的文章。', author_id=admin.id, category_id=life_cat.id, status='pending', views=0),
        ]
        db.session.bulk_save_objects(samples)
        db.session.commit()

# --- Auth Routes ---

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(username=data.get('username')).first():
        return jsonify({'message': '用户名已存在'}), 400
    
    user = User(
        username=data.get('username'),
        password_hash=generate_password_hash(data.get('password')),
        role='user'
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': '注册成功'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(username=data.get('username')).first()
    if user and check_password_hash(user.password_hash, data.get('password')):
        login_user(user)
        return jsonify({
            'message': '登录成功',
            'user': {
                'id': user.id,
                'username': user.username,
                'role': user.role,
                'theme_preference': user.theme_preference
            }
        })
    return jsonify({'message': '用户名或密码错误'}), 401

@app.route('/api/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': '已退出登录'})

@app.route('/api/me')
def me():
    if current_user.is_authenticated:
        return jsonify({
            'id': current_user.id,
            'username': current_user.username,
            'role': current_user.role,
            'theme_preference': current_user.theme_preference
        })
    return jsonify({'message': '未登录'}), 401

# --- Article Routes ---

@app.route('/api/articles', methods=['GET'])
def get_articles():
    page = request.args.get('page', 1, type=int)
    search_query = request.args.get('q', '')
    per_page = 5 
    
    query = Article.query.filter_by(is_draft=False, status='approved')
    if search_query:
        query = query.filter(
            (Article.title.contains(search_query)) | 
            (Article.content.contains(search_query))
        )
    
    pagination = query.order_by(Article.created_at.desc()).paginate(page=page, per_page=per_page)
    
    articles = []
    for a in pagination.items:
        articles.append({
            'id': a.id,
            'title': a.title,
            'content': a.content[:200] + '...',
            'author': a.author.username,
            'category': a.category.name,
            'views': a.views,
            'created_at': a.created_at.strftime('%Y-%m-%d %H:%M')
        })
        
    return jsonify({
        'articles': articles,
        'total_pages': pagination.pages,
        'current_page': pagination.page,
        'total_count': pagination.total
    })

@app.route('/api/articles/<int:id>', methods=['GET'])
def get_article(id):
    article = Article.query.get_or_404(id)
    
    # Feature 3: Article View Count Statistics
    # Only count if visitor is not the author
    if not current_user.is_authenticated or current_user.id != article.author_id:
        article.views += 1
        db.session.commit()
    
    return jsonify({
        'id': article.id,
        'title': article.title,
        'content': article.content,
        'author': article.author.username,
        'author_id': article.author_id,
        'category': article.category.name,
        'views': article.views,
        'created_at': article.created_at.strftime('%Y-%m-%d %H:%M')
    })

@app.route('/api/articles', methods=['POST'])
@login_required
def create_article():
    data = request.json
    article = Article(
        title=data.get('title'),
        content=data.get('content'),
        author_id=current_user.id,
        category_id=data.get('category_id'),
        is_draft=data.get('is_draft', False),
        status='approved' if current_user.role == 'admin' else 'pending'
    )
    db.session.add(article)
    db.session.commit()
    return jsonify({'message': '发布成功', 'id': article.id}), 201

@app.route('/api/articles/<int:id>', methods=['PUT'])
@login_required
def update_article(id):
    article = Article.query.get_or_404(id)
    if article.author_id != current_user.id and current_user.role != 'admin':
        return jsonify({'message': '无权操作'}), 403
    
    data = request.json
    article.title = data.get('title', article.title)
    article.content = data.get('content', article.content)
    article.category_id = data.get('category_id', article.category_id)
    article.is_draft = data.get('is_draft', article.is_draft)
    
    db.session.commit()
    return jsonify({'message': '更新成功'})

@app.route('/api/articles/<int:id>', methods=['DELETE'])
@login_required
def delete_article(id):
    article = Article.query.get_or_404(id)
    if article.author_id != current_user.id and current_user.role != 'admin':
        return jsonify({'message': '无权操作'}), 403
    
    db.session.delete(article)
    db.session.commit()
    return jsonify({'message': '删除成功'})

# --- Category Routes ---
@app.route('/api/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify([{'id': c.id, 'name': c.name} for c in categories])

# --- Admin Routes ---
@app.route('/api/admin/pending_articles', methods=['GET'])
@login_required
def get_pending_articles():
    if current_user.role != 'admin':
        return jsonify({'message': '权限不足'}), 403
    
    articles = Article.query.filter_by(status='pending').all()
    return jsonify([{
        'id': a.id,
        'title': a.title,
        'author': a.author.username,
        'created_at': a.created_at.strftime('%Y-%m-%d %H:%M')
    } for a in articles])

@app.route('/api/admin/approve/<int:id>', methods=['POST'])
@login_required
def approve_article(id):
    if current_user.role != 'admin':
        return jsonify({'message': '权限不足'}), 403
    
    article = Article.query.get_or_404(id)
    article.status = 'approved'
    db.session.commit()
    return jsonify({'message': '审核通过'})

@app.route('/api/admin/reject/<int:id>', methods=['POST'])
@login_required
def reject_article(id):
    if current_user.role != 'admin':
        return jsonify({'message': '权限不足'}), 403
    
    article = Article.query.get_or_404(id)
    article.status = 'rejected'
    db.session.commit()
    return jsonify({'message': '文章已拒绝'})

# --- Feature 3: Popular Articles ---
@app.route('/api/articles/popular', methods=['GET'])
def get_popular_articles():
    # Top 5 most viewed approved articles
    popular = Article.query.filter_by(status='approved', is_draft=False).order_by(Article.views.desc()).limit(5).all()
    return jsonify([{
        'id': a.id,
        'title': a.title,
        'views': a.views
    } for a in popular])

# --- User Theme Preference ---
@app.route('/api/user/theme', methods=['POST'])
@login_required
def set_theme():
    data = request.json
    current_user.theme_preference = data.get('theme', 'light')
    db.session.commit()
    return jsonify({'message': '主题设置已保存'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
