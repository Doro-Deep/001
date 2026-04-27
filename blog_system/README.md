# 入门级个人博客管理系统

这是一个适合计算机新手练手的个人博客管理系统，使用 Python Flask + HTML + CSS + MySQL 开发。代码简洁、注释完善，非常适合学习使用。

## 项目结构

```
blog_system/
├── app.py                 # Flask 应用主文件（核心逻辑）
├── config.py              # 数据库配置文件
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
    │   ├── article.html   # 文章详情页
    │   └── category.html  # 分类文章页
    └── admin/
        ├── base.html      # 后台基础模板
        ├── login.html     # 管理员登录页
        ├── dashboard.html # 文章管理页
        ├── article_form.html # 文章添加/编辑页
        └── categories.html # 分类管理页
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
- ✅ **删除文章**：删除不需要的文章（带确认提示）
- ✅ **分类管理**：添加、编辑、删除文章分类
- ✅ **安全保护**：所有后台操作需要登录验证

## 技术栈

- **后端**：Python 3.8+、Flask 3.0
- **数据库**：MySQL 5.7+ 或 MySQL 8.0
- **前端**：HTML5、CSS3（纯原生，无框架）
- **其他**：Werkzeug（密码加密）、flask-mysqldb（数据库连接）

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

# 安装依赖包
pip install -r requirements.txt
```

### 步骤 4：修改数据库配置

打开 `config.py` 文件，修改数据库连接信息：

```python
class Config:
    # ... 其他配置 ...
    
    # 请根据实际情况修改以下配置
    MYSQL_HOST = 'localhost'      # MySQL 主机地址
    MYSQL_USER = 'root'           # MySQL 用户名
    MYSQL_PASSWORD = ''           # 你的 MySQL 密码（重要！必须修改）
    MYSQL_DB = 'blog_system'      # 数据库名
    # ...
```

**特别注意**：一定要将 `MYSQL_PASSWORD` 改为你的 MySQL 密码！

### 步骤 5：初始化管理员账号

1. 先启动 Flask 应用（见下文步骤 6）
2. 访问 `http://localhost:5000/init-admin`
3. 页面会显示 "管理员账号创建成功！用户名: admin, 密码: 123456"
4. 这个 URL 只能使用一次，再次访问会显示 "管理员账号已存在！"

默认管理员账号：
- 用户名：`admin`
- 密码：`123456`

### 步骤 6：运行 Flask 应用

```bash
cd d:\ai_code\001\blog_system

# 激活虚拟环境（如果使用了虚拟环境）
venv\Scripts\activate

# 运行应用
python app.py
```

看到以下输出说明启动成功：
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.x.x:5000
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

### 管理分类

1. 登录后点击顶部导航的 "分类管理"
2. **添加分类**：在左侧表单填写分类名称和描述，点击 "添加分类"
3. **编辑分类**：点击分类对应的 "编辑" 按钮，修改后保存
4. **删除分类**：点击分类对应的 "删除" 按钮
   - 注意：如果分类下有文章，将无法删除该分类

## 代码学习建议

### 推荐学习顺序

1. **先看 `config.py`**：了解数据库配置
2. **再看 `schema.sql`**：理解数据库表结构
3. **重点看 `app.py`**：这是核心文件，包含所有路由逻辑
4. **然后看模板文件**：从 `templates/base.html` 开始，理解模板继承
5. **最后看 CSS**：`static/css/style.css` 包含所有样式

### `app.py` 核心模块说明

- **第 1-10 行**：导入必要的模块
- **第 12-15 行**：初始化 Flask 应用和 MySQL
- **第 18-24 行**：登录验证装饰器（重要！理解装饰器模式）
- **第 27-60 行**：前端页面路由（首页、详情页、分类页）
- **第 63-200 行**：后台管理路由（登录、退出、文章CRUD、分类CRUD）
- **第 203-220 行**：初始化管理员账号的路由

### 核心知识点

