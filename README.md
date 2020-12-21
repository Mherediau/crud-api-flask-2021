# CRUD API - Python Flask 2021 Implementation

## Project Overview

RESTful API service built with Flask 2.0 for managing products and categories with full CRUD operations. Features AWS S3 integration for file uploads, JWT authentication, PostgreSQL database, and full testing suite.

## Technology Stack

| Category               | Technology           | Version        |
| ---------------------- | -------------------- | -------------- |
| **Framework**          | Flask                | 2.0.3          |
| **Language**           | Python               | 3.9+           |
| **Database**           | PostgreSQL           | 13.x           |
| **ORM**                | SQLAlchemy           | 1.4.41         |
| **Serialization**      | Marshmallow          | 3.17.0         |
| **Authentication**     | Flask-JWT-Extended   | 4.4.4          |
| **Cloud Storage**      | AWS S3 (Boto3)       | 1.24.28        |
| **Database Migration** | Flask-Migrate        | 3.1.0          |
| **WSGI Server**        | Gunicorn             | 20.1.0         |
| **Testing**            | pytest, pytest-flask | 7.1.2, 1.2.0   |
| **Code Quality**       | pylint, black        | 2.14.5, 22.6.0 |
| **API Documentation**  | Flask-RESTX          | 0.5.1          |

## Architecture

```
┌─────────────────────────────────────────┐
│          Client Applications            │
│     (Web, Mobile, Third-party APIs)     │
└──────────────┬──────────────────────────┘
               │ HTTPS/REST
               ▼
┌─────────────────────────────────────────┐
│         Flask Application               │
│  ┌───────────────────────────────────┐  │
│  │  API Blueprints (Resources)       │  │
│  │  - Products  - Categories         │  │
│  │  - Auth      - Health             │  │
│  └───────────┬───────────────────────┘  │
│              │                           │
│  ┌───────────▼───────────────────────┐  │
│  │  Business Logic Layer             │  │
│  │  - Validation (Marshmallow)       │  │
│  │  - Authorization (JWT)            │  │
│  └───────────┬───────────────────────┘  │
│              │                           │
│  ┌───────────▼───────────────────────┐  │
│  │  Data Access Layer (SQLAlchemy)   │  │
│  │  - Models  - Queries              │  │
│  └───────────┬───────────────────────┘  │
└──────────────┼───────────────────────────┘
               │
    ┌──────────┴───────────┐
    │                      │
    ▼                      ▼
┌─────────┐          ┌─────────┐
│PostgreSQL│          │ AWS S3  │
│ Database│          │ Storage │
└─────────┘          └─────────┘
```

## Key Features

### 1. **RESTful API Design**

- Resource-based URLs
- Standard HTTP methods (GET, POST, PUT, DELETE)
- JSON request/response format
- Proper HTTP status codes
- HATEOAS links in responses

### 2. **Product Management**

- Create, read, update, delete products
- Image upload to AWS S3
- Pagination and filtering
- Category association
- Stock tracking
- Price history

### 3. **Category Management**

- Hierarchical category structure
- Category CRUD operations
- Product count per category
- Category slug generation

### 4. **Authentication & Authorization**

- JWT token-based authentication
- Access token and refresh token
- Role-based access control (Admin, User)
- Password hashing with bcrypt

### 5. **File Upload**

- AWS S3 integration for product images
- Presigned URL generation
- Image validation (size, format)
- Automatic thumbnail generation

### 6. **Database Features**

- SQLAlchemy ORM
- Database migrations with Alembic
- Connection pooling
- Soft delete support
- Audit trails (created_at, updated_at)

## API Endpoints

### Authentication

```
POST   /api/auth/register          - Register new user
POST   /api/auth/login             - Login and get JWT tokens
POST   /api/auth/refresh           - Refresh access token
POST   /api/auth/logout            - Logout (invalidate tokens)
GET    /api/auth/profile           - Get current user profile
```

### Products

```
GET    /api/products               - List all products (paginated)
GET    /api/products/:id           - Get product by ID
POST   /api/products               - Create new product (Admin only)
PUT    /api/products/:id           - Update product (Admin only)
DELETE /api/products/:id           - Delete product (Admin only)
POST   /api/products/:id/image     - Upload product image
GET    /api/products/search        - Search products by name/description
GET    /api/products/category/:id  - Get products by category
```

### Categories

```
GET    /api/categories             - List all categories
GET    /api/categories/:id         - Get category by ID
POST   /api/categories             - Create new category (Admin only)
PUT    /api/categories/:id         - Update category (Admin only)
DELETE /api/categories/:id         - Delete category (Admin only)
GET    /api/categories/:id/products - Get products in category
```

### Health & Monitoring

```
GET    /health                     - Health check endpoint
GET    /api/docs                   - API documentation (Swagger UI)
```

## Database Schema

### Products Table

