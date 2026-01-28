import os

class Config:
    SECRET_KEY = 'super-ai-polaris-secret-key-2024'
    
    # MySQL configuration for WAMP with vision_ai database
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = 'mysan#$@890'  # No password
    MYSQL_DB = 'vision ai'  # Your existing database name
    MYSQL_PORT = 3306
    
    # JWT configuration
    JWT_SECRET = 'jwt-secret-key-for-super-ai'
    JWT_EXPIRY = 24  # hours