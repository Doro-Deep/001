# 配置文件
import os
import secrets

class Config:
    # SECRET_KEY 用于 Session 加密和 CSRF 保护
    # 优先从环境变量读取，如果没有则生成一个临时的（仅开发环境）
    SECRET_KEY = os.environ.get('SECRET_KEY')
    
    # 如果没有设置环境变量，在开发模式下生成随机密钥
    # 生产环境必须设置环境变量！
    if not SECRET_KEY:
        # 生成一个安全的随机密钥（每次启动都不一样）
        SECRET_KEY = secrets.token_hex(32)
        print("⚠️  警告: SECRET_KEY 未设置环境变量，使用临时生成的密钥")
        print("⚠️  生产环境请设置: set SECRET_KEY=你的安全密钥")
    
    # 数据库配置 - 请根据实际情况修改
    MYSQL_HOST = os.environ.get('MYSQL_HOST') or 'localhost'
    MYSQL_USER = os.environ.get('MYSQL_USER') or 'root'
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD') or ''  # 你的MySQL密码
    MYSQL_DB = os.environ.get('MYSQL_DB') or 'blog_system'
    MYSQL_CURSORCLASS = 'DictCursor'  # 返回字典格式的结果
    
    # CSRF 保护配置（Flask-WTF）
    WTF_CSRF_ENABLED = True
    WTF_CSRF_SECRET_KEY = SECRET_KEY

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    
class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    
    # 生产环境强制要求从环境变量读取敏感配置
    def __init__(self):
        # 检查必须的环境变量
        required_vars = ['SECRET_KEY', 'MYSQL_PASSWORD']
        missing = [var for var in required_vars if not os.environ.get(var)]
        
        if missing:
            raise ValueError(
                f"生产环境必须设置以下环境变量: {', '.join(missing)}"
            )
        
        super().__init__()

# 根据环境变量选择配置
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

def get_config():
    """根据环境变量返回对应的配置类"""
    env = os.environ.get('FLASK_ENV') or 'default'
    return config.get(env, config['default'])