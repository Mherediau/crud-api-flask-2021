"""
Products blueprint for REST API endpoints.
Handles all product-related HTTP requests.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.product import Product
from app.schemas.product_schema import ProductSchema, ProductCreateSchema
from app.services.s3_service import S3Service
from app.utils.decorators import admin_required
from marshmallow import ValidationError


products_bp = Blueprint('products', __name__, url_prefix='/api/products')
product_schema = ProductSchema()
products_schema = ProductSchema(many=True)
product_create_schema = ProductCreateSchema()
s3_service = S3Service()


@products_bp.route('', methods=['GET'])
def get_products():
    """
    Get all products with pagination and filtering.
    
    Query Parameters:
        page: Page number (default: 1)
        per_page: Items per page (default: 20, max: 100)
        category_id: Filter by category ID
        search: Search term for name/description
        min_price: Minimum price filter
        max_price: Maximum price filter
        in_stock: Filter by stock availability (true/false)
        
    Returns:
        JSON response with products list and pagination metadata
    """
    try:
        # Pagination parameters
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 20, type=int), 100)
        
        # Start with active products
        query = Product.get_active_products()
        
        # Apply filters
        category_id = request.args.get('category_id', type=int)
        if category_id:
            query = query.filter_by(category_id=category_id)
        
        search_term = request.args.get('search')
        if search_term:
            search_pattern = f'%{search_term}%'
            query = query.filter(
                (Product.name.ilike(search_pattern)) | 
                (Product.description.ilike(search_pattern))
            )
        
        min_price = request.args.get('min_price', type=float)
        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        
        max_price = request.args.get('max_price', type=float)
        if max_price is not None:
            query = query.filter(Product.price <= max_price)
        
        in_stock = request.args.get('in_stock')
        if in_stock is not None:
            if in_stock.lower() == 'true':
                query = query.filter(Product.stock_quantity > 0)
            elif in_stock.lower() == 'false':
                query = query.filter(Product.stock_quantity == 0)
        
        # Execute query with pagination
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        products = pagination.items
        
        return jsonify({
            'success': True,
            'data': products_schema.dump(products),
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total_items': pagination.total,
                'total_pages': pagination.pages,
                'has_next': pagination.has_next,
                'has_prev': pagination.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@products_bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """
    Get single product by ID.
    
    Args:
        product_id: Product ID
        
    Returns:
        JSON response with product data
    """
    product = Product.query.get(product_id)
    
    if not product or not product.is_active:
        return jsonify({'success': False, 'error': 'Product not found'}), 404
    
    return jsonify({
        'success': True,
        'data': product_schema.dump(product)
    }), 200


@products_bp.route('', methods=['POST'])
@jwt_required()
@admin_required
def create_product():
    """
    Create new product (Admin only).
    
    Request Body:
        name: Product name (required)
        description: Product description
        sku: Stock Keeping Unit (required, unique)
        price: Product price (required)
        stock_quantity: Stock quantity (default: 0)
        category_id: Category ID
        
    Returns:
        JSON response with created product
    """
    try:
        # Validate request data
        data = product_create_schema.load(request.get_json())
        
        # Check if SKU already exists
        if Product.query.filter_by(sku=data['sku']).first():
            return jsonify({'success': False, 'error': 'SKU already exists'}), 400
        
        # Create product
        product = Product(**data)
        db.session.add(product)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Product created successfully',
            'data': product_schema.dump(product)
        }), 201
        
    except ValidationError as err:
        return jsonify({'success': False, 'errors': err.messages}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@products_bp.route('/<int:product_id>', methods=['PUT'])
@jwt_required()
@admin_required
def update_product(product_id):
    """
    Update existing product (Admin only).
    
    Args:
        product_id: Product ID
        
    Returns:
        JSON response with updated product
    """
    try:
        product = Product.query.get(product_id)
        
        if not product or not product.is_active:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        # Validate request data
        data = product_create_schema.load(request.get_json(), partial=True)
        
        # Check if updating SKU to existing value
        if 'sku' in data and data['sku'] != product.sku:
            if Product.query.filter_by(sku=data['sku']).first():
                return jsonify({'success': False, 'error': 'SKU already exists'}), 400
        
        # Update fields
        for key, value in data.items():
            setattr(product, key, value)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Product updated successfully',
            'data': product_schema.dump(product)
        }), 200
        
    except ValidationError as err:
        return jsonify({'success': False, 'errors': err.messages}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@products_bp.route('/<int:product_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_product(product_id):
    """
    Delete product (soft delete, Admin only).
    
    Args:
        product_id: Product ID
        
    Returns:
        JSON response confirming deletion
    """
    try:
        product = Product.query.get(product_id)
        
        if not product or not product.is_active:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        product.soft_delete()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Product deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@products_bp.route('/<int:product_id>/image', methods=['POST'])
@jwt_required()
@admin_required
def upload_product_image(product_id):
    """
    Upload product image to AWS S3 (Admin only).
    
    Args:
        product_id: Product ID
        
    Form Data:
        image: Image file (jpg, png, gif)
        
    Returns:
        JSON response with image URL
    """
    try:
        product = Product.query.get(product_id)
        
        if not product or not product.is_active:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        if 'image' not in request.files:
            return jsonify({'success': False, 'error': 'No image file provided'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        # Upload to S3
        image_url = s3_service.upload_product_image(file, product.sku)
        
        # Update product with image URL
        product.image_url = image_url
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Image uploaded successfully',
            'data': {
                'image_url': image_url,
                'product': product_schema.dump(product)
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@products_bp.route('/low-stock', methods=['GET'])
@jwt_required()
@admin_required
def get_low_stock_products():
    """
    Get products with low stock (Admin only).
    
    Query Parameters:
        threshold: Stock threshold (default: 10)
        
    Returns:
        JSON response with low stock products
    """
    threshold = request.args.get('threshold', 10, type=int)
    products = Product.get_low_stock_products(threshold).all()
    
    return jsonify({
        'success': True,
        'data': products_schema.dump(products),
        'count': len(products)
    }), 200
