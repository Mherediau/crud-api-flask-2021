"""
Category model for CRUD API.
Represents product categories with hierarchical support.
"""
from datetime import datetime
from app import db
from slugify import slugify


class Category(db.Model):
    """
    Category model representing product categorization.
    
    Supports hierarchical categories with parent-child relationships.
    
    Attributes:
        id: Primary key
        name: Category name
        slug: URL-friendly slug generated from name
        description: Category description
        parent_id: Foreign key to parent category (for hierarchy)
        is_active: Soft delete flag
        created_at: Timestamp of creation
        updated_at: Timestamp of last update
        deleted_at: Timestamp of soft deletion
    """
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    parent_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    products = db.relationship('Product', back_populates='category', lazy='dynamic')
    parent = db.relationship('Category', remote_side=[id], backref='children')
    
    def __repr__(self):
        """String representation of Category."""
        return f'<Category {self.slug}: {self.name}>'
    
    def __init__(self, name, description=None, parent_id=None):
        """
        Initialize category with auto-generated slug.
        
        Args:
            name: Category name
            description: Optional description
            parent_id: Optional parent category ID
        """
        self.name = name
        self.slug = self.generate_slug(name)
        self.description = description
        self.parent_id = parent_id
    
    @staticmethod
    def generate_slug(name):
        """
        Generate URL-friendly slug from name.
        
        Args:
            name: Category name
            
        Returns:
            str: Slugified name
        """
        return slugify(name, separator='-', lowercase=True)
    
    def to_dict(self, include_products=False):
        """
        Convert category to dictionary.
        
        Args:
            include_products: Whether to include product list
            
        Returns:
            dict: Category data as dictionary
        """
        data = {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'parent_id': self.parent_id,
            'parent_name': self.parent.name if self.parent else None,
            'is_active': self.is_active,
            'product_count': self.products.count(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_products:
            data['products'] = [p.to_dict() for p in self.products.filter_by(is_active=True).all()]
        
        return data
    
    def get_product_count(self):
        """
        Get count of active products in category.
        
        Returns:
            int: Number of active products
        """
        return self.products.filter_by(is_active=True, deleted_at=None).count()
    
    def get_subcategories(self):
        """
        Get all child categories.
        
        Returns:
            list: List of child Category objects
        """
        return Category.query.filter_by(parent_id=self.id, is_active=True).all()
    
    def get_full_path(self):
        """
        Get full category path (e.g., "Electronics > Computers > Laptops").
        
        Returns:
            str: Full category path
        """
        if self.parent:
            return f"{self.parent.get_full_path()} > {self.name}"
        return self.name
    
    def soft_delete(self):
        """Mark category as deleted without removing from database."""
        self.is_active = False
        self.deleted_at = datetime.utcnow()
        
        # Also soft delete all child categories
        for child in self.children:
            child.soft_delete()
    
    @classmethod
    def get_active_categories(cls):
        """
        Get all active (non-deleted) categories.
        
        Returns:
            Query: SQLAlchemy query for active categories
        """
        return cls.query.filter_by(is_active=True, deleted_at=None)
    
    @classmethod
    def get_root_categories(cls):
        """
        Get all top-level categories (no parent).
        
        Returns:
            Query: SQLAlchemy query for root categories
        """
        return cls.get_active_categories().filter_by(parent_id=None)
    
    @classmethod
    def get_by_slug(cls, slug):
        """
        Get category by slug.
        
        Args:
            slug: Category slug
            
        Returns:
            Category: Category object or None
        """
        return cls.get_active_categories().filter_by(slug=slug).first()
    
    @classmethod
    def search_by_name(cls, search_term):
        """
        Search categories by name.
        
        Args:
            search_term: Term to search for
            
        Returns:
            Query: SQLAlchemy query with matching categories
        """
        search_pattern = f'%{search_term}%'
        return cls.get_active_categories().filter(cls.name.ilike(search_pattern))