```sql
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    sku VARCHAR(50) UNIQUE NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INTEGER DEFAULT 0,
    category_id INTEGER REFERENCES categories(id),
    image_url VARCHAR(500),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);
```

### Categories Table

```sql
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    parent_id INTEGER REFERENCES categories(id),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP NULL
);
```

### Users Table

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Configuration

### Environment Variables

```bash
# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=production
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/crud_api_db

# JWT Configuration
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ACCESS_TOKEN_EXPIRES=3600
JWT_REFRESH_TOKEN_EXPIRES=2592000

# AWS S3 Configuration
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_S3_BUCKET=your-bucket-name
AWS_REGION=us-east-1

# CORS
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com

# Pagination
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100
```

## Project Structure

```
CRUD_API_PythonFlask_2021_Implementation/
├── app/
│   ├── __init__.py                 # Flask app factory
│   ├── config.py                   # Configuration classes
│   ├── models/
│   │   ├── __init__.py
│   │   ├── product.py              # Product model
│   │   ├── category.py             # Category model
│   │   └── user.py                 # User model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── product_schema.py       # Product serialization
│   │   ├── category_schema.py      # Category serialization
│   │   └── user_schema.py          # User serialization
│   ├── blueprints/
│   │   ├── __init__.py
│   │   ├── products.py             # Products routes
│   │   ├── categories.py           # Categories routes
│   │   └── auth.py                 # Authentication routes
│   ├── services/
│   │   ├── __init__.py
│   │   ├── s3_service.py           # AWS S3 operations
│   │   └── auth_service.py         # JWT authentication
│   └── utils/
│       ├── __init__.py
│       ├── decorators.py           # Custom decorators
│       └── validators.py           # Input validators
├── tests/
│   ├── __init__.py
│   ├── conftest.py                 # pytest configuration
│   ├── test_products.py            # Product tests
│   ├── test_categories.py          # Category tests
│   └── test_auth.py                # Authentication tests
├── migrations/                      # Alembic migrations
├── .env.example                     # Environment template
├── .gitignore
├── app.py                          # Application entry point
├── requirements.txt                # Python dependencies
├── requirements-dev.txt            # Development dependencies
├── docker-compose.yml              # Docker Compose configuration
├── Dockerfile                      # Docker image
├── pytest.ini                      # pytest configuration
├── .pylintrc                       # pylint configuration
└── README.md                       # This file
```

## Installation

### Local Development

1. **Clone and setup virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

2. **Configure environment**

```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Initialize database**

```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

4. **Run development server**

```bash
flask run --reload
```

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_products.py

# Run with verbose output
pytest -v
```

## API Usage Examples

### Create Product

```bash
curl -X POST http://localhost:5000/api/products \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop Dell XPS 15",
    "description": "High-performance laptop",
    "sku": "LAPTOP-DELL-XPS15-001",
    "price": 1499.99,
    "stock_quantity": 25,
    "category_id": 1
  }'
```

### Get Products with Pagination

```bash
curl -X GET "http://localhost:5000/api/products?page=1&per_page=20&category_id=1"
```

### Upload Product Image

```bash
curl -X POST http://localhost:5000/api/products/1/image \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "image=@product-image.jpg"
```

## Security Considerations

1. **Authentication**: JWT tokens with short expiration times
2. **Password Storage**: bcrypt hashing with salt
3. **SQL Injection**: SQLAlchemy ORM with parameterized queries
4. **CORS**: Configured allowed origins
5. **Rate Limiting**: Flask-Limiter for API endpoints
6. **Input Validation**: Marshmallow schema validation
7. **HTTPS**: SSL/TLS in production (configured in reverse proxy)
8. **Environment Variables**: Sensitive data in .env files

## Performance Optimizations

1. **Database Connection Pooling**: SQLAlchemy pool configuration
2. **Query Optimization**: Eager loading for relationships
3. **Caching**: Flask-Caching for frequently accessed data
4. **Pagination**: Limit result sets
5. **Index Strategy**: Indexes on foreign keys and search columns
6. **Async S3 Uploads**: Non-blocking file operations

## CI/CD Pipeline (GitHub Actions)

```yaml
# Automated testing, linting, and deployment
- Run pytest test suite
- Code coverage reporting
- Linting with pylint and black
- Docker image build and push
- Deploy to AWS ECS/Fargate
```

## Monitoring & Logging

- **Logging**: Python logging module with rotating file handlers
- **Error Tracking**: Sentry integration for production
- **Metrics**: Prometheus metrics endpoint
- **Health Checks**: /health endpoint for load balancer

## Future Enhancements

- [ ] GraphQL API support
- [ ] WebSocket support for real-time updates
- [ ] Redis caching layer
- [ ] Elasticsearch integration for advanced search
- [ ] Rate limiting per user
- [ ] API versioning (v2)
- [ ] Audit log for all changes
- [ ] Multi-language support

## License

MIT License - See LICENSE file for details

## Support

Open an issue for bugs or questions.
