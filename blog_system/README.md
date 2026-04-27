# 入门级个人博客管理系统

这是一个适合计算机新手练手的个人博客管理系统，使用 Python Flask + HTML + CSS + MySQL 开发。代码简洁、注释完善，非常适合学习使用。

**⚠️ 安全提醒**：本项目已进行全面安全修复，包括 XSS 防护、CSRF 保护、安全配置等。

## 项目结构

```
blog_system/
├── app.py                 # Flask 应用主文件（核心逻辑）
├── config.py              # 数据库配置文件（支持开发/生产环境）
├── requirements.txt       # Python 依赖包列表
├── schema.sql             # 数据库表设计
├── README.md              # 项目说明文档
├── static/
│   └── css/
│       └── style.css      # 全局样式文件
└── templates/
    ├── base.html          # 前端基础模板
    ├── front/
    │   ├── index.html     # 首页
    │   ├── article.html   # 文章详情页（已修复 XSS）
    │   └── category.html  # 分类文章页
    └── admin/
        ├── base.html      # 后台基础模板
        ├── login.html     # 管理员登录页（CSRF 保护）
        ├── dashboard.html # 文章管理页（删除操作改为 POST）
        ├── article_form.html # 文章添加/编辑页（CSRF 保护）
        └── categories.html # 分类管理页（全面 CSRF 保护）
```

## 功能特性

### 前端功能
- ✅ **首页文章展示**：按时间倒序显示所有文章，支持文章摘要
- ✅ **文章分类**：侧边栏显示所有分类，点击可查看该分类下的文章
- ✅ **文章详情页**：查看完整文章内容，显示分类和发布时间

### 后台管理功能
- ✅ **管理员登录**：安全的登录认证，密码加密存储
- ✅ **发布文章**：支持添加文章标题、内容和分类
- ✅ **编辑文章**：修改已发布的文章内容
- ✅ **删除文章**：删除不需要的文章（使用 POST 方法，CSRF 保护）
- ✅ **分类管理**：添加、编辑、删除文章分类
- ✅ **安全保护**：所有后台操作需要登录验证

### 安全特性（已修复）
- ✅ **XSS 防护**：使用安全的 `|nl2br` 过滤器替代危险的 `|safe`
- ✅ **CSRF 保护**：所有 POST 表单都有 CSRF 令牌验证
- ✅ **安全配置**：区分开发/生产环境，生产环境强制使用环境变量
- ✅ **数据库安全**：使用参数化查询，防止 SQL 注入
- ✅ **密码安全**：使用 Werkzeug 的强密码哈希
- ✅ **安全操作**：删除和退出登录使用 POST 方法，防止链接攻击

## 技术栈

- **后端**：Python 3.8+、Flask 3.0
- **数据库**：MySQL 5.7+ 或 MySQL 8.0
- **前端**：HTML5、CSS3（纯原生，无框架）
- **安全**：Flask-WTF（CSRF 保护）、Werkzeug（密码加密）
- **数据库连接**：flask-mysqldb

## 数据库表设计

系统包含 3 张核心表：

### 1. admin（管理员表）
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | INT | 主键，自增 |
| username | VARCHAR(50) | 用户名，唯一 |
| password | VARCHAR(255) | 密码（加密存储） |
| created_at | TIMESTAMP | 创建时间 |

### 2. category（分类表）
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | INT | 主键，自增 |
| name | VARCHAR(50) | 分类名称，唯一 |
| description | VARCHAR(200) | 分类描述 |
| created_at | TIMESTAMP | 创建时间 |

### 3. article（文章表）
| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | INT | 主键，自增 |
| title | VARCHAR(200) | 文章标题 |
| content | TEXT | 文章内容 |
| category_id | INT | 分类ID，外键关联category表 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间（自动更新） |

## 安装步骤

### 步骤 1：安装 MySQL 数据库

1. 下载并安装 MySQL（推荐 MySQL 8.0）
2. 记住 MySQL 的 root 密码
3. 确保 MySQL 服务正在运行

### 步骤 2：创建数据库和表

有两种方式可以创建数据库：

**方式一：使用 MySQL 命令行**

```bash
# 登录 MySQL
mysql -u root -p

# 执行 SQL 文件
source d:/ai_code/001/blog_system/schema.sql
```

