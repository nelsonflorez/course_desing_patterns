"""
Unit tests for domain entities.
Demonstrates improved testability with proper separation of concerns.
"""
import unittest
from models.entities import Product, Category, Favorite, User


class TestProduct(unittest.TestCase):
    """Test cases for Product entity."""
    
    def test_product_creation_valid(self):
        """Test valid product creation."""
        product = Product(id=1, name="Test Product", category="test", price=10.99)
        
        self.assertEqual(product.id, 1)
        self.assertEqual(product.name, "Test Product")
        self.assertEqual(product.category, "test")
        self.assertEqual(product.price, 10.99)
    
    def test_product_to_dict(self):
        """Test product to dictionary conversion."""
        product = Product(id=1, name="Test Product", category="test", price=10.99)
        expected = {
            'id': 1,
            'name': 'Test Product',
            'category': 'test',
            'price': 10.99
        }
        
        self.assertEqual(product.to_dict(), expected)
    
    def test_product_from_dict(self):
        """Test product creation from dictionary."""
        data = {
            'id': 1,
            'name': 'Test Product',
            'category': 'test',
            'price': 10.99
        }
        
        product = Product.from_dict(data)
        
        self.assertEqual(product.id, 1)
        self.assertEqual(product.name, 'Test Product')
        self.assertEqual(product.category, 'test')
        self.assertEqual(product.price, 10.99)
    
    def test_product_validation_empty_name(self):
        """Test product validation with empty name."""
        with self.assertRaises(ValueError) as context:
            Product(id=1, name="", category="test", price=10.99)
        
        self.assertIn("Product name cannot be empty", str(context.exception))
    
    def test_product_validation_negative_price(self):
        """Test product validation with negative price."""
        with self.assertRaises(ValueError) as context:
            Product(id=1, name="Test", category="test", price=-5.0)
        
        self.assertIn("Product price cannot be negative", str(context.exception))


class TestCategory(unittest.TestCase):
    """Test cases for Category entity."""
    
    def test_category_creation_valid(self):
        """Test valid category creation."""
        category = Category(id=1, name="Test Category")
        
        self.assertEqual(category.id, 1)
        self.assertEqual(category.name, "Test Category")
    
    def test_category_validation_empty_name(self):
        """Test category validation with empty name."""
        with self.assertRaises(ValueError) as context:
            Category(id=1, name="")
        
        self.assertIn("Category name cannot be empty", str(context.exception))


class TestFavorite(unittest.TestCase):
    """Test cases for Favorite entity."""
    
    def test_favorite_creation_valid(self):
        """Test valid favorite creation."""
        favorite = Favorite(id=1, user_id=1, product_id=1)
        
        self.assertEqual(favorite.id, 1)
        self.assertEqual(favorite.user_id, 1)
        self.assertEqual(favorite.product_id, 1)
    
    def test_favorite_validation_invalid_user_id(self):
        """Test favorite validation with invalid user ID."""
        with self.assertRaises(ValueError) as context:
            Favorite(id=1, user_id=0, product_id=1)
        
        self.assertIn("User ID must be positive", str(context.exception))
    
    def test_favorite_validation_invalid_product_id(self):
        """Test favorite validation with invalid product ID."""
        with self.assertRaises(ValueError) as context:
            Favorite(id=1, user_id=1, product_id=0)
        
        self.assertIn("Product ID must be positive", str(context.exception))


if __name__ == '__main__':
    unittest.main()