"""
AWS S3 service for file upload and management.
Handles product image uploads to Amazon S3 bucket.
"""
import os
import uuid
from datetime import datetime
from flask import current_app
import boto3
from botocore.exceptions import ClientError
from werkzeug.utils import secure_filename


class S3Service:
    """
    Service class for AWS S3 operations.
    
    Provides methods for uploading, deleting, and generating presigned URLs
    for files stored in AWS S3.
    """
    
    def __init__(self):
        """Initialize S3 client with credentials from environment."""
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
            region_name=os.getenv('AWS_REGION', 'us-east-1')
        )
        self.bucket_name = os.getenv('AWS_S3_BUCKET')
        self.allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        self.max_file_size = 5 * 1024 * 1024  # 5MB
    
    def allowed_file(self, filename):
        """
        Check if file extension is allowed.
        
        Args:
            filename: Name of the file
            
        Returns:
            bool: True if extension is allowed
        """
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in self.allowed_extensions
    
    def generate_unique_filename(self, original_filename, prefix=''):
        """
        Generate unique filename with timestamp and UUID.
        
        Args:
            original_filename: Original file name
            prefix: Optional prefix for filename
            
        Returns:
            str: Unique filename
        """
        filename = secure_filename(original_filename)
        extension = filename.rsplit('.', 1)[1].lower()
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        
        if prefix:
            return f"{prefix}_{timestamp}_{unique_id}.{extension}"
        return f"{timestamp}_{unique_id}.{extension}"
    
    def upload_product_image(self, file, product_sku):
        """
        Upload product image to S3.
        
        Args:
            file: File object from Flask request
            product_sku: Product SKU for filename prefix
            
        Returns:
            str: Public URL of uploaded file
            
        Raises:
            ValueError: If file validation fails
            Exception: If S3 upload fails
        """
        # Validate file
        if not file:
            raise ValueError('No file provided')
        
        if not self.allowed_file(file.filename):
            raise ValueError(f'File type not allowed. Allowed types: {self.allowed_extensions}')
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > self.max_file_size:
            raise ValueError(f'File size exceeds maximum limit of {self.max_file_size / (1024*1024)}MB')
        
        # Generate unique filename
        filename = self.generate_unique_filename(file.filename, prefix=f'product_{product_sku}')
        s3_key = f'products/{filename}'
        
        try:
            # Upload to S3 with public-read ACL
            self.s3_client.upload_fileobj(
                file,
                self.bucket_name,
                s3_key,
                ExtraArgs={
                    'ACL': 'public-read',
                    'ContentType': file.content_type or 'image/jpeg',
                    'CacheControl': 'max-age=31536000'  # Cache for 1 year
                }
            )
            
            # Construct public URL
            region = os.getenv('AWS_REGION', 'us-east-1')
            public_url = f'https://{self.bucket_name}.s3.{region}.amazonaws.com/{s3_key}'
            
            return public_url
            
        except ClientError as e:
            current_app.logger.error(f'S3 upload error: {str(e)}')
            raise Exception(f'Failed to upload file to S3: {str(e)}')
    
    def delete_file(self, file_url):
        """
        Delete file from S3 by URL.
        
        Args:
            file_url: Full S3 URL of file to delete
            
        Returns:
            bool: True if deleted successfully
        """
        try:
            # Extract S3 key from URL
            s3_key = file_url.split('.amazonaws.com/')[-1]
            
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            return True
            
        except ClientError as e:
            current_app.logger.error(f'S3 delete error: {str(e)}')
            return False
    
    def generate_presigned_url(self, s3_key, expiration=3600):
        """
        Generate presigned URL for private file access.
        
        Args:
            s3_key: S3 object key
            expiration: URL expiration time in seconds (default: 1 hour)
            
        Returns:
            str: Presigned URL or None if error
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': s3_key
                },
                ExpiresIn=expiration
            )
            return url
            
        except ClientError as e:
            current_app.logger.error(f'Error generating presigned URL: {str(e)}')
            return None
    
    def upload_file(self, file, folder='uploads'):
        """
        Generic file upload to S3.
        
        Args:
            file: File object from Flask request
            folder: S3 folder/prefix
            
        Returns:
            str: Public URL of uploaded file
        """
        if not file or not self.allowed_file(file.filename):
            raise ValueError('Invalid file')
        
        filename = self.generate_unique_filename(file.filename)
        s3_key = f'{folder}/{filename}'
        
        try:
            self.s3_client.upload_fileobj(
                file,
                self.bucket_name,
                s3_key,
                ExtraArgs={'ACL': 'public-read'}
            )
            
            region = os.getenv('AWS_REGION', 'us-east-1')
            return f'https://{self.bucket_name}.s3.{region}.amazonaws.com/{s3_key}'
            
        except ClientError as e:
            raise Exception(f'S3 upload failed: {str(e)}')
    
    def list_files(self, prefix=''):
        """
        List files in S3 bucket with optional prefix.
        
        Args:
            prefix: S3 key prefix to filter
            
        Returns:
            list: List of file keys
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            if 'Contents' in response:
                return [obj['Key'] for obj in response['Contents']]
            return []
            
        except ClientError as e:
            current_app.logger.error(f'Error listing S3 files: {str(e)}')
            return []
