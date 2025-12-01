"""
Business services implementing business logic.
Follows Service Layer pattern to separate business logic from presentation.
"""
from typing import List, Optional
from models.entities import Product, Category, Favorite
from repositories.interfaces import IProductRepository, ICategoryRepository, IFavoriteRepository
from exceptions.custom_exceptions import NotFoundError, ConflictError, ValidationError


class ProductService:
    """Service for product-related business operations."""
    
    def __init__(self, product_repository: IProductRepository):
        self._product_repository = product_repository
    
    def get_all_products(self) -> List[Product]:
        """Get all products."""
        return self._product_repository.get_all()
    
    def get_product_by_id(self, product_id: int) -> Product:
        """Get product by ID."""
        product = self._product_repository.get_by_id(product_id)
        if not product:
            raise NotFoundError(f"Product with ID {product_id} not found")
        return product
    
    def get_products_by_category(self, category: str) -> List[Product]:
        """Get products by category."""
        if not category:
            raise ValidationError("Category cannot be empty")
        return self._product_repository.get_by_category(category)
    
    def search_products(self, name: str) -> List[Product]:
        """Search products by name."""
        if not name:
            raise ValidationError("Search term cannot be empty")
        return self._product_repository.search_by_name(name)
    
    def create_product(self, name: str, category: str, price: float) -> Product:
        """Create new product with business validation."""
        # Business validation
        if not name or not name.strip():
            raise ValidationError("Product name is required")
        if not category or not category.strip():
            raise ValidationError("Product category is required")
        if price < 0:
            raise ValidationError("Product price cannot be negative")
        if price > 10000:  # Business rule example
            raise ValidationError("Product price cannot exceed $10,000")
        
        # Create product entity
        product = Product(name=name.strip(), category=category.strip(), price=price)
        
        # Save through repository
        return self._product_repository.create(product)
    
    def update_product(self, product_id: int, name: str = None, category: str = None, price: float = None) -> Product:
        """Update existing product."""
        # Get existing product
        existing_product = self.get_product_by_id(product_id)
        
        # Update fields if provided
        if name is not None:
            if not name.strip():
                raise ValidationError("Product name cannot be empty")
            existing_product.name = name.strip()
        
        if category is not None:
            if not category.strip():
                raise ValidationError("Product category cannot be empty")
            existing_product.category = category.strip()
        
        if price is not None:
            if price < 0:
                raise ValidationError("Product price cannot be negative")
            if price > 10000:
                raise ValidationError("Product price cannot exceed $10,000")
            existing_product.price = price
        
        return self._product_repository.update(existing_product)
    
    def delete_product(self, product_id: int) -> bool:
        """Delete product by ID."""
        if not self._product_repository.get_by_id(product_id):
            raise NotFoundError(f"Product with ID {product_id} not found")
        return self._product_repository.delete(product_id)


class CategoryService:
    """Service for category-related business operations."""
    
    def __init__(self, category_repository: ICategoryRepository, product_repository: IProductRepository):
        self._category_repository = category_repository
        self._product_repository = product_repository
    
    def get_all_categories(self) -> List[Category]:
        """Get all categories."""
        return self._category_repository.get_all()
    
    def get_category_by_id(self, category_id: int) -> Category:
        """Get category by ID."""
        category = self._category_repository.get_by_id(category_id)
        if not category:
            raise NotFoundError(f"Category with ID {category_id} not found")
        return category
    
    def get_category_by_name(self, name: str) -> Category:
        """Get category by name."""
        category = self._category_repository.get_by_name(name)
        if not category:
            raise NotFoundError(f"Category '{name}' not found")
        return category
    
    def create_category(self, name: str) -> Category:
        """Create new category with business validation."""
        if not name or not name.strip():
            raise ValidationError("Category name is required")
        
        name = name.strip()
        
        # Check if category already exists
        if self._category_repository.get_by_name(name):
            raise ConflictError(f"Category '{name}' already exists")
        
        # Create category entity
        category = Category(name=name)
        
        # Save through repository
        return self._category_repository.create(category)
    
    def update_category(self, category_id: int, name: str) -> Category:
        """Update existing category."""
        if not name or not name.strip():
            raise ValidationError("Category name is required")
        
        # Get existing category
        existing_category = self.get_category_by_id(category_id)
        
        name = name.strip()
        
        # Check if new name conflicts with existing category
        existing_with_name = self._category_repository.get_by_name(name)
        if existing_with_name and existing_with_name.id != category_id:
            raise ConflictError(f"Category '{name}' already exists")
        
        existing_category.name = name
        return self._category_repository.update(existing_category)
    
    def delete_category(self, category_id: int) -> bool:
        """Delete category by ID with business validation."""
        category = self.get_category_by_id(category_id)
        
        # Business rule: Cannot delete category if products exist in it
        products_in_category = self._product_repository.get_by_category(category.name)
        if products_in_category:
            raise ConflictError(f"Cannot delete category '{category.name}' because it contains {len(products_in_category)} products")
        
        return self._category_repository.delete(category_id)
    
    def delete_category_by_name(self, name: str) -> bool:
        """Delete category by name with business validation."""
        category = self.get_category_by_name(name)
        return self.delete_category(category.id)


class FavoriteService:
    """Service for favorite-related business operations."""
    
    def __init__(self, favorite_repository: IFavoriteRepository, product_repository: IProductRepository):
        self._favorite_repository = favorite_repository
        self._product_repository = product_repository
    
    def get_user_favorites(self, user_id: int) -> List[Favorite]:
        """Get all favorites for a user."""
        if user_id <= 0:
            raise ValidationError("User ID must be positive")
        return self._favorite_repository.get_by_user_id(user_id)
    
    def add_favorite(self, user_id: int, product_id: int) -> Favorite:
        """Add product to user's favorites."""
        if user_id <= 0:
            raise ValidationError("User ID must be positive")
        if product_id <= 0:
            raise ValidationError("Product ID must be positive")
        
        # Verify product exists
        if not self._product_repository.get_by_id(product_id):
            raise NotFoundError(f"Product with ID {product_id} not found")
        
        # Check if already in favorites
        if self._favorite_repository.get_by_user_and_product(user_id, product_id):
            raise ConflictError("Product is already in favorites")
        
        # Create favorite entity
        favorite = Favorite(user_id=user_id, product_id=product_id)
        
        # Save through repository
        return self._favorite_repository.create(favorite)
    
    def remove_favorite(self, user_id: int, product_id: int) -> bool:
        """Remove product from user's favorites."""
        if user_id <= 0:
            raise ValidationError("User ID must be positive")
        if product_id <= 0:
            raise ValidationError("Product ID must be positive")
        
        # Check if favorite exists
        if not self._favorite_repository.get_by_user_and_product(user_id, product_id):
            raise NotFoundError("Favorite not found")
        
        return self._favorite_repository.delete_by_user_and_product(user_id, product_id)
    
    def is_favorite(self, user_id: int, product_id: int) -> bool:
        """Check if product is in user's favorites."""
        if user_id <= 0 or product_id <= 0:
            return False
        return self._favorite_repository.get_by_user_and_product(user_id, product_id) is not None