# Product Catalog - React 17 + TypeScript Frontend

## 📖 Overview

Modern Single Page Application built with React 17 and TypeScript for product catalog management. Features include product CRUD operations, category management, image upload with AWS S3, advanced search/filtering, and real-time inventory tracking.

## Technology Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| **React** | 17.0.2 | UI library |
| **TypeScript** | 4.3.5 | Type-safe JavaScript |
| **React Router** | 5.2.0 | Client-side routing |
| **Redux Toolkit** | 1.6.1 | Modern Redux development |
| **RTK Query** | 1.6.1 | Data fetching and caching |
| **Material-UI** | 4.12.3 | UI component library |
| **React Hook Form** | 7.12.2 | Form management |
| **Yup** | 0.32.9 | Schema validation |
| **Axios** | 0.21.1 | HTTP client |
| **React Dropzone** | 11.3.4 | File upload |
| **React Image Gallery** | 1.2.7 | Image carousel |
| **Lodash** | 4.17.21 | Utility functions |
| **date-fns** | 2.23.0 | Date utilities |
| **React Testing Library** | 12.0.0 | Component testing |
| **Jest** | 27.0.6 | Testing framework |
| **ESLint** | 7.32.0 | Code linting |
| **Prettier** | 2.3.2 | Code formatting |

## Features

### 1. Product Management
- Product listing with pagination
- Create, edit, delete products
- Product details view with image gallery
- Bulk actions (delete, update status)
- Product duplication
- Import/export CSV
- Real-time inventory tracking

### 2. Category Management
- Hierarchical category tree
- Category CRUD operations
- Category filtering
- Subcategory support
- Category statistics

### 3. Image Management
- Multiple image upload
- AWS S3 integration
- Image preview before upload
- Drag and drop support
- Image compression
- Primary image selection
- Image reordering

### 4. Search & Filtering
- Full-text search
- Advanced filters (category, price, stock, status)
- Sort by multiple fields
- Saved filter presets
- Real-time search suggestions

### 5. Inventory Management
- Stock level tracking
- Low stock alerts
- Stock history
- Bulk stock updates
- Inventory reports

## Project Structure

```
product-catalog-react/
├── public/
│   ├── index.html
│   └── favicon.ico
├── src/
│   ├── api/
│   │   ├── client.ts
│   │   ├── productApi.ts
│   │   └── categoryApi.ts
│   ├── app/
│   │   ├── store.ts
│   │   ├── hooks.ts
│   │   └── rootReducer.ts
│   ├── components/
│   │   ├── common/
│   │   │   ├── Button/
│   │   │   ├── Card/
│   │   │   ├── DataGrid/
│   │   │   ├── Dialog/
│   │   │   ├── Loading/
│   │   │   └── SearchBar/
│   │   ├── layout/
│   │   │   ├── Header/
│   │   │   ├── Sidebar/
│   │   │   └── Layout.tsx
│   │   ├── product/
│   │   │   ├── ProductList/
│   │   │   ├── ProductForm/
│   │   │   ├── ProductCard/
│   │   │   ├── ProductDetails/
│   │   │   ├── ProductFilters/
│   │   │   └── ImageUploader/
│   │   └── category/
│   │       ├── CategoryTree/
│   │       ├── CategoryForm/
│   │       └── CategoryList/
│   ├── features/
│   │   ├── products/
│   │   │   ├── productsSlice.ts
│   │   │   ├── productsApi.ts
│   │   │   └── types.ts
│   │   ├── categories/
│   │   │   ├── categoriesSlice.ts
│   │   │   ├── categoriesApi.ts
│   │   │   └── types.ts
│   │   └── auth/
│   │       ├── authSlice.ts
│   │       └── types.ts
│   ├── pages/
│   │   ├── Dashboard.tsx
│   │   ├── Products.tsx
│   │   ├── ProductDetails.tsx
│   │   ├── ProductForm.tsx
│   │   ├── Categories.tsx
│   │   ├── Login.tsx
│   │   └── NotFound.tsx
│   ├── types/
│   │   ├── product.ts
│   │   ├── category.ts
│   │   └── api.ts
│   ├── utils/
│   │   ├── formatters.ts
│   │   ├── validators.ts
│   │   ├── constants.ts
│   │   └── helpers.ts
│   ├── hooks/
│   │   ├── useDebounce.ts
│   │   ├── useLocalStorage.ts
│   │   └── usePermissions.ts
│   ├── styles/
│   │   ├── theme.ts
│   │   ├── global.css
│   │   └── variables.css
│   ├── App.tsx
│   ├── index.tsx
│   └── react-app-env.d.ts
├── .env.development
├── .env.production
├── tsconfig.json
├── package.json
└── README.md
```

