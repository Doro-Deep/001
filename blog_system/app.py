# 导入必要的模块
from flask import Flask, render_template, request, redirect, url_for, session, flash, Markup
from flask_mysqldb import MySQL
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from markupsafe import escape
from functools import wraps
from config import get_config
import MySQLdb

# 初始化Flask应用
app = Flask(__name__)
app.config.from_object(get_config())

# 初始化 MySQL
mysql = MySQL(app)

# 初始化 CSRF 保护
csrf = CSRFProtect(app)

# ==================== 自定义 Jinja2 过滤器（安全处理） ====================

@app.template_filter('nl2br')
def nl2br_filter(text):
    """
    安全的换行符转换过滤器
    先转义所有 HTML 特殊字符，然后将换行符转换为 <br>
    替代危险的 |safe 过滤器
    """
    if text is None:
        return Markup('')
    
    # 先转义 HTML 特殊字符（防止 XSS）
    escaped = escape(text)
    
    # 然后将换行符转换为 <br>
    result = escaped.replace('\n', Markup('<br>'))
    
    return Markup(result)

# ==================== 辅助函数 ====================

def get_db_cursor():
    """获取数据库游标（确保正确关闭）"""
    return mysql.connection.cursor()

def execute_query(query, params=None, fetch_one=False, fetch_all=False, commit=False):
    """
    安全执行数据库查询的辅助函数
    确保游标正确关闭，防止资源泄漏
    """
    cur = get_db_cursor()
    try:
        if params:
            cur.execute(query, params)
        else:
            cur.execute(query)
        
        if commit:
            mysql.connection.commit()
        
        if fetch_one:
            return cur.fetchone()
        elif fetch_all:
            return cur.fetchall()
        return None
    finally:
        cur.close()

def get_all_categories():
    """获取所有分类（多个页面共用）"""
    return execute_query("SELECT * FROM category", fetch_all=True)

def get_article_by_id(article_id):
    """根据ID获取文章详情"""
    query = """
        SELECT a.*, c.name as category_name 
        FROM article a 
        LEFT JOIN category c ON a.category_id = c.id 
        WHERE a.id = %s
    """
    return execute_query(query, (article_id,), fetch_one=True)

def get_category_by_id(category_id):
    """根据ID获取分类"""
    return execute_query("SELECT * FROM category WHERE id = %s", (category_id,), fetch_one=True)

def validate_article_form(title, content):
    """
    验证文章表单输入
    返回 (是否有效, 错误消息)
    """
    errors = []
    
    # 去除首尾空白
    title = title.strip() if title else ''
    content = content.strip() if content else ''
    
    # 验证标题
    if not title:
        errors.append('文章标题不能为空')
    elif len(title) > 200:
        errors.append('文章标题不能超过200个字符')
    
    # 验证内容
    if not content:
        errors.append('文章内容不能为空')
    elif len(content) > 50000:
        errors.append('文章内容不能超过50000个字符')
    
    return len(errors) == 0, errors

def validate_category_form(name):
    """
    验证分类表单输入
    返回 (是否有效, 错误消息)
    """
    errors = []
    
    name = name.strip() if name else ''
    
    if not name:
        errors.append('分类名称不能为空')
    elif len(name) > 50:
        errors.append('分类名称不能超过50个字符')
    
    return len(errors) == 0, errors

def is_safe_redirect_url(target):
    """检查重定向URL是否安全（防止开放重定向）"""
    from urllib.parse import urlparse, urljoin
    from flask import request
    
    host_url = urlparse(request.host_url)
    redirect_url = urlparse(urljoin(request.host_url, target))
    
    return (
        redirect_url.scheme in ('http', 'https') and
        redirect_url.netloc == host_url.netloc
    )

# ==================== 登录验证装饰器 ====================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            flash('请先登录！', 'warning')
            
            # 安全的重定向
            next_url = request.url if request.method == 'GET' else url_for('admin_dashboard')
            if is_safe_redirect_url(next_url):
                return redirect(url_for('admin_login', next=next_url))
            return redirect(url_for('admin_login'))
        
        return f(*args, **kwargs)
    return decorated_function

# ==================== 前端页面路由 ====================

