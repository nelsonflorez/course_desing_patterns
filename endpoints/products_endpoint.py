"""
Products endpoint using refactored architecture.
Implements Repository pattern, Service layer, and proper error handling.
"""
from flask import request, jsonify
from flask_restful import Resource, reqparse
from repositories.json_repository import ProductRepository
from services.business_services import ProductService
from decorators.auth_decorators import require_auth, handle_exceptions
from exceptions.custom_exceptions import ValidationError, NotFoundError


class ProductsResource(Resource):
    """Products resource with improved architecture."""
    
    def __init__(self):
        # Dependency injection through constructor
        self.product_repository = ProductRepository()
        self.product_service = ProductService(self.product_repository)
        self.parser = reqparse.RequestParser()
    
    @require_auth()
    @handle_exceptions
    def get(self, product_id=None):
        """Get products with filtering support."""
        try:
            # Get single product by ID
            if product_id is not None:
                product = self.product_service.get_product_by_id(product_id)
                return product.to_dict(), 200
            
            # Get products with optional category filter
            category_filter = request.args.get('category')
            if category_filter:
                products = self.product_service.get_products_by_category(category_filter)
            else:
                products = self.product_service.get_all_products()
            
            return [product.to_dict() for product in products], 200
            
        except NotFoundError as e:
            return {
                'error': 'Not Found',
                'message': str(e)
            }, 404
        except ValidationError as e:
            return {
                'error': 'Bad Request',
                'message': str(e)
            }, 400
    
    @require_auth()
    @handle_exceptions
    def post(self):
        """Create new product."""
        # Parse and validate request data
        self.parser.add_argument('name', type=str, required=True, help='Name of the product')
        self.parser.add_argument('category', type=str, required=True, help='Category of the product')
        self.parser.add_argument('price', type=float, required=True, help='Price of the product')
        
        args = self.parser.parse_args()
        
        try:
            # Create product through service
            product = self.product_service.create_product(
                name=args['name'],
                category=args['category'],
                price=args['price']
            )
            
            return {
                'message': 'Product created successfully',
                'product': product.to_dict()
            }, 201
            
        except ValidationError as e:
            return {
                'error': 'Bad Request',
                'message': str(e)
            }, 400
    
    @require_auth()
    @handle_exceptions
    def put(self, product_id):
        """Update existing product."""
        if product_id is None:
            return {
                'error': 'Bad Request',
                'message': 'Product ID is required for update'
            }, 400
        
        # Parse optional update fields
        self.parser.add_argument('name', type=str, required=False)
        self.parser.add_argument('category', type=str, required=False)
        self.parser.add_argument('price', type=float, required=False)
        
        args = self.parser.parse_args()
        
        try:
            # Update product through service
            product = self.product_service.update_product(
                product_id=product_id,
                name=args.get('name'),
                category=args.get('category'),
                price=args.get('price')
            )
            
            return {
                'message': 'Product updated successfully',
                'product': product.to_dict()
            }, 200
            
        except NotFoundError as e:
            return {
                'error': 'Not Found',
                'message': str(e)
            }, 404
        except ValidationError as e:
            return {
                'error': 'Bad Request',
                'message': str(e)
            }, 400
    
    @require_auth()
    @handle_exceptions
    def delete(self, product_id):
        """Delete product by ID."""
        if product_id is None:
            return {
                'error': 'Bad Request',
                'message': 'Product ID is required for deletion'
            }, 400
        
        try:
            success = self.product_service.delete_product(product_id)
            if success:
                return {
                    'message': 'Product deleted successfully'
                }, 200
            else:
                return {
                    'error': 'Internal Server Error',
                    'message': 'Failed to delete product'
                }, 500
                
        except NotFoundError as e:
            return {
                'error': 'Not Found',
                'message': str(e)
            }, 404


class ProductSearchResource(Resource):
    """Separate resource for product search functionality."""
    
    def __init__(self):
        self.product_repository = ProductRepository()
        self.product_service = ProductService(self.product_repository)
    
    @require_auth()
    @handle_exceptions
    def get(self):
        """Search products by name."""
        search_term = request.args.get('q')
        if not search_term:
            return {
                'error': 'Bad Request',
                'message': 'Search term (q) is required'
            }, 400
        
        try:
            products = self.product_service.search_products(search_term)
            return {
                'results': [product.to_dict() for product in products],
                'count': len(products)
            }, 200
            
        except ValidationError as e:
            return {
                'error': 'Bad Request',
                'message': str(e)
            }, 400