## Key Components with TypeScript

### Product Types

```typescript
// types/product.ts
export interface Product {
  id: string;
  sku: string;
  name: string;
  description: string;
  category: Category;
  price: number;
  costPrice?: number;
  stockQuantity: number;
  lowStockThreshold: number;
  status: ProductStatus;
  images: ProductImage[];
  tags: string[];
  attributes: Record<string, any>;
  createdAt: string;
  updatedAt: string;
}

export interface ProductImage {
  id: string;
  url: string;
  thumbnailUrl: string;
  altText?: string;
  isPrimary: boolean;
  sortOrder: number;
}

export enum ProductStatus {
  ACTIVE = 'ACTIVE',
  INACTIVE = 'INACTIVE',
  OUT_OF_STOCK = 'OUT_OF_STOCK',
  DISCONTINUED = 'DISCONTINUED'
}

export interface ProductFilters {
  search?: string;
  categoryId?: string;
  status?: ProductStatus;
  minPrice?: number;
  maxPrice?: number;
  inStock?: boolean;
  sortBy?: string;
  sortOrder?: 'asc' | 'desc';
  page?: number;
  pageSize?: number;
}

export interface Category {
  id: string;
  name: string;
  slug: string;
  description?: string;
  parentId?: string;
  children?: Category[];
  productCount: number;
}
```

### RTK Query API Definition

```typescript
// features/products/productsApi.ts
import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';
import { Product, ProductFilters } from '../../types/product';

export const productsApi = createApi({
  reducerPath: 'productsApi',
  baseQuery: fetchBaseQuery({
    baseUrl: process.env.REACT_APP_API_URL,
    prepareHeaders: (headers) => {
      const token = localStorage.getItem('token');
      if (token) {
        headers.set('authorization', `Bearer ${token}`);
      }
      return headers;
    }
  }),
  tagTypes: ['Product', 'Products'],
  endpoints: (builder) => ({
    getProducts: builder.query<{ data: Product[]; total: number }, ProductFilters>({
      query: (filters) => ({
        url: '/products',
        params: filters
      }),
      providesTags: ['Products']
    }),
    
    getProductById: builder.query<Product, string>({
      query: (id) => `/products/${id}`,
      providesTags: (result, error, id) => [{ type: 'Product', id }]
    }),
    
    createProduct: builder.mutation<Product, Partial<Product>>({
      query: (product) => ({
        url: '/products',
        method: 'POST',
        body: product
      }),
      invalidatesTags: ['Products']
    }),
    
    updateProduct: builder.mutation<Product, { id: string; data: Partial<Product> }>({
      query: ({ id, data }) => ({
        url: `/products/${id}`,
        method: 'PUT',
        body: data
      }),
      invalidatesTags: (result, error, { id }) => [
        { type: 'Product', id },
        'Products'
      ]
    }),
    
    deleteProduct: builder.mutation<void, string>({
      query: (id) => ({
        url: `/products/${id}`,
        method: 'DELETE'
      }),
      invalidatesTags: ['Products']
    }),
    
    uploadProductImages: builder.mutation<ProductImage[], { productId: string; files: FormData }>({
      query: ({ productId, files }) => ({
        url: `/products/${productId}/images`,
        method: 'POST',
        body: files
      }),
      invalidatesTags: (result, error, { productId }) => [
        { type: 'Product', id: productId }
      ]
    })
  })
});

export const {
  useGetProductsQuery,
  useGetProductByIdQuery,
  useCreateProductMutation,
  useUpdateProductMutation,
  useDeleteProductMutation,
  useUploadProductImagesMutation
} = productsApi;
```

