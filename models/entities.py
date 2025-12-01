"""
Domain entities following Domain-Driven Design principles.
These classes represent the core business objects.
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any
from abc import ABC, abstractmethod


@dataclass
class BaseEntity(ABC):
    """Base entity class with common properties."""
    id: Optional[int] = None
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convert entity to dictionary representation."""
        pass
    
    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaseEntity':
        """Create entity from dictionary representation."""
        pass


@dataclass
class Product(BaseEntity):
    """Product entity representing a product in the system."""
    name: str = ""
    category: str = ""
    price: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert product to dictionary representation."""
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'price': self.price
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Product':
        """Create product from dictionary representation."""
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            category=data.get('category', ''),
            price=data.get('price', 0.0)
        )
    
    def __post_init__(self):
        """Validate product data after initialization."""
        if not self.name:
            raise ValueError("Product name cannot be empty")
        if self.price < 0:
            raise ValueError("Product price cannot be negative")


@dataclass
class Category(BaseEntity):
    """Category entity representing a product category."""
    name: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert category to dictionary representation."""
        return {
            'id': self.id,
            'name': self.name
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Category':
        """Create category from dictionary representation."""
        return cls(
            id=data.get('id'),
            name=data.get('name', '')
        )
    
    def __post_init__(self):
        """Validate category data after initialization."""
        if not self.name:
            raise ValueError("Category name cannot be empty")


@dataclass
class Favorite(BaseEntity):
    """Favorite entity representing a user's favorite product."""
    user_id: int = 0
    product_id: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert favorite to dictionary representation."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'product_id': self.product_id
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Favorite':
        """Create favorite from dictionary representation."""
        return cls(
            id=data.get('id'),
            user_id=data.get('user_id', 0),
            product_id=data.get('product_id', 0)
        )
    
    def __post_init__(self):
        """Validate favorite data after initialization."""
        if self.user_id <= 0:
            raise ValueError("User ID must be positive")
        if self.product_id <= 0:
            raise ValueError("Product ID must be positive")


@dataclass
class User(BaseEntity):
    """User entity for authentication."""
    username: str = ""
    password: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert user to dictionary representation."""
        return {
            'id': self.id,
            'username': self.username,
            # Never include password in dictionary representation
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'User':
        """Create user from dictionary representation."""
        return cls(
            id=data.get('id'),
            username=data.get('username', ''),
            password=data.get('password', '')
        )
    
    def __post_init__(self):
        """Validate user data after initialization."""
        if not self.username:
            raise ValueError("Username cannot be empty")
        if not self.password:
            raise ValueError("Password cannot be empty")