**方式二：使用 MySQL 可视化工具（如 Navicat、phpMyAdmin）**

1. 打开可视化工具，连接到 MySQL
2. 新建查询，复制 `schema.sql` 文件中的所有内容
3. 执行查询

### 步骤 3：安装 Python 依赖

打开命令行，进入项目目录：

```bash
cd d:\ai_code\001\blog_system

# 安装虚拟环境（可选但推荐）
python -m venv venv

# Windows 激活虚拟环境
venv\Scripts\activate

# 安装依赖包（包含 Flask-WTF 用于 CSRF 保护）
pip install -r requirements.txt
```

### 步骤 4：修改数据库配置

**方式一：修改配置文件（开发环境）**

打开 `config.py` 文件，修改数据库连接信息：

```python
class Config:
    # ... 其他配置 ...
    
    # 请根据实际情况修改以下配置
    MYSQL_HOST = 'localhost'      # MySQL 主机地址
    MYSQL_USER = 'root'           # MySQL 用户名
    MYSQL_PASSWORD = '你的密码'    # 你的 MySQL 密码（重要！必须修改）
    MYSQL_DB = 'blog_system'      # 数据库名
    # ...
```

**方式二：使用环境变量（推荐，生产环境）**

```bash
# Windows 设置环境变量
set MYSQL_PASSWORD=你的密码
set SECRET_KEY=你的安全密钥
```

### 步骤 5：初始化管理员账号（重要！已变更）

**⚠️ 安全改进**：不再通过 Web URL 初始化，改用命令行方式，防止时间窗口攻击。

```bash
cd d:\ai_code\001\blog_system

# 激活虚拟环境（如果使用了）
venv\Scripts\activate

# 执行初始化命令
python app.py init-admin
```

成功后会显示：
```
✅ 管理员账号创建成功！
   用户名: admin
   密码: 123456
⚠️  请登录后尽快修改密码！
```

默认管理员账号：
- 用户名：`admin`
- 密码：`123456`

### 步骤 6：运行 Flask 应用

```bash
cd d:\ai_code\001\blog_system

# 激活虚拟环境（如果使用了虚拟环境）
venv\Scripts\activate

# 运行应用（开发环境）
python app.py
```

看到以下输出说明启动成功：
```
==================================================
🚀 Flask 博客系统启动中...
==================================================
🌐 本地访问: http://localhost:5000
🔧 后台管理: http://localhost:5000/admin/login
==================================================
📝 首次运行请先执行: python app.py init-admin
⚠️  生产环境请设置 FLASK_ENV=production
==================================================
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

## 访问地址

### 前端页面
- **首页**：http://localhost:5000/
- **文章详情页**：点击文章标题或"阅读更多"
- **分类文章页**：点击侧边栏的分类名称

### 后台管理
- **登录页面**：http://localhost:5000/admin/login
- **文章管理**：登录后自动跳转
- **分类管理**：点击顶部导航的"分类管理"

## 使用说明

### 发布文章

1. 登录后台管理
2. 点击页面右上角的 "发布新文章" 按钮
3. 填写文章标题、选择分类（可选）、输入文章内容
4. 点击 "发布文章" 按钮
5. 发布成功后会自动跳转到文章列表

### 编辑文章

1. 在文章列表中找到要编辑的文章
2. 点击该文章对应的 "编辑" 按钮
3. 修改文章内容
4. 点击 "保存修改" 按钮

### 删除文章

1. 在文章列表中找到要删除的文章
2. 点击该文章对应的 "删除" 按钮
3. 在弹出的确认框中点击 "确定"
4. 文章将被永久删除

**⚠️ 安全说明**：删除操作使用 POST 方法并带有 CSRF 令牌，防止恶意链接攻击。

### 管理分类

1. 登录后点击顶部导航的 "分类管理"
2. **添加分类**：在左侧表单填写分类名称和描述，点击 "添加分类"
3. **编辑分类**：点击分类对应的 "编辑" 按钮，修改后保存
4. **删除分类**：点击分类对应的 "删除" 按钮
   - 注意：如果分类下有文章，将无法删除该分类

## 安全修复详情

### 1. XSS 跨站脚本攻击修复

**修复前（危险）**：
```jinja2
{{ article.content|replace('\n', '<br>')|safe }}
```

**修复后（安全）**：
```jinja2
{{ article.content|nl2br }}
```

**实现原理**：
- 在 `app.py` 中添加了自定义 `nl2br` 过滤器
- 先使用 `markupsafe.escape()` 转义所有 HTML 特殊字符
- 然后再安全地将换行符转换为 `<br>`
- 这样既保留了换行显示，又防止了 XSS 攻击

### 2. CSRF 跨站请求伪造修复

**修复内容**：
- 所有 POST 表单都添加了 `{{ csrf_token() }}` 隐藏字段
- 删除操作从 `<a href="...">` 链接改为 `<form method="POST">` 表单
- 退出登录从 GET 改为 POST 方法

**保护效果**：
- 攻击者无法构造恶意链接删除数据
- 所有修改操作都需要有效的 CSRF 令牌
- 令牌由服务器生成，攻击者无法伪造

### 3. 配置安全修复

**修复内容**：
- 添加了 `DevelopmentConfig` 和 `ProductionConfig` 区分环境
- 生产环境强制要求设置 `SECRET_KEY` 和 `MYSQL_PASSWORD` 环境变量
- 开发环境自动生成安全的随机密钥（每次启动不同）
- 默认只监听 `127.0.0.1`，不对外暴露

**配置示例**：
```bash
# 生产环境必须设置
set FLASK_ENV=production
set SECRET_KEY=your_very_secret_key_here
set MYSQL_PASSWORD=your_mysql_password
```

### 4. 数据库资源泄漏修复

**修复前**：
```python
cur = mysql.connection.cursor()
cur.execute("SELECT ...")  # 如果这里抛出异常...
result = cur.fetchall()
cur.close()  # ...这行不会执行！
```

**修复后**：
```python
def execute_query(query, params=None, fetch_one=False, fetch_all=False, commit=False):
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
        cur.close()  # 无论是否出错，都会执行
