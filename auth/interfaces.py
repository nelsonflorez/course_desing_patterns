"""
Authentication interfaces following Strategy pattern.
Defines contracts for different authentication strategies.
"""
from abc import ABC, abstractmethod
from typing import Optional
from models.entities import User


class IAuthenticationStrategy(ABC):
    """Interface for authentication strategies."""
    
    @abstractmethod
    def authenticate(self, username: str, password: str) -> Optional[str]:
        """Authenticate user and return token if successful."""
        pass
    
    @abstractmethod
    def validate_token(self, token: str) -> bool:
        """Validate authentication token."""
        pass
    
    @abstractmethod
    def get_user_from_token(self, token: str) -> Optional[User]:
        """Get user information from token."""
        pass


class ITokenGenerator(ABC):
    """Interface for token generation strategies."""
    
    @abstractmethod
    def generate_token(self, user: User) -> str:
        """Generate authentication token for user."""
        pass
    
    @abstractmethod
    def decode_token(self, token: str) -> Optional[dict]:
        """Decode token and return user information."""
        pass