# 首页 - 显示所有文章
@app.route('/')
def index():
    # 获取所有文章（按创建时间倒序）
    articles_query = """
        SELECT a.*, c.name as category_name 
        FROM article a 
        LEFT JOIN category c ON a.category_id = c.id 
        ORDER BY a.created_at DESC
    """
    articles = execute_query(articles_query, fetch_all=True)
    
    # 获取所有分类（用于侧边栏）
    categories = get_all_categories()
    
    return render_template('front/index.html', articles=articles, categories=categories)

# 文章详情页
@app.route('/article/<int:article_id>')
def article_detail(article_id):
    # 获取文章详情
    article = get_article_by_id(article_id)
    
    # 获取所有分类（用于侧边栏）
    categories = get_all_categories()
    
    if not article:
        flash('文章不存在！', 'error')
        return redirect(url_for('index'))
    
    return render_template('front/article.html', article=article, categories=categories)

# 分类文章页
@app.route('/category/<int:category_id>')
def category_articles(category_id):
    # 获取分类信息
    category = get_category_by_id(category_id)
    
    # 检查分类是否存在
    if not category:
        flash('分类不存在！', 'error')
        return redirect(url_for('index'))
    
    # 获取该分类下的所有文章
    articles_query = """
        SELECT a.*, c.name as category_name 
        FROM article a 
        LEFT JOIN category c ON a.category_id = c.id 
        WHERE a.category_id = %s
        ORDER BY a.created_at DESC
    """
    articles = execute_query(articles_query, (category_id,), fetch_all=True)
    
    # 获取所有分类（用于侧边栏）
    categories = get_all_categories()
    
    return render_template('front/category.html', 
                         articles=articles, 
                         categories=categories, 
                         current_category=category)

# ==================== 后台管理路由 ====================

# 管理员登录
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    # 如果已经登录，直接跳转到后台
    if 'logged_in' in session:
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        # 基本输入验证
        if not username or not password:
            flash('用户名和密码不能为空！', 'error')
            return render_template('admin/login.html')
        
        # 查询管理员
        admin = execute_query(
            "SELECT * FROM admin WHERE username = %s", 
            (username,), 
            fetch_one=True
        )
        
        # 验证密码
        if admin and check_password_hash(admin['password'], password):
            # 登录成功，设置 Session
            session.clear()  # 清除旧的 Session
            session['logged_in'] = True
            session['admin_id'] = admin['id']
            session['username'] = admin['username']
            session.permanent = True  # 持久化 Session
            
            flash('登录成功！', 'success')
            
            # 安全重定向
            next_url = request.args.get('next')
            if next_url and is_safe_redirect_url(next_url):
                return redirect(next_url)
            return redirect(url_for('admin_dashboard'))
        else:
            # 登录失败
            flash('用户名或密码错误！', 'error')
    
    return render_template('admin/login.html')

# 管理员退出登录
@app.route('/admin/logout', methods=['POST'])
@login_required
def admin_logout():
    # 使用 POST 方法退出，防止 CSRF
    session.clear()
    flash('已安全退出登录！', 'success')
    return redirect(url_for('admin_login'))

# 后台首页 - 文章列表
@app.route('/admin')
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    # 获取所有文章（带分类名）
    articles_query = """
        SELECT a.*, c.name as category_name 
        FROM article a 
        LEFT JOIN category c ON a.category_id = c.id 
        ORDER BY a.created_at DESC
    """
    articles = execute_query(articles_query, fetch_all=True)
    
    return render_template('admin/dashboard.html', articles=articles)

