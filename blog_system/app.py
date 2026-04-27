# 导入必要的模块
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from config import Config

# 初始化Flask应用
app = Flask(__name__)
app.config.from_object(Config)

# 初始化MySQL
mysql = MySQL(app)

# 登录验证装饰器
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            flash('请先登录！', 'warning')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== 前端页面路由 ====================

# 首页 - 显示所有文章
@app.route('/')
def index():
    cur = mysql.connection.cursor()
    
    # 获取所有文章（按创建时间倒序）
    cur.execute("""
        SELECT a.*, c.name as category_name 
        FROM article a 
        LEFT JOIN category c ON a.category_id = c.id 
        ORDER BY a.created_at DESC
    """)
    articles = cur.fetchall()
    
    # 获取所有分类（用于侧边栏）
    cur.execute("SELECT * FROM category")
    categories = cur.fetchall()
    
    cur.close()
    return render_template('front/index.html', articles=articles, categories=categories)

# 文章详情页
@app.route('/article/<int:article_id>')
def article_detail(article_id):
    cur = mysql.connection.cursor()
    
    # 获取文章详情
    cur.execute("""
        SELECT a.*, c.name as category_name 
        FROM article a 
        LEFT JOIN category c ON a.category_id = c.id 
        WHERE a.id = %s
    """, (article_id,))
    article = cur.fetchone()
    
    # 获取所有分类（用于侧边栏）
    cur.execute("SELECT * FROM category")
    categories = cur.fetchall()
    
    cur.close()
    
    if article:
        return render_template('front/article.html', article=article, categories=categories)
    else:
        flash('文章不存在！', 'error')
        return redirect(url_for('index'))

# 分类文章页
@app.route('/category/<int:category_id>')
def category_articles(category_id):
    cur = mysql.connection.cursor()
    
    # 获取分类信息
    cur.execute("SELECT * FROM category WHERE id = %s", (category_id,))
    category = cur.fetchone()
    
    # 获取该分类下的所有文章
    cur.execute("""
        SELECT a.*, c.name as category_name 
        FROM article a 
        LEFT JOIN category c ON a.category_id = c.id 
        WHERE a.category_id = %s
        ORDER BY a.created_at DESC
    """, (category_id,))
    articles = cur.fetchall()
    
    # 获取所有分类（用于侧边栏）
    cur.execute("SELECT * FROM category")
    categories = cur.fetchall()
    
    cur.close()
    
    return render_template('front/category.html', 
                         articles=articles, 
                         categories=categories, 
                         current_category=category)

# ==================== 后台管理路由 ====================