```

### 5. 输入验证添加

**新增验证函数**：
```python
def validate_article_form(title, content):
    """验证文章表单输入"""
    errors = []
    
    title = title.strip() if title else ''
    content = content.strip() if content else ''
    
    if not title:
        errors.append('文章标题不能为空')
    elif len(title) > 200:
        errors.append('文章标题不能超过200个字符')
    
    if not content:
        errors.append('文章内容不能为空')
    elif len(content) > 50000:
        errors.append('文章内容不能超过50000个字符')
    
    return len(errors) == 0, errors
```

### 6. 管理员初始化安全修复

**修复前**：
- 通过 Web URL `/init-admin` 初始化
- 攻击者可以在真实管理员之前访问

**修复后**：
- 通过命令行 `python app.py init-admin` 初始化
- 只能在服务器本地执行
- 无法通过 Web 访问

## 安全最佳实践

### 开发环境
- ✅ 使用 `DEBUG=True` 方便调试
- ✅ 自动生成临时密钥
- ✅ 只监听 `127.0.0.1`

### 生产环境
- ⚠️ 必须设置 `FLASK_ENV=production`
- ⚠️ 必须设置 `SECRET_KEY` 环境变量
- ⚠️ 必须设置 `MYSQL_PASSWORD` 环境变量
- ⚠️ 使用 WSGI 服务器（如 Gunicorn）而不是 `python app.py`
- ⚠️ 配置 HTTPS

### 密码安全
- ✅ 使用 `werkzeug.security.generate_password_hash` 生成哈希
- ✅ 使用 `werkzeug.security.check_password_hash` 验证密码
- ⚠️ 永远不要在代码中硬编码密码
- ⚠️ 建议用户首次登录后修改默认密码

## 代码学习建议

### 推荐学习顺序

1. **先看 `config.py`**：了解数据库配置和安全配置
2. **再看 `schema.sql`**：理解数据库表结构
3. **重点看 `app.py`**：这是核心文件，包含所有路由逻辑和安全措施
4. **然后看模板文件**：从 `templates/base.html` 开始，理解模板继承
5. **最后看 CSS**：`static/css/style.css` 包含所有样式

### `app.py` 核心模块说明

- **第 1-40 行**：导入模块、配置初始化、CSRF 保护、安全过滤器
- **第 42-110 行**：辅助函数（数据库操作、输入验证、安全重定向）
- **第 112-137 行**：登录验证装饰器
- **第 140-200 行**：前端页面路由（首页、详情页、分类页）
- **第 203-543 行**：后台管理路由（登录、退出、文章CRUD、分类CRUD）
- **第 546-595 行**：命令行初始化、应用启动

### 安全相关知识点

1. **XSS 防护**：`markupsafe.escape()`、自定义 `nl2br` 过滤器
2. **CSRF 防护**：`flask_wtf.csrf.CSRFProtect`、`{{ csrf_token() }}`
3. **SQL 注入防护**：参数化查询 `cur.execute(sql, params)`
4. **密码安全**：`generate_password_hash()`、`check_password_hash()`
5. **安全配置**：环境变量、开发/生产环境分离
6. **安全操作**：修改操作使用 POST 方法

## 常见问题

### Q1: 安装 flask-mysqldb 失败怎么办？

**解决方法**：

方式一：先安装 MySQL Connector/Python
- 下载地址：https://dev.mysql.com/downloads/connector/python/
- 安装后再执行 `pip install flask-mysqldb`

方式二：使用 mysqlclient 代替
```bash
pip install mysqlclient
```

### Q2: 提示 "Access denied for user 'root'@'localhost'"

**原因**：数据库配置中的用户名或密码错误

**解决方法**：
1. 检查 `config.py` 中的 `MYSQL_PASSWORD`
2. 或者设置环境变量：`set MYSQL_PASSWORD=你的密码`

### Q3: 提示 "The CSRF token is missing"

**原因**：表单缺少 CSRF 令牌，或者令牌过期

**解决方法**：
1. 确保表单中包含 `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`
2. 刷新页面重新获取令牌

### Q4: 登录时提示 "用户名或密码错误"

**原因**：管理员账号没有初始化，或者密码错误

**解决方法**：
1. 确保执行了 `python app.py init-admin`
2. 默认账号：admin / 123456

### Q5: 如何修改管理员密码？

**方式一：通过 Python 脚本**

```python
from werkzeug.security import generate_password_hash

