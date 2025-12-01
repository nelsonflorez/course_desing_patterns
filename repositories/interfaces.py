"""
Repository interfaces following the Repository pattern.
Defines contracts for data access operations.
"""
from abc import ABC, abstractmethod
from typing import List, Optional, TypeVar, Generic
from models.entities import BaseEntity, Product, Category, Favorite

T = TypeVar('T', bound=BaseEntity)


class IRepository(ABC, Generic[T]):
    """Generic repository interface for CRUD operations."""
    
    @abstractmethod
    def get_all(self) -> List[T]:
        """Get all entities."""
        pass
    
    @abstractmethod
    def get_by_id(self, entity_id: int) -> Optional[T]:
        """Get entity by ID."""
        pass
    
    @abstractmethod
    def create(self, entity: T) -> T:
        """Create new entity."""
        pass
    
    @abstractmethod
    def update(self, entity: T) -> T:
        """Update existing entity."""
        pass
    
    @abstractmethod
    def delete(self, entity_id: int) -> bool:
        """Delete entity by ID."""
        pass


class IProductRepository(IRepository[Product]):
    """Product repository interface with specific operations."""
    
    @abstractmethod
    def get_by_category(self, category: str) -> List[Product]:
        """Get products by category."""
        pass
    
    @abstractmethod
    def search_by_name(self, name: str) -> List[Product]:
        """Search products by name."""
        pass


class ICategoryRepository(IRepository[Category]):
    """Category repository interface with specific operations."""
    
    @abstractmethod
    def get_by_name(self, name: str) -> Optional[Category]:
        """Get category by name."""
        pass
    
    @abstractmethod
    def delete_by_name(self, name: str) -> bool:
        """Delete category by name."""
        pass


class IFavoriteRepository(IRepository[Favorite]):
    """Favorite repository interface with specific operations."""
    
    @abstractmethod
    def get_by_user_id(self, user_id: int) -> List[Favorite]:
        """Get favorites by user ID."""
        pass
    
    @abstractmethod
    def get_by_user_and_product(self, user_id: int, product_id: int) -> Optional[Favorite]:
        """Get favorite by user and product ID."""
        pass
    
    @abstractmethod
    def delete_by_user_and_product(self, user_id: int, product_id: int) -> bool:
        """Delete favorite by user and product ID."""
        pass