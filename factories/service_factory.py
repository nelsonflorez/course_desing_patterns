"""
Service Factory implementing Factory pattern.
Centralizes creation and configuration of services and repositories.
"""
from typing import Dict, Any
from repositories.json_repository import ProductRepository, CategoryRepository, FavoriteRepository
from services.business_services import ProductService, CategoryService, FavoriteService
from auth.simple_auth import AuthenticationService
from repositories.interfaces import IProductRepository, ICategoryRepository, IFavoriteRepository


class ServiceFactory:
    """
    Factory for creating services and repositories.
    Implements Factory pattern and manages dependencies.
    """
    
    def __init__(self):
        self._repositories: Dict[str, Any] = {}
        self._services: Dict[str, Any] = {}
    
    def get_product_repository(self) -> IProductRepository:
        """Get or create product repository instance."""
        if 'product' not in self._repositories:
            self._repositories['product'] = ProductRepository()
        return self._repositories['product']
    
    def get_category_repository(self) -> ICategoryRepository:
        """Get or create category repository instance."""
        if 'category' not in self._repositories:
            self._repositories['category'] = CategoryRepository()
        return self._repositories['category']
    
    def get_favorite_repository(self) -> IFavoriteRepository:
        """Get or create favorite repository instance."""
        if 'favorite' not in self._repositories:
            self._repositories['favorite'] = FavoriteRepository()
        return self._repositories['favorite']
    
    def get_product_service(self) -> ProductService:
        """Get or create product service instance."""
        if 'product' not in self._services:
            product_repo = self.get_product_repository()
            self._services['product'] = ProductService(product_repo)
        return self._services['product']
    
    def get_category_service(self) -> CategoryService:
        """Get or create category service instance."""
        if 'category' not in self._services:
            category_repo = self.get_category_repository()
            product_repo = self.get_product_repository()
            self._services['category'] = CategoryService(category_repo, product_repo)
        return self._services['category']
    
    def get_favorite_service(self) -> FavoriteService:
        """Get or create favorite service instance."""
        if 'favorite' not in self._services:
            favorite_repo = self.get_favorite_repository()
            product_repo = self.get_product_repository()
            self._services['favorite'] = FavoriteService(favorite_repo, product_repo)
        return self._services['favorite']
    
    def get_auth_service(self) -> AuthenticationService:
        """Get or create authentication service instance."""
        if 'auth' not in self._services:
            self._services['auth'] = AuthenticationService()
        return self._services['auth']
    
    def clear_cache(self):
        """Clear cached instances (useful for testing)."""
        self._repositories.clear()
        self._services.clear()


# Global factory instance (Singleton-like behavior)
service_factory = ServiceFactory()