# 生成新密码的哈希值
new_hash = generate_password_hash('你的新密码')
print(new_hash)

# 然后在 MySQL 中执行：
# UPDATE admin SET password = '复制上面的哈希值' WHERE username = 'admin';
```

## 扩展练习（适合进阶学习）

如果你想进一步学习，可以尝试以下扩展功能：

1. **文章分页**：当文章很多时，添加分页功能
2. **文章搜索**：添加按标题或内容搜索文章的功能
3. **用户注册**：支持多用户注册和登录
4. **文章评论**：允许访客在文章下发表评论（注意 XSS 防护）
5. **富文本编辑器**：集成 CKEditor 或 TinyMCE，支持图文混排
6. **文章标签**：除了分类，再添加标签系统
7. **访问统计**：统计文章的访问量
8. **文件上传**：支持上传图片等文件（注意安全验证）
9. **API 接口**：添加 RESTful API 支持
10. **部署上线**：将项目部署到云服务器

## 技术支持

如果你在学习过程中遇到问题，可以：

1. 仔细检查代码拼写（Python 对缩进敏感！）
2. 查看命令行的错误提示
3. 使用 print() 语句调试变量值
4. 参考 Flask 官方文档：https://flask.palletsprojects.com/
5. 参考 Flask-WTF 文档：https://flask-wtf.readthedocs.io/

## 写在最后

这个博客系统特意设计得简洁易懂，没有使用任何复杂的前端框架（如 Vue、React），也没有使用 ORM 框架（如 SQLAlchemy），目的就是让你能看到最原始的 Web 开发流程。

**特别强调**：
- 本项目已进行全面安全修复，适合学习 Web 安全知识
- 理解这些安全问题是成为优秀开发者的必经之路
- 永远不要在生产环境使用存在安全漏洞的代码

通过学习这个项目，你将掌握：
- Web 应用的基本架构
- 前后端如何交互
- 数据库如何设计和操作
- 用户认证的基本原理
- **Web 安全的最佳实践** ⭐

加油！编程是一门需要动手实践的技能，多敲代码、多调试、多思考，你一定能掌握！

---

**项目创建时间**：2024年  
**安全修复时间**：2024年  
**适用人群**：Python 初学者、Web 开发入门者  
**学习难度**：⭐⭐（入门级）+ ⭐（安全进阶）