### Product List Component

```typescript
// components/product/ProductList/ProductList.tsx
import React, { useState } from 'react';
import {
  Grid,
  Card,
  CardContent,
  CardActions,
  Typography,
  Button,
  IconButton,
  Chip,
  CircularProgress,
  Box
} from '@material-ui/core';
import { Edit, Delete, Visibility } from '@material-ui/icons';
import { useGetProductsQuery, useDeleteProductMutation } from '../../../features/products/productsApi';
import { Product, ProductFilters } from '../../../types/product';
import { useHistory } from 'react-router-dom';

interface ProductListProps {
  filters: ProductFilters;
}

export const ProductList: React.FC<ProductListProps> = ({ filters }) => {
  const history = useHistory();
  const { data, isLoading, error } = useGetProductsQuery(filters);
  const [deleteProduct] = useDeleteProductMutation();

  const handleView = (id: string) => {
    history.push(`/products/${id}`);
  };

  const handleEdit = (id: string) => {
    history.push(`/products/${id}/edit`);
  };

  const handleDelete = async (id: string) => {
    if (window.confirm('Are you sure you want to delete this product?')) {
      try {
        await deleteProduct(id).unwrap();
      } catch (error) {
        console.error('Failed to delete product:', error);
      }
    }
  };

  if (isLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Typography color="error">
        Error loading products
      </Typography>
    );
  }

  return (
    <Grid container spacing={3}>
      {data?.data.map((product: Product) => (
        <Grid item xs={12} sm={6} md={4} lg={3} key={product.id}>
          <Card>
            <Box
              height={200}
              display="flex"
              alignItems="center"
              justifyContent="center"
              bgcolor="#f5f5f5"
            >
              {product.images[0] ? (
                <img
                  src={product.images[0].thumbnailUrl}
                  alt={product.name}
                  style={{ maxWidth: '100%', maxHeight: '100%' }}
                />
              ) : (
                <Typography variant="body2" color="textSecondary">
                  No image
                </Typography>
              )}
            </Box>
            
            <CardContent>
              <Typography variant="h6" gutterBottom noWrap>
                {product.name}
              </Typography>
              
              <Typography variant="body2" color="textSecondary" gutterBottom>
                SKU: {product.sku}
              </Typography>
              
              <Box display="flex" justifyContent="space-between" alignItems="center" mt={2}>
                <Typography variant="h6" color="primary">
                  ${product.price.toFixed(2)}
                </Typography>
                
                <Chip
                  label={product.status}
                  size="small"
                  color={product.status === 'ACTIVE' ? 'primary' : 'default'}
                />
              </Box>
              
              <Typography variant="body2" color="textSecondary" mt={1}>
                Stock: {product.stockQuantity}
              </Typography>
            </CardContent>
            
            <CardActions>
              <IconButton size="small" onClick={() => handleView(product.id)}>
                <Visibility />
              </IconButton>
              <IconButton size="small" onClick={() => handleEdit(product.id)}>
                <Edit />
              </IconButton>
              <IconButton size="small" onClick={() => handleDelete(product.id)}>
                <Delete />
              </IconButton>
            </CardActions>
          </Card>
        </Grid>
      ))}
    </Grid>
  );
};
```

## Build & Deployment

### Development

```bash
# Install dependencies
npm install

# Start development server
npm start

# Runs on http://localhost:3000
```

### Production Build

```bash
# Build for production
npm run build

# Output directory: build/
```

### Docker Deployment

```dockerfile
# Multi-stage build
FROM node:14-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## Testing

```bash
# Run tests
npm test

# Run tests with coverage
npm test -- --coverage

# Run tests in watch mode
npm test -- --watch
```

## Environment Configuration

### .env.development

```
REACT_APP_API_URL=http://localhost:5000/api
REACT_APP_AWS_S3_BUCKET=dev-product-images
REACT_APP_AWS_REGION=us-east-1
```

### .env.production

```
REACT_APP_API_URL=https://api.products.company.com/api
REACT_APP_AWS_S3_BUCKET=prod-product-images
REACT_APP_AWS_REGION=us-east-1
```

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

© 2021 Company Name. All rights reserved.
