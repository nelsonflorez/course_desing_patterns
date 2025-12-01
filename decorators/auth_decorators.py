"""
Authentication decorators implementing Decorator pattern.
Provides cross-cutting concerns for authentication and authorization.
"""
from functools import wraps
from flask import request, jsonify
from auth.simple_auth import AuthenticationService
from exceptions.custom_exceptions import AuthenticationError, AuthorizationError


def require_auth(auth_service: AuthenticationService = None):
    """
    Decorator to require authentication for endpoints.
    Implements Decorator pattern for cross-cutting concerns.
    """
    if auth_service is None:
        auth_service = AuthenticationService()
    
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get token from Authorization header
            token = request.headers.get('Authorization')
            
            if not token:
                return jsonify({
                    'error': 'Unauthorized',
                    'message': 'Access token not found'
                }), 401
            
            try:
                # Validate token
                if not auth_service.validate_token(token):
                    return jsonify({
                        'error': 'Unauthorized',
                        'message': 'Invalid token'
                    }), 401
                
                # Get current user and add to request context
                current_user = auth_service.get_current_user(token)
                request.current_user = current_user
                
                return f(*args, **kwargs)
                
            except AuthenticationError as e:
                return jsonify({
                    'error': 'Unauthorized',
                    'message': str(e)
                }), 401
            except Exception as e:
                return jsonify({
                    'error': 'Internal Server Error',
                    'message': 'Authentication failed'
                }), 500
        
        return decorated_function
    return decorator


def require_role(required_role: str):
    """
    Decorator to require specific role for endpoints.
    Note: This is a placeholder for role-based authorization.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # In a real application, check user roles
            # For now, all authenticated users have access
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def handle_exceptions(f):
    """
    Decorator to handle common exceptions in endpoints.
    Implements centralized error handling.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except AuthenticationError as e:
            return jsonify({
                'error': 'Unauthorized',
                'message': str(e)
            }), 401
        except AuthorizationError as e:
            return jsonify({
                'error': 'Forbidden',
                'message': str(e)
            }), 403
        except ValueError as e:
            return jsonify({
                'error': 'Bad Request',
                'message': str(e)
            }), 400
        except Exception as e:
            return jsonify({
                'error': 'Internal Server Error',
                'message': 'An unexpected error occurred'
            }), 500
    
    return decorated_function