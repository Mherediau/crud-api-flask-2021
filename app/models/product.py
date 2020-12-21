"""
Product model for CRUD API.
Represents products in the e-commerce catalog.
"""
from datetime import datetime
from app import db


class Product(db.Model):
    """
    Product model representing items in the catalog.
    
    Attributes:
        id: Primary key
        name: Product name
        description: Detailed product description
        sku: Stock Keeping Unit (unique identifier)
        price: Product price in USD
        stock_quantity: Available quantity in stock
        category_id: Foreign key to Category
        image_url: URL to product image in AWS S3
        is_active: Soft delete flag
        created_at: Timestamp of creation
        updated_at: Timestamp of last update
        deleted_at: Timestamp of soft deletion
    """
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text)
    sku = db.Column(db.String(50), unique=True, nullable=False, index=True)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock_quantity = db.Column(db.Integer, default=0)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    image_url = db.Column(db.String(500))
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    category = db.relationship('Category', back_populates='products')
    
    def __repr__(self):
        """String representation of Product."""
        return f'<Product {self.sku}: {self.name}>'
    
    def to_dict(self):
        """
        Convert product to dictionary.
        
        Returns:
            dict: Product data as dictionary
        """
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'sku': self.sku,
            'price': float(self.price) if self.price else 0.0,
            'stock_quantity': self.stock_quantity,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else None,
            'image_url': self.image_url,
            'is_active': self.is_active,
            'in_stock': self.stock_quantity > 0,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def is_in_stock(self):
        """
        Check if product is in stock.
        
        Returns:
            bool: True if stock quantity > 0
        """
        return self.stock_quantity > 0
    
    def reduce_stock(self, quantity):
        """
        Reduce stock quantity.
        
        Args:
            quantity: Amount to reduce
            
        Raises:
            ValueError: If insufficient stock
        """
        if self.stock_quantity < quantity:
            raise ValueError(f'Insufficient stock. Available: {self.stock_quantity}, Requested: {quantity}')
        self.stock_quantity -= quantity
    
    def increase_stock(self, quantity):
        """
        Increase stock quantity.
        
        Args:
            quantity: Amount to add
        """
        self.stock_quantity += quantity
    
    def soft_delete(self):
        """Mark product as deleted without removing from database."""
        self.is_active = False
        self.deleted_at = datetime.utcnow()
    
    @classmethod
    def get_active_products(cls):
        """
        Get all active (non-deleted) products.
        
        Returns:
            Query: SQLAlchemy query for active products
        """
        return cls.query.filter_by(is_active=True, deleted_at=None)
    
    @classmethod
    def search_by_name(cls, search_term):
        """
        Search products by name or description.
        
        Args:
            search_term: Term to search for
            
        Returns:
            Query: SQLAlchemy query with matching products
        """
        search_pattern = f'%{search_term}%'
        return cls.get_active_products().filter(
            (cls.name.ilike(search_pattern)) | 
            (cls.description.ilike(search_pattern))
        )
    
    @classmethod
    def get_by_category(cls, category_id):
        """
        Get products by category ID.
        
        Args:
            category_id: Category ID to filter by
            
        Returns:
            Query: SQLAlchemy query for products in category
        """
        return cls.get_active_products().filter_by(category_id=category_id)
    
    @classmethod
    def get_low_stock_products(cls, threshold=10):
        """
        Get products with stock below threshold.
        
        Args:
            threshold: Stock quantity threshold
            
        Returns:
            Query: SQLAlchemy query for low stock products
        """
        return cls.get_active_products().filter(cls.stock_quantity <= threshold)