1. **Flask 路由**：`@app.route()` 装饰器
2. **模板渲染**：`render_template()` 函数
3. **请求处理**：`request.method`、`request.form`
4. **Session 管理**：`session` 对象（登录状态保持）
5. **数据库操作**：`mysql.connection.cursor()`、`execute()`、`commit()`
6. **密码加密**：`generate_password_hash()`、`check_password_hash()`
7. **装饰器**：`@login_required` 自定义装饰器
8. **模板继承**：`{% extends %}`、`{% block %}`
9. **消息闪现**：`flash()`、`get_flashed_messages()`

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
然后修改 `app.py` 中的导入方式（通常不需要，flask-mysqldb 内部使用的就是 mysqlclient）

### Q2: 提示 "Access denied for user 'root'@'localhost'"

**原因**：数据库配置中的用户名或密码错误

**解决方法**：
1. 检查 `config.py` 中的 `MYSQL_USER` 和 `MYSQL_PASSWORD`
2. 确保 MySQL 服务正在运行
3. 测试 MySQL 命令行能否登录：`mysql -u root -p`

### Q3: 提示 "Table 'blog_system.xxx' doesn't exist"

**原因**：数据库表没有创建成功

**解决方法**：
1. 确认已经执行了 `schema.sql` 中的 SQL 语句
2. 检查数据库中是否存在 `blog_system` 数据库
3. 检查该数据库下是否有 `admin`、`category`、`article` 三张表

### Q4: 登录时提示 "用户名或密码错误"

**原因**：管理员账号没有初始化

**解决方法**：
1. 确保已经访问过 `http://localhost:5000/init-admin`
2. 检查数据库 `admin` 表中是否有数据
3. 默认账号：admin / 123456

### Q5: 如何修改管理员密码？

**方式一**：直接修改代码（不推荐）
- 修改 `app.py` 中 `init_admin` 路由的密码，然后重新初始化

**方式二**：通过数据库修改（推荐学习）
1. 在 Python 中生成新密码的哈希值：
```python
from werkzeug.security import generate_password_hash
print(generate_password_hash('你的新密码'))
```
2. 复制输出的哈希值
3. 使用 MySQL 命令更新：
```sql
UPDATE admin SET password = '复制的哈希值' WHERE username = 'admin';
```

## 扩展练习（适合进阶学习）

如果你想进一步学习，可以尝试以下扩展功能：

1. **文章分页**：当文章很多时，添加分页功能
2. **文章搜索**：添加按标题或内容搜索文章的功能
3. **用户注册**：支持多用户注册和登录
4. **文章评论**：允许访客在文章下发表评论
5. **富文本编辑器**：集成 CKEditor 或 TinyMCE，支持图文混排
6. **文章标签**：除了分类，再添加标签系统
7. **访问统计**：统计文章的访问量
8. **RSS 订阅**：生成 RSS 订阅源
9. **响应式优化**：进一步优化移动端显示效果
10. **部署上线**：将项目部署到云服务器

## 技术支持

如果你在学习过程中遇到问题，可以：

1. 仔细检查代码拼写（Python 对缩进敏感！）
2. 查看命令行的错误提示
3. 使用 print() 语句调试变量值
4. 参考 Flask 官方文档：https://flask.palletsprojects.com/

## 写在最后

这个博客系统特意设计得简洁易懂，没有使用任何复杂的前端框架（如 Vue、React），也没有使用 ORM 框架（如 SQLAlchemy），目的就是让你能看到最原始的 Web 开发流程。

通过学习这个项目，你将掌握：
- Web 应用的基本架构
- 前后端如何交互
- 数据库如何设计和操作
- 用户认证的基本原理
- 代码组织和模块化

加油！编程是一门需要动手实践的技能，多敲代码、多调试、多思考，你一定能掌握！

---

**项目创建时间**：2024年  
**适用人群**：Python 初学者、Web 开发入门者  
**学习难度**：⭐⭐（入门级）