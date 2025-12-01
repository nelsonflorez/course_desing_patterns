"""
Simple authentication implementation.
Implements Strategy pattern for authentication.
"""
import hashlib
import time
from typing import Optional
from auth.interfaces import IAuthenticationStrategy, ITokenGenerator
from models.entities import User
from config.settings import config
from exceptions.custom_exceptions import AuthenticationError


class SimpleTokenGenerator(ITokenGenerator):
    """Simple token generator implementation."""
    
    def generate_token(self, user: User) -> str:
        """Generate simple token based on user and timestamp."""
        # In a real application, use proper JWT or similar
        timestamp = str(int(time.time()))
        token_data = f"{user.username}:{timestamp}:{config.AUTH_TOKEN}"
        return hashlib.md5(token_data.encode()).hexdigest()
    
    def decode_token(self, token: str) -> Optional[dict]:
        """Decode token - simplified implementation."""
        # In a real application, properly decode JWT
        if token == config.AUTH_TOKEN:
            return {"username": config.DEFAULT_USERNAME}
        return None


class SimpleAuthenticationStrategy(IAuthenticationStrategy):
    """Simple authentication strategy implementation."""
    
    def __init__(self, token_generator: ITokenGenerator = None):
        self.token_generator = token_generator or SimpleTokenGenerator()
    
    def authenticate(self, username: str, password: str) -> Optional[str]:
        """Authenticate user with simple username/password check."""
        if username == config.DEFAULT_USERNAME and password == config.DEFAULT_PASSWORD:
            user = User(id=1, username=username, password=password)
            return config.AUTH_TOKEN  # Simplified - return configured token
        return None
    
    def validate_token(self, token: str) -> bool:
        """Validate authentication token."""
        return token == config.AUTH_TOKEN
    
    def get_user_from_token(self, token: str) -> Optional[User]:
        """Get user information from token."""
        if self.validate_token(token):
            return User(id=1, username=config.DEFAULT_USERNAME, password="")
        return None


class AuthenticationService:
    """Authentication service using Strategy pattern."""
    
    def __init__(self, strategy: IAuthenticationStrategy = None):
        self._strategy = strategy or SimpleAuthenticationStrategy()
    
    def set_strategy(self, strategy: IAuthenticationStrategy):
        """Change authentication strategy at runtime."""
        self._strategy = strategy
    
    def login(self, username: str, password: str) -> str:
        """Login user and return token."""
        token = self._strategy.authenticate(username, password)
        if not token:
            raise AuthenticationError("Invalid username or password")
        return token
    
    def validate_token(self, token: str) -> bool:
        """Validate authentication token."""
        return self._strategy.validate_token(token)
    
    def get_current_user(self, token: str) -> User:
        """Get current user from token."""
        user = self._strategy.get_user_from_token(token)
        if not user:
            raise AuthenticationError("Invalid or expired token")
        return user