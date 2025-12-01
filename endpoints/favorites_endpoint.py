"""
Favorites endpoint using refactored architecture.
Implements Repository pattern, Service layer, and proper error handling.
"""
from flask import request, jsonify
from flask_restful import Resource, reqparse
from repositories.json_repository import FavoriteRepository, ProductRepository
from services.business_services import FavoriteService
from decorators.auth_decorators import require_auth, handle_exceptions
from exceptions.custom_exceptions import ValidationError, NotFoundError, ConflictError


class FavoritesResource(Resource):
    """Favorites resource with improved architecture."""
    
    def __init__(self):
        # Dependency injection through constructor
        self.favorite_repository = FavoriteRepository()
        self.product_repository = ProductRepository()
        self.favorite_service = FavoriteService(self.favorite_repository, self.product_repository)
        self.parser = reqparse.RequestParser()
    
    @require_auth()
    @handle_exceptions
    def get(self):
        """Get user's favorites."""
        # Get user_id from query parameters or use current user
        user_id = request.args.get('user_id', type=int)
        if not user_id:
            # In a real application, get from authenticated user context
            user_id = getattr(request, 'current_user', None)
            if user_id:
                user_id = user_id.id
            else:
                user_id = 1  # Default for demo
        
        try:
            favorites = self.favorite_service.get_user_favorites(user_id)
            return [favorite.to_dict() for favorite in favorites], 200
            
        except ValidationError as e:
            return {
                'error': 'Bad Request',
                'message': str(e)
            }, 400
    
    @require_auth()
    @handle_exceptions
    def post(self):
        """Add product to favorites."""
        # Parse and validate request data
        self.parser.add_argument('user_id', type=int, required=True, help='User ID')
        self.parser.add_argument('product_id', type=int, required=True, help='Product ID')
        args = self.parser.parse_args()
        
        try:
            # Add favorite through service
            favorite = self.favorite_service.add_favorite(
                user_id=args['user_id'],
                product_id=args['product_id']
            )
            
            return {
                'message': 'Product added to favorites successfully',
                'favorite': favorite.to_dict()
            }, 201
            
        except ValidationError as e:
            return {
                'error': 'Bad Request',
                'message': str(e)
            }, 400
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
    
    @require_auth()
    @handle_exceptions
    def delete(self):
        """Remove product from favorites."""
        # Parse and validate request data
        self.parser.add_argument('user_id', type=int, required=True, help='User ID')
        self.parser.add_argument('product_id', type=int, required=True, help='Product ID')
        args = self.parser.parse_args()
        
        try:
            # Remove favorite through service
            success = self.favorite_service.remove_favorite(
                user_id=args['user_id'],
                product_id=args['product_id']
            )
            
            if success:
                return {
                    'message': 'Product removed from favorites successfully'
                }, 200
            else:
                return {
                    'error': 'Internal Server Error',
                    'message': 'Failed to remove favorite'
                }, 500
                
        except ValidationError as e:
            return {
                'error': 'Bad Request',
                'message': str(e)
            }, 400
        except NotFoundError as e:
            return {
                'error': 'Not Found',
                'message': str(e)
            }, 404


class FavoriteCheckResource(Resource):
    """Separate resource for checking if product is favorite."""
    
    def __init__(self):
        self.favorite_repository = FavoriteRepository()
        self.product_repository = ProductRepository()
        self.favorite_service = FavoriteService(self.favorite_repository, self.product_repository)
    
    @require_auth()
    @handle_exceptions
    def get(self, user_id, product_id):
        """Check if product is in user's favorites."""
        try:
            is_favorite = self.favorite_service.is_favorite(user_id, product_id)
            return {
                'is_favorite': is_favorite,
                'user_id': user_id,
                'product_id': product_id
            }, 200
            
        except ValidationError as e:
            return {
                'error': 'Bad Request',
                'message': str(e)
            }, 400