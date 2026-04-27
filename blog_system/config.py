# 配置文件
import os

class Config:
    # 基础配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here-keep-it-safe'
    
    # 数据库配置 - 请根据实际情况修改
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = ''  # 你的MySQL密码
    MYSQL_DB = 'blog_system'
    MYSQL_CURSORCLASS = 'DictCursor'  # 返回字典格式的结果