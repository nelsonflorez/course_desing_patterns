"""
Authentication endpoint using refactored architecture.
Implements proper separation of concerns and error handling.
"""
from flask import request, jsonify
from flask_restful import Resource
from auth.simple_auth import AuthenticationService
from decorators.auth_decorators import handle_exceptions
from exceptions.custom_exceptions import AuthenticationError, ValidationError


class AuthenticationResource(Resource):
    """Authentication resource with improved architecture."""
    
    def __init__(self):
        self.auth_service = AuthenticationService()
    
    @handle_exceptions
    def post(self):
        """Authenticate user and return token."""
        # Validate request data
        if not request.json:
            raise ValidationError("Request body must be JSON")
        
        username = request.json.get('username')
        password = request.json.get('password')
        
        if not username:
            raise ValidationError("Username is required")
        if not password:
            raise ValidationError("Password is required")
        
        # Authenticate user
        try:
            token = self.auth_service.login(username, password)
            return {
                'token': token,
                'message': 'Authentication successful'
            }, 200
        except AuthenticationError as e:
            return {
                'error': 'Unauthorized',
                'message': str(e)
            }, 401