# 添加文章页面
@app.route('/admin/article/add', methods=['GET', 'POST'])
@login_required
def add_article():
    if request.method == 'POST':
        title = request.form.get('title', '')
        content = request.form.get('content', '')
        category_id = request.form.get('category_id')
        
        # 输入验证
        is_valid, errors = validate_article_form(title, content)
        
        if not is_valid:
            for error in errors:
                flash(error, 'error')
            categories = get_all_categories()
            return render_template('admin/article_form.html', 
                                 categories=categories, 
                                 action='add')
        
        # 处理分类ID（空字符串转为 None）
        cat_id = int(category_id) if category_id and category_id.isdigit() else None
        
        # 验证分类是否存在（如果提供了分类ID）
        if cat_id:
            category = get_category_by_id(cat_id)
            if not category:
                flash('所选分类不存在！', 'error')
                categories = get_all_categories()
                return render_template('admin/article_form.html', 
                                     categories=categories, 
                                     action='add')
        
        # 插入文章
        try:
            if cat_id:
                execute_query("""
                    INSERT INTO article (title, content, category_id) 
                    VALUES (%s, %s, %s)
                """, (title.strip(), content.strip(), cat_id), commit=True)
            else:
                execute_query("""
                    INSERT INTO article (title, content) 
                    VALUES (%s, %s)
                """, (title.strip(), content.strip()), commit=True)
            
            flash('文章发布成功！', 'success')
            return redirect(url_for('admin_dashboard'))
            
        except MySQLdb.Error as e:
            flash(f'发布失败，请稍后重试。错误: {str(e)}', 'error')
            categories = get_all_categories()
            return render_template('admin/article_form.html', 
                                 categories=categories, 
                                 action='add')
    
    # GET请求 - 显示添加文章表单
    categories = get_all_categories()
    return render_template('admin/article_form.html', 
                         categories=categories, 
                         action='add')

# 编辑文章页面
@app.route('/admin/article/edit/<int:article_id>', methods=['GET', 'POST'])
@login_required
def edit_article(article_id):
    # 先检查文章是否存在
    article = get_article_by_id(article_id)
    
    if not article:
        flash('文章不存在！', 'error')
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        title = request.form.get('title', '')
        content = request.form.get('content', '')
        category_id = request.form.get('category_id')
        
        # 输入验证
        is_valid, errors = validate_article_form(title, content)
        
        if not is_valid:
            for error in errors:
                flash(error, 'error')
            categories = get_all_categories()
            return render_template('admin/article_form.html', 
                                 article=article,
                                 categories=categories, 
                                 action='edit')
        
        # 处理分类ID
        cat_id = int(category_id) if category_id and category_id.isdigit() else None
        
        # 验证分类是否存在（如果提供了分类ID）
        if cat_id:
            category = get_category_by_id(cat_id)
            if not category:
                flash('所选分类不存在！', 'error')
                categories = get_all_categories()
                return render_template('admin/article_form.html', 
                                     article=article,
                                     categories=categories, 
                                     action='edit')
        
        # 更新文章
        try:
            execute_query("""
                UPDATE article 
                SET title = %s, content = %s, category_id = %s
                WHERE id = %s
            """, (title.strip(), content.strip(), cat_id, article_id), commit=True)
            
            flash('文章更新成功！', 'success')
            return redirect(url_for('admin_dashboard'))
            
        except MySQLdb.Error as e:
            flash(f'更新失败，请稍后重试。错误: {str(e)}', 'error')
            categories = get_all_categories()
            return render_template('admin/article_form.html', 
                                 article=article,
                                 categories=categories, 
                                 action='edit')
    
    # GET请求 - 显示编辑表单
    categories = get_all_categories()
    return render_template('admin/article_form.html', 
                         article=article, 
                         categories=categories, 
                         action='edit')

# 删除文章（使用 POST 方法，防止 CSRF）
@app.route('/admin/article/delete/<int:article_id>', methods=['POST'])
@login_required
def delete_article(article_id):
    # 检查文章是否存在
    article = get_article_by_id(article_id)
    
    if not article:
        flash('文章不存在！', 'error')
        return redirect(url_for('admin_dashboard'))
    
    try:
        execute_query(
            "DELETE FROM article WHERE id = %s", 
            (article_id,), 
            commit=True
        )
        flash('文章删除成功！', 'success')
    except MySQLdb.Error as e:
        flash(f'删除失败，请稍后重试。错误: {str(e)}', 'error')
    
    return redirect(url_for('admin_dashboard'))

# 分类管理页面
@app.route('/admin/categories')
@login_required
def manage_categories():
    categories = get_all_categories()
    return render_template('admin/categories.html', categories=categories)

# 添加分类
@app.route('/admin/category/add', methods=['POST'])
@login_required
def add_category():
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    
    # 输入验证
    is_valid, errors = validate_category_form(name)
    
    if not is_valid:
        for error in errors:
            flash(error, 'error')
        return redirect(url_for('manage_categories'))
    
    # 限制描述长度
    if len(description) > 200:
        flash('分类描述不能超过200个字符', 'error')
        return redirect(url_for('manage_categories'))
    
    try:
        execute_query(
            "INSERT INTO category (name, description) VALUES (%s, %s)", 
            (name, description), 
            commit=True
        )
        flash('分类添加成功！', 'success')
    except MySQLdb.IntegrityError:
        # 分类名重复
        flash('分类名称已存在！', 'error')
    except MySQLdb.Error as e:
        flash(f'添加失败，请稍后重试。错误: {str(e)}', 'error')
    
    return redirect(url_for('manage_categories'))