# 管理员登录
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM admin WHERE username = %s", (username,))
        admin = cur.fetchone()
        cur.close()
        
        if admin and check_password_hash(admin['password'], password):
            session['logged_in'] = True
            session['admin_id'] = admin['id']
            session['username'] = admin['username']
            flash('登录成功！', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('用户名或密码错误！', 'error')
    
    return render_template('admin/login.html')

# 管理员退出登录
@app.route('/admin/logout')
@login_required
def admin_logout():
    session.clear()
    flash('已退出登录！', 'success')
    return redirect(url_for('admin_login'))

# 后台首页 - 文章列表
@app.route('/admin')
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    cur = mysql.connection.cursor()
    
    # 获取所有文章（带分类名）
    cur.execute("""
        SELECT a.*, c.name as category_name 
        FROM article a 
        LEFT JOIN category c ON a.category_id = c.id 
        ORDER BY a.created_at DESC
    """)
    articles = cur.fetchall()
    
    cur.close()
    return render_template('admin/dashboard.html', articles=articles)

# 添加文章页面
@app.route('/admin/article/add', methods=['GET', 'POST'])
@login_required
def add_article():
    cur = mysql.connection.cursor()
    
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        category_id = request.form.get('category_id')  # 可能为空
        
        # 插入文章
        if category_id:
            cur.execute("""
                INSERT INTO article (title, content, category_id) 
                VALUES (%s, %s, %s)
            """, (title, content, category_id))
        else:
            cur.execute("""
                INSERT INTO article (title, content) 
                VALUES (%s, %s)
            """, (title, content))
        
        mysql.connection.commit()
        cur.close()
        
        flash('文章发布成功！', 'success')
        return redirect(url_for('admin_dashboard'))
    
    # GET请求 - 显示添加文章表单
    cur.execute("SELECT * FROM category")
    categories = cur.fetchall()
    cur.close()
    
    return render_template('admin/article_form.html', 
                         categories=categories, 
                         action='add')

# 编辑文章页面
@app.route('/admin/article/edit/<int:article_id>', methods=['GET', 'POST'])
@login_required
def edit_article(article_id):
    cur = mysql.connection.cursor()
    
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        category_id = request.form.get('category_id')
        
        # 更新文章
        cur.execute("""
            UPDATE article 
            SET title = %s, content = %s, category_id = %s
            WHERE id = %s
        """, (title, content, category_id if category_id else None, article_id))
        
        mysql.connection.commit()
        cur.close()
        
        flash('文章更新成功！', 'success')
        return redirect(url_for('admin_dashboard'))
    
    # GET请求 - 显示编辑表单
    cur.execute("SELECT * FROM article WHERE id = %s", (article_id,))
    article = cur.fetchone()
    
    cur.execute("SELECT * FROM category")
    categories = cur.fetchall()
    cur.close()
    
    if article:
        return render_template('admin/article_form.html', 
                             article=article, 
                             categories=categories, 
                             action='edit')
    else:
        flash('文章不存在！', 'error')
        return redirect(url_for('admin_dashboard'))

# 删除文章
@app.route('/admin/article/delete/<int:article_id>')
@login_required
def delete_article(article_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM article WHERE id = %s", (article_id,))
    mysql.connection.commit()
    cur.close()
    
    flash('文章删除成功！', 'success')
    return redirect(url_for('admin_dashboard'))

# 分类管理页面
@app.route('/admin/categories')
@login_required
def manage_categories():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM category")
    categories = cur.fetchall()
    cur.close()
    
    return render_template('admin/categories.html', categories=categories)

# 添加分类
@app.route('/admin/category/add', methods=['POST'])
@login_required
def add_category():
    name = request.form['name']
    description = request.form.get('description', '')
    
    cur = mysql.connection.cursor()
    try:
        cur.execute("INSERT INTO category (name, description) VALUES (%s, %s)", 
                  (name, description))
        mysql.connection.commit()
        flash('分类添加成功！', 'success')
    except:
        flash('分类名称已存在！', 'error')
        mysql.connection.rollback()
    finally:
        cur.close()
    
    return redirect(url_for('manage_categories'))

# 编辑分类
@app.route('/admin/category/edit/<int:category_id>', methods=['POST'])
@login_required
def edit_category(category_id):
    name = request.form['name']
    description = request.form.get('description', '')
    
    cur = mysql.connection.cursor()
    try:
        cur.execute("""
            UPDATE category 
            SET name = %s, description = %s 
            WHERE id = %s
        """, (name, description, category_id))
        mysql.connection.commit()
        flash('分类更新成功！', 'success')
    except:
        flash('分类名称已存在！', 'error')
        mysql.connection.rollback()
    finally:
        cur.close()
    
    return redirect(url_for('manage_categories'))

# 删除分类
@app.route('/admin/category/delete/<int:category_id>')
@login_required
def delete_category(category_id):
    cur = mysql.connection.cursor()
    
    # 检查是否有文章使用该分类
    cur.execute("SELECT COUNT(*) as count FROM article WHERE category_id = %s", 
              (category_id,))
    result = cur.fetchone()
    
    if result['count'] > 0:
        flash('该分类下还有文章，无法删除！', 'error')
    else:
        cur.execute("DELETE FROM category WHERE id = %s", (category_id,))
        mysql.connection.commit()
        flash('分类删除成功！', 'success')
    
    cur.close()
    return redirect(url_for('manage_categories'))

# ==================== 初始化数据库和管理员 ====================

# 初始化管理员账号（首次运行时使用）
@app.route('/init-admin')
def init_admin():
    cur = mysql.connection.cursor()
    
    # 检查是否已存在管理员
    cur.execute("SELECT COUNT(*) as count FROM admin")
    result = cur.fetchone()
    
    if result['count'] == 0:
        # 创建默认管理员
        hashed_password = generate_password_hash('123456')
        cur.execute("""
            INSERT INTO admin (username, password) 
            VALUES (%s, %s)
        """, ('admin', hashed_password))
        mysql.connection.commit()
        cur.close()
        return '管理员账号创建成功！用户名: admin, 密码: 123456'
    else:
        cur.close()
        return '管理员账号已存在！'

if __name__ == '__main__':
    # 确保在应用上下文中运行
    with app.app_context():
        # 可以在这里添加初始化逻辑
        pass
    
    # 启动Flask应用
    app.run(debug=True, host='0.0.0.0', port=5000)