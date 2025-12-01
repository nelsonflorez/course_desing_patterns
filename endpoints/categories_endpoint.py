"""
Categories endpoint using refactored architecture.
Implements Repository pattern, Service layer, and proper error handling.
"""
from flask import request, jsonify
from flask_restful import Resource, reqparse
from repositories.json_repository import CategoryRepository, ProductRepository
from services.business_services import CategoryService
from decorators.auth_decorators import require_auth, handle_exceptions
from exceptions.custom_exceptions import ValidationError, NotFoundError, ConflictError


class CategoriesResource(Resource):
    """Categories resource with improved architecture."""
    
    def __init__(self):
        # Dependency injection through constructor
        self.category_repository = CategoryRepository()
        self.product_repository = ProductRepository()
        self.category_service = CategoryService(self.category_repository, self.product_repository)
        self.parser = reqparse.RequestParser()
    
    @require_auth()
    @handle_exceptions
    def get(self, category_id=None):
        """Get categories."""
        try:
            # Get single category by ID
            if category_id is not None:
                category = self.category_service.get_category_by_id(category_id)
                return category.to_dict(), 200
            
            # Get all categories
            categories = self.category_service.get_all_categories()
            return [category.to_dict() for category in categories], 200
            
        except NotFoundError as e:
            return {
                'error': 'Not Found',
                'message': str(e)
            }, 404
    
    @require_auth()
    @handle_exceptions
    def post(self):
        """Create new category."""
        # Parse and validate request data
        self.parser.add_argument('name', type=str, required=True, help='Name of the category')
        args = self.parser.parse_args()
        
        try:
            # Create category through service
            category = self.category_service.create_category(name=args['name'])
            
            return {
                'message': 'Category created successfully',
                'category': category.to_dict()
            }, 201
            
        except ValidationError as e:
            return {
                'error': 'Bad Request',
                'message': str(e)
            }, 400
        except ConflictError as e:
            return {
                'error': 'Conflict',
                'message': str(e)
            }, 409
    
    @require_auth()
    @handle_exceptions
    def put(self, category_id):
        """Update existing category."""
        if category_id is None:
            return {
                'error': 'Bad Request',
                'message': 'Category ID is required for update'
            }, 400
        
        # Parse request data
        self.parser.add_argument('name', type=str, required=True, help='Name of the category')
        args = self.parser.parse_args()
        
        try:
            # Update category through service
            category = self.category_service.update_category(
                category_id=category_id,
                name=args['name']
            )
            
            return {
                'message': 'Category updated successfully',
                'category': category.to_dict()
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
        except ConflictError as e:
            return {
                'error': 'Conflict',
                'message': str(e)
            }, 409
    
    @require_auth()
    @handle_exceptions
    def delete(self, category_id=None):
        """Delete category by ID or name."""
        try:
            if category_id is not None:
                # Delete by ID
                success = self.category_service.delete_category(category_id)
            else:
                # Delete by name (from request body)
                self.parser.add_argument('name', type=str, required=True, help='Name of the category')
                args = self.parser.parse_args()
                success = self.category_service.delete_category_by_name(args['name'])
            
            if success:
                return {
                    'message': 'Category deleted successfully'
                }, 200
            else:
                return {
                    'error': 'Internal Server Error',
                    'message': 'Failed to delete category'
                }, 500
                
        except NotFoundError as e:
            return {
                'error': 'Not Found',
                'message': str(e)
            }, 404
        except ConflictError as e:
            return {
                'error': 'Conflict',
                'message': str(e)
            }, 409
        except ValidationError as e:
            return {
                'error': 'Bad Request',
                'message': str(e)
            }, 400