"""
JSON-based repository implementations.
Implements Repository pattern with JSON file storage.
"""
import json
import os
from typing import List, Optional, Dict, Any, Type
from repositories.interfaces import IProductRepository, ICategoryRepository, IFavoriteRepository
from models.entities import Product, Category, Favorite, BaseEntity
from exceptions.custom_exceptions import DatabaseError, NotFoundError
from config.settings import config


class JsonRepository:
    """Base JSON repository with common file operations."""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Ensure the JSON file exists with proper structure."""
        if not os.path.exists(self.file_path):
            initial_data = {
                "products": [],
                "categories": [],
                "favorites": []
            }
            self._write_data(initial_data)
    
    def _read_data(self) -> Dict[str, Any]:
        """Read data from JSON file."""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            raise DatabaseError(f"Failed to read data from {self.file_path}: {str(e)}")
    
    def _write_data(self, data: Dict[str, Any]):
        """Write data to JSON file."""
        try:
            with open(self.file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
        except Exception as e:
            raise DatabaseError(f"Failed to write data to {self.file_path}: {str(e)}")
    
    def _get_next_id(self, entities: List[Dict[str, Any]]) -> int:
        """Get next available ID for entities."""
        if not entities:
            return 1
        return max(entity.get('id', 0) for entity in entities) + 1


class ProductRepository(JsonRepository, IProductRepository):
    """JSON-based product repository implementation."""
    
    def __init__(self):
        super().__init__(config.DATABASE_FILE)
    
    def get_all(self) -> List[Product]:
        """Get all products."""
        data = self._read_data()
        products_data = data.get('products', [])
        return [Product.from_dict(product_data) for product_data in products_data]
    
    def get_by_id(self, entity_id: int) -> Optional[Product]:
        """Get product by ID."""
        products = self.get_all()
        return next((product for product in products if product.id == entity_id), None)
    
    def get_by_category(self, category: str) -> List[Product]:
        """Get products by category."""
        products = self.get_all()
        return [product for product in products if product.category.lower() == category.lower()]
    
    def search_by_name(self, name: str) -> List[Product]:
        """Search products by name."""
        products = self.get_all()
        return [product for product in products if name.lower() in product.name.lower()]
    
    def create(self, entity: Product) -> Product:
        """Create new product."""
        data = self._read_data()
        products_data = data.get('products', [])
        
        # Assign new ID if not provided
        if entity.id is None:
            entity.id = self._get_next_id(products_data)
        
        # Check for duplicate ID
        if any(p.get('id') == entity.id for p in products_data):
            raise DatabaseError(f"Product with ID {entity.id} already exists")
        
        products_data.append(entity.to_dict())
        data['products'] = products_data
        self._write_data(data)
        
        return entity
    
    def update(self, entity: Product) -> Product:
        """Update existing product."""
        if entity.id is None:
            raise ValueError("Product ID is required for update")
        
        data = self._read_data()
        products_data = data.get('products', [])
        
        for i, product_data in enumerate(products_data):
            if product_data.get('id') == entity.id:
                products_data[i] = entity.to_dict()
                data['products'] = products_data
                self._write_data(data)
                return entity
        
        raise NotFoundError(f"Product with ID {entity.id} not found")
    
    def delete(self, entity_id: int) -> bool:
        """Delete product by ID."""
        data = self._read_data()
        products_data = data.get('products', [])
        
        original_length = len(products_data)
        products_data = [p for p in products_data if p.get('id') != entity_id]
        
        if len(products_data) == original_length:
            return False
        
        data['products'] = products_data
        self._write_data(data)
        return True


class CategoryRepository(JsonRepository, ICategoryRepository):
    """JSON-based category repository implementation."""
    
    def __init__(self):
        super().__init__(config.DATABASE_FILE)
    
    def get_all(self) -> List[Category]:
        """Get all categories."""
        data = self._read_data()
        categories_data = data.get('categories', [])
        return [Category.from_dict(category_data) for category_data in categories_data]
    
    def get_by_id(self, entity_id: int) -> Optional[Category]:
        """Get category by ID."""
        categories = self.get_all()
        return next((category for category in categories if category.id == entity_id), None)
    
    def get_by_name(self, name: str) -> Optional[Category]:
        """Get category by name."""
        categories = self.get_all()
        return next((category for category in categories if category.name.lower() == name.lower()), None)
    
    def create(self, entity: Category) -> Category:
        """Create new category."""
        # Check if category already exists
        if self.get_by_name(entity.name):
            raise DatabaseError(f"Category '{entity.name}' already exists")
        
        data = self._read_data()
        categories_data = data.get('categories', [])
        
        # Assign new ID if not provided
        if entity.id is None:
            entity.id = self._get_next_id(categories_data)
        
        categories_data.append(entity.to_dict())
        data['categories'] = categories_data
        self._write_data(data)
        
        return entity
    
    def update(self, entity: Category) -> Category:
        """Update existing category."""
        if entity.id is None:
            raise ValueError("Category ID is required for update")
        
        data = self._read_data()
        categories_data = data.get('categories', [])
        
        for i, category_data in enumerate(categories_data):
            if category_data.get('id') == entity.id:
                categories_data[i] = entity.to_dict()
                data['categories'] = categories_data
                self._write_data(data)
                return entity
        
        raise NotFoundError(f"Category with ID {entity.id} not found")
    
    def delete(self, entity_id: int) -> bool:
        """Delete category by ID."""
        data = self._read_data()
        categories_data = data.get('categories', [])
        
        original_length = len(categories_data)
        categories_data = [c for c in categories_data if c.get('id') != entity_id]
        
        if len(categories_data) == original_length:
            return False
        
        data['categories'] = categories_data
        self._write_data(data)
        return True
    
    def delete_by_name(self, name: str) -> bool:
        """Delete category by name."""
        category = self.get_by_name(name)
        if category:
            return self.delete(category.id)
        return False


class FavoriteRepository(JsonRepository, IFavoriteRepository):
    """JSON-based favorite repository implementation."""
    
    def __init__(self):
        super().__init__(config.DATABASE_FILE)
    
    def get_all(self) -> List[Favorite]:
        """Get all favorites."""
        data = self._read_data()
        favorites_data = data.get('favorites', [])
        return [Favorite.from_dict(favorite_data) for favorite_data in favorites_data]
    
    def get_by_id(self, entity_id: int) -> Optional[Favorite]:
        """Get favorite by ID."""
        favorites = self.get_all()
        return next((favorite for favorite in favorites if favorite.id == entity_id), None)
    
    def get_by_user_id(self, user_id: int) -> List[Favorite]:
        """Get favorites by user ID."""
        favorites = self.get_all()
        return [favorite for favorite in favorites if favorite.user_id == user_id]
    
    def get_by_user_and_product(self, user_id: int, product_id: int) -> Optional[Favorite]:
        """Get favorite by user and product ID."""
        favorites = self.get_all()
        return next((favorite for favorite in favorites 
                    if favorite.user_id == user_id and favorite.product_id == product_id), None)
    
    def create(self, entity: Favorite) -> Favorite:
        """Create new favorite."""
        # Check if favorite already exists
        if self.get_by_user_and_product(entity.user_id, entity.product_id):
            raise DatabaseError(f"Favorite already exists for user {entity.user_id} and product {entity.product_id}")
        
        data = self._read_data()
        favorites_data = data.get('favorites', [])
        
        # Assign new ID if not provided
        if entity.id is None:
            entity.id = self._get_next_id(favorites_data)
        
        favorites_data.append(entity.to_dict())
        data['favorites'] = favorites_data
        self._write_data(data)
        
        return entity
    
    def update(self, entity: Favorite) -> Favorite:
        """Update existing favorite."""
        if entity.id is None:
            raise ValueError("Favorite ID is required for update")
        
        data = self._read_data()
        favorites_data = data.get('favorites', [])
        
        for i, favorite_data in enumerate(favorites_data):
            if favorite_data.get('id') == entity.id:
                favorites_data[i] = entity.to_dict()
                data['favorites'] = favorites_data
                self._write_data(data)
                return entity
        
        raise NotFoundError(f"Favorite with ID {entity.id} not found")
    
    def delete(self, entity_id: int) -> bool:
        """Delete favorite by ID."""
        data = self._read_data()
        favorites_data = data.get('favorites', [])
        
        original_length = len(favorites_data)
        favorites_data = [f for f in favorites_data if f.get('id') != entity_id]
        
        if len(favorites_data) == original_length:
            return False
        
        data['favorites'] = favorites_data
        self._write_data(data)
        return True
    
    def delete_by_user_and_product(self, user_id: int, product_id: int) -> bool:
        """Delete favorite by user and product ID."""
        favorite = self.get_by_user_and_product(user_id, product_id)
        if favorite:
            return self.delete(favorite.id)
        return False