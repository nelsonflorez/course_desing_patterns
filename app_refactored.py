"""
Refactored Flask application with improved architecture.
Implements multiple design patterns and SOLID principles.
"""
import logging
from flask import Flask, jsonify
from flask_restful import Api
from config.settings import config
from endpoints.auth_endpoint import AuthenticationResource
from endpoints.products_endpoint import ProductsResource, ProductSearchResource
from endpoints.categories_endpoint import CategoriesResource
from endpoints.favorites_endpoint import FavoritesResource, FavoriteCheckResource
from exceptions.custom_exceptions import BaseApplicationException


def create_app() -> Flask:
    """
    Application factory pattern for creating Flask app.
    Centralizes app configuration and setup.
    """
    app = Flask(__name__)
    
    # Configure Flask app
    app.config['DEBUG'] = config.DEBUG
    
    # Setup logging
    setup_logging(app)
    
    # Setup API routes
    setup_routes(app)
    
    # Setup error handlers
    setup_error_handlers(app)
    
    return app


def setup_logging(app: Flask):
    """Setup application logging."""
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(config.LOG_FILE),
            logging.StreamHandler()
        ]
    )
    
    app.logger.info("Application logging configured")


def setup_routes(app: Flask):
    """Setup API routes and endpoints."""
    api = Api(app)
    
    # Authentication endpoints
    api.add_resource(AuthenticationResource, '/auth')
    
    # Product endpoints
    api.add_resource(ProductsResource, 
                    '/products', 
                    '/products/<int:product_id>')
    api.add_resource(ProductSearchResource, '/products/search')
    
    # Category endpoints
    api.add_resource(CategoriesResource, 
                    '/categories', 
                    '/categories/<int:category_id>')
    
    # Favorite endpoints
    api.add_resource(FavoritesResource, '/favorites')
    api.add_resource(FavoriteCheckResource, 
                    '/favorites/<int:user_id>/<int:product_id>')
    
    app.logger.info("API routes configured")


def setup_error_handlers(app: Flask):
    """Setup global error handlers."""
    
    @app.errorhandler(BaseApplicationException)
    def handle_application_exception(error):
        """Handle custom application exceptions."""
        app.logger.error(f"Application error: {error}")
        return jsonify({
            'error': error.error_code or 'APPLICATION_ERROR',
            'message': error.message
        }), 500
    
    @app.errorhandler(404)
    def handle_not_found(error):
        """Handle 404 errors."""
        return jsonify({
            'error': 'NOT_FOUND',
            'message': 'The requested resource was not found'
        }), 404
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        """Handle 500 errors."""
        app.logger.error(f"Internal server error: {error}")
        return jsonify({
            'error': 'INTERNAL_SERVER_ERROR',
            'message': 'An internal server error occurred'
        }), 500
    
    app.logger.info("Error handlers configured")


def main():
    """Main application entry point."""
    app = create_app()
    
    app.logger.info(f"Starting application on {config.HOST}:{config.PORT}")
    app.logger.info(f"Debug mode: {config.DEBUG}")
    app.logger.info(f"Database file: {config.DATABASE_FILE}")
    
    try:
        app.run(
            host=config.HOST,
            port=config.PORT,
            debug=config.DEBUG
        )
    except Exception as e:
        app.logger.error(f"Failed to start application: {e}")
        raise


if __name__ == '__main__':
    main()