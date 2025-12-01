"""
Unit tests for business services.
Demonstrates testability improvements with dependency injection and mocking.
"""
import unittest
from unittest.mock import Mock, MagicMock
from models.entities import Product, Category, Favorite
from services.business_services import ProductService, CategoryService, FavoriteService
from exceptions.custom_exceptions import NotFoundError, ValidationError, ConflictError


class TestProductService(unittest.TestCase):
    """Test cases for ProductService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_repository = Mock()
        self.service = ProductService(self.mock_repository)
    
    def test_get_all_products(self):
        """Test getting all products."""
        # Arrange
        expected_products = [
            Product(id=1, name="Product 1", category="cat1", price=10.0),
            Product(id=2, name="Product 2", category="cat2", price=20.0)
        ]
        self.mock_repository.get_all.return_value = expected_products
        
        # Act
        result = self.service.get_all_products()
        
        # Assert
        self.assertEqual(result, expected_products)
        self.mock_repository.get_all.assert_called_once()
    
    def test_get_product_by_id_found(self):
        """Test getting product by ID when found."""
        # Arrange
        expected_product = Product(id=1, name="Product 1", category="cat1", price=10.0)
        self.mock_repository.get_by_id.return_value = expected_product
        
        # Act
        result = self.service.get_product_by_id(1)
        
        # Assert
        self.assertEqual(result, expected_product)
        self.mock_repository.get_by_id.assert_called_once_with(1)
    
    def test_get_product_by_id_not_found(self):
        """Test getting product by ID when not found."""
        # Arrange
        self.mock_repository.get_by_id.return_value = None
        
        # Act & Assert
        with self.assertRaises(NotFoundError) as context:
            self.service.get_product_by_id(1)
        
        self.assertIn("Product with ID 1 not found", str(context.exception))
    
    def test_create_product_valid(self):
        """Test creating valid product."""
        # Arrange
        expected_product = Product(id=1, name="Test Product", category="test", price=10.99)
        self.mock_repository.create.return_value = expected_product
        
        # Act
        result = self.service.create_product("Test Product", "test", 10.99)
        
        # Assert
        self.assertEqual(result, expected_product)
        self.mock_repository.create.assert_called_once()
    
    def test_create_product_invalid_name(self):
        """Test creating product with invalid name."""
        # Act & Assert
        with self.assertRaises(ValidationError) as context:
            self.service.create_product("", "test", 10.99)
        
        self.assertIn("Product name is required", str(context.exception))
    
    def test_create_product_invalid_price(self):
        """Test creating product with invalid price."""
        # Act & Assert
        with self.assertRaises(ValidationError) as context:
            self.service.create_product("Test", "test", -5.0)
        
        self.assertIn("Product price cannot be negative", str(context.exception))
    
    def test_create_product_price_too_high(self):
        """Test creating product with price too high."""
        # Act & Assert
        with self.assertRaises(ValidationError) as context:
            self.service.create_product("Test", "test", 15000.0)
        
        self.assertIn("Product price cannot exceed $10,000", str(context.exception))


class TestCategoryService(unittest.TestCase):
    """Test cases for CategoryService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_category_repo = Mock()
        self.mock_product_repo = Mock()
        self.service = CategoryService(self.mock_category_repo, self.mock_product_repo)
    
    def test_create_category_valid(self):
        """Test creating valid category."""
        # Arrange
        self.mock_category_repo.get_by_name.return_value = None
        expected_category = Category(id=1, name="Test Category")
        self.mock_category_repo.create.return_value = expected_category
        
        # Act
        result = self.service.create_category("Test Category")
        
        # Assert
        self.assertEqual(result, expected_category)
        self.mock_category_repo.get_by_name.assert_called_once_with("Test Category")
        self.mock_category_repo.create.assert_called_once()
    
    def test_create_category_already_exists(self):
        """Test creating category that already exists."""
        # Arrange
        existing_category = Category(id=1, name="Test Category")
        self.mock_category_repo.get_by_name.return_value = existing_category
        
        # Act & Assert
        with self.assertRaises(ConflictError) as context:
            self.service.create_category("Test Category")
        
        self.assertIn("Category 'Test Category' already exists", str(context.exception))
    
    def test_delete_category_with_products(self):
        """Test deleting category that has products."""
        # Arrange
        category = Category(id=1, name="Test Category")
        self.mock_category_repo.get_by_id.return_value = category
        self.mock_product_repo.get_by_category.return_value = [
            Product(id=1, name="Product 1", category="Test Category", price=10.0)
        ]
        
        # Act & Assert
        with self.assertRaises(ConflictError) as context:
            self.service.delete_category(1)
        
        self.assertIn("Cannot delete category 'Test Category' because it contains 1 products", str(context.exception))


class TestFavoriteService(unittest.TestCase):
    """Test cases for FavoriteService."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.mock_favorite_repo = Mock()
        self.mock_product_repo = Mock()
        self.service = FavoriteService(self.mock_favorite_repo, self.mock_product_repo)
    
    def test_add_favorite_valid(self):
        """Test adding valid favorite."""
        # Arrange
        product = Product(id=1, name="Product 1", category="cat1", price=10.0)
        self.mock_product_repo.get_by_id.return_value = product
        self.mock_favorite_repo.get_by_user_and_product.return_value = None
        expected_favorite = Favorite(id=1, user_id=1, product_id=1)
        self.mock_favorite_repo.create.return_value = expected_favorite
        
        # Act
        result = self.service.add_favorite(1, 1)
        
        # Assert
        self.assertEqual(result, expected_favorite)
        self.mock_product_repo.get_by_id.assert_called_once_with(1)
        self.mock_favorite_repo.get_by_user_and_product.assert_called_once_with(1, 1)
        self.mock_favorite_repo.create.assert_called_once()
    
    def test_add_favorite_product_not_found(self):
        """Test adding favorite for non-existent product."""
        # Arrange
        self.mock_product_repo.get_by_id.return_value = None
        
        # Act & Assert
        with self.assertRaises(NotFoundError) as context:
            self.service.add_favorite(1, 1)
        
        self.assertIn("Product with ID 1 not found", str(context.exception))
    
    def test_add_favorite_already_exists(self):
        """Test adding favorite that already exists."""
        # Arrange
        product = Product(id=1, name="Product 1", category="cat1", price=10.0)
        existing_favorite = Favorite(id=1, user_id=1, product_id=1)
        self.mock_product_repo.get_by_id.return_value = product
        self.mock_favorite_repo.get_by_user_and_product.return_value = existing_favorite
        
        # Act & Assert
        with self.assertRaises(ConflictError) as context:
            self.service.add_favorite(1, 1)
        
        self.assertIn("Product is already in favorites", str(context.exception))


if __name__ == '__main__':
    unittest.main()