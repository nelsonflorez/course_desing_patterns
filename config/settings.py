"""
Configuration settings for the application.
Implements Singleton pattern for centralized configuration.
"""
import os
from typing import Dict, Any


class Config:
    """Singleton configuration class following the Singleton pattern."""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._load_config()
            Config._initialized = True
    
    def _load_config(self):
        """Load configuration from environment variables with defaults."""
        self.DATABASE_FILE = os.getenv('DATABASE_FILE', 'db.json')
        self.FAVORITES_FILE = os.getenv('FAVORITES_FILE', 'favorites.json')
        
        # Authentication settings
        self.AUTH_TOKEN = os.getenv('AUTH_TOKEN', 'abcd1234')
        self.DEFAULT_USERNAME = os.getenv('DEFAULT_USERNAME', 'student')
        self.DEFAULT_PASSWORD = os.getenv('DEFAULT_PASSWORD', 'desingp')
        
        # Flask settings
        self.DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
        self.HOST = os.getenv('HOST', '127.0.0.1')
        self.PORT = int(os.getenv('PORT', '5000'))
        
        # Logging settings
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
        self.LOG_FILE = os.getenv('LOG_FILE', 'app.log')
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key."""
        return getattr(self, key, default)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            key: value for key, value in self.__dict__.items()
            if not key.startswith('_')
        }


# Global configuration instance
config = Config()