# 编辑分类
@app.route('/admin/category/edit/<int:category_id>', methods=['POST'])
@login_required
def edit_category(category_id):
    # 检查分类是否存在
    category = get_category_by_id(category_id)
    
    if not category:
        flash('分类不存在！', 'error')
        return redirect(url_for('manage_categories'))
    
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    
    # 输入验证
    is_valid, errors = validate_category_form(name)
    
    if not is_valid:
        for error in errors:
            flash(error, 'error')
        return redirect(url_for('manage_categories'))
    
    # 限制描述长度
    if len(description) > 200:
        flash('分类描述不能超过200个字符', 'error')
        return redirect(url_for('manage_categories'))
    
    try:
        execute_query("""
            UPDATE category 
            SET name = %s, description = %s 
            WHERE id = %s
        """, (name, description, category_id), commit=True)
        flash('分类更新成功！', 'success')
    except MySQLdb.IntegrityError:
        # 分类名重复
        flash('分类名称已存在！', 'error')
    except MySQLdb.Error as e:
        flash(f'更新失败，请稍后重试。错误: {str(e)}', 'error')
    
    return redirect(url_for('manage_categories'))

# 删除分类（使用 POST 方法）
@app.route('/admin/category/delete/<int:category_id>', methods=['POST'])
@login_required
def delete_category(category_id):
    # 检查分类是否存在
    category = get_category_by_id(category_id)
    
    if not category:
        flash('分类不存在！', 'error')
        return redirect(url_for('manage_categories'))
    
    try:
        # 检查是否有文章使用该分类
        result = execute_query(
            "SELECT COUNT(*) as count FROM article WHERE category_id = %s", 
            (category_id,), 
            fetch_one=True
        )
        
        if result and result['count'] > 0:
            flash(f'该分类下还有 {result["count"]} 篇文章，无法删除！', 'error')
        else:
            execute_query(
                "DELETE FROM category WHERE id = %s", 
                (category_id,), 
                commit=True
            )
            flash('分类删除成功！', 'success')
            
    except MySQLdb.Error as e:
        flash(f'删除失败，请稍后重试。错误: {str(e)}', 'error')
    
    return redirect(url_for('manage_categories'))

# ==================== 安全的管理员初始化 ====================

def init_admin_command():
    """
    初始化管理员账号（通过命令行调用）
    这个函数不会通过 Web 路由暴露
    """
    with app.app_context():
        # 检查是否已存在管理员
        result = execute_query(
            "SELECT COUNT(*) as count FROM admin", 
            fetch_one=True
        )
        
        if result and result['count'] == 0:
            # 创建默认管理员
            hashed_password = generate_password_hash('123456')
            execute_query("""
                INSERT INTO admin (username, password) 
                VALUES (%s, %s)
            """, ('admin', hashed_password), commit=True)
            print("✅ 管理员账号创建成功！")
            print("   用户名: admin")
            print("   密码: 123456")
            print("⚠️  请登录后尽快修改密码！")
        else:
            print("ℹ️  管理员账号已存在，无需重复创建")

# 命令行入口
if __name__ == '__main__':
    import sys
    
    # 检查是否是初始化命令
    if len(sys.argv) > 1 and sys.argv[1] == 'init-admin':
        init_admin_command()
    else:
        # 正常启动应用
        # 注意：生产环境请使用 WSGI 服务器，不要直接运行此文件
        print("=" * 50)
        print("🚀 Flask 博客系统启动中...")
        print("=" * 50)
        print(f"🌐 本地访问: http://localhost:5000")
        print(f"🔧 后台管理: http://localhost:5000/admin/login")
        print("=" * 50)
        print("📝 首次运行请先执行: python app.py init-admin")
        print("⚠️  生产环境请设置 FLASK_ENV=production")
        print("=" * 50)
        
        # 只在开发环境开启 debug
        debug_mode = app.config.get('DEBUG', False)
        app.run(debug=debug_mode, host='127.0.0.1', port=5000)