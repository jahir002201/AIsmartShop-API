# AI Smart Shop API

An AI-powered e-commerce backend built with **Python, Django REST Framework, and PostgreSQL**, featuring intelligent product discovery and recommendations powered by **Qdrant Cloud**.

## Project Overview

AI Smart Shop is a modern e-commerce backend designed to deliver a complete online shopping experience with AI-powered product discovery.

The platform provides RESTful APIs for authentication, product and category management, shopping carts, wishlists, orders, payments, reviews, and intelligent product search.

## Technology Stack

### Backend
- Python 3.14+
- Django
- Django REST Framework
- PostgreSQL
- JWT Authentication
- Pillow
- Python Decouple

### API Documentation
- drf-spectacular
- OpenAPI Schema
- Swagger UI
- ReDoc

### AI Integration
- Qdrant Cloud
- Qdrant Cloud Inference
- Text Embeddings
- Semantic Product Search
- Hybrid Keyword and Semantic Search
- Similar Product Recommendations

### Payment Integration
- SSLCommerz Payment Gateway
- Cash on Delivery (COD)

## Implemented Features

### Authentication & User Management
- User registration and login
- JWT authentication
- User profile management
- Password change
- User address management
- Role-based permissions

### Category Management
- Category creation, update, and deletion
- Category listing and details
- Admin-only category management

### Product Management
- Product CRUD APIs
- Product image upload and management
- Product search and filtering
- Sorting and pagination
- Stock management
- Featured products
- Product ratings and review counts

### Shopping Cart
- Add products to cart
- Update cart item quantities
- Remove cart items
- Clear cart
- Stock validation
- Automatic subtotal calculation

### Wishlist
- Add products to wishlist
- Remove wishlist items
- View wishlist
- Clear wishlist

### Orders & Checkout
- Order placement
- Checkout with shipping information
- Order item snapshots
- Inventory stock deduction
- Order history and details
- Order cancellation
- Stock restoration after eligible cancellation
- Order status management

### Payment Integration
- SSLCommerz sandbox integration
- Payment initialization
- Payment callback handling
- Server-side payment validation
- Payment status tracking
- Cash on Delivery support

### Reviews & Ratings
- Product reviews and ratings
- Purchase verification before reviewing
- Review moderation
- Admin approval
- Average product rating calculation

### AI-Powered Features
- Qdrant Cloud connection
- Product text embedding generation
- Automatic product embedding synchronization
- Semantic product search
- Hybrid keyword and semantic search
- Similar product recommendations

### API Documentation
- Interactive Swagger UI documentation
- OpenAPI schema generation
- ReDoc API reference
- API endpoint exploration
- Request and response documentation

## Project Structure

```text
AIsmartShop-API/
│
├── accounts/
├── api/
├── categories/
├── products/
├── cart/
├── wishlist/
├── orders/
├── payments/
├── reviews/
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── services/
│   ├── qdrant_service.py
│   ├── product_embedding.py
│   ├── semantic_search.py
│   ├── hybrid_search.py
│   └── product_recommendation.py
│
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.14+
- PostgreSQL
- Git
- Qdrant Cloud account
- GitHub Desktop (optional)

### 1. Clone the Repository

```bash
git clone https://github.com/jahir002201/AIsmartShop-API.git
```

```bash
cd AIsmartShop-API
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate Virtual Environment

For Windows Git Bash:

```bash
source .venv/Scripts/activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root and configure the following variables:

```env
SECRET_KEY=your_django_secret_key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432

JWT_SIGNING_KEY=your_jwt_signing_key

QDRANT_URL=your_qdrant_cluster_url
QDRANT_API_KEY=your_qdrant_api_key

SSLCOMMERZ_STORE_ID=your_store_id
SSLCOMMERZ_STORE_PASSWORD=your_store_password
SSLCOMMERZ_IS_LIVE=False

SHIPPING_FEE=60
PAYMENT_CALLBACK_BASE_URL=http://127.0.0.1:8000
```

**Important:** Never commit `.env` or expose secret keys, database credentials, Qdrant API keys, or payment gateway credentials to GitHub.

### 6. Run Database Migrations

```bash
python manage.py migrate
```

### 7. Create an Admin Account

```bash
python manage.py createsuperuser
```

### 8. Start Development Server

```bash
python manage.py runserver
```

API base URL:

```text
http://127.0.0.1:8000/api/v1/
```

## API Documentation

AI Smart Shop API uses **drf-spectacular** to generate OpenAPI documentation.

After starting the development server, access the documentation using these URLs:

| Documentation | Endpoint |
|---|---|
| Swagger UI | `/api/v1/docs/` |
| ReDoc | `/api/v1/redoc/` |
| OpenAPI Schema | `/api/v1/schema/` |

### Local Documentation URLs

- Swagger UI: http://127.0.0.1:8000/api/v1/docs/
- ReDoc: http://127.0.0.1:8000/api/v1/redoc/
- OpenAPI Schema: http://127.0.0.1:8000/api/v1/schema/

## AI Search APIs

| Feature | Endpoint |
|---|---|
| Semantic Search | `/api/v1/products/semantic-search/?q=your_query` |
| Hybrid Search | `/api/v1/products/hybrid-search/?q=your_query` |
| Similar Products | `/api/v1/products/<slug>/recommendations/` |

### Example Requests

Semantic Search:

```http
GET /api/v1/products/semantic-search/?q=electronics
```

Hybrid Search:

```http
GET /api/v1/products/hybrid-search/?q=electronics
```

Similar Product Recommendations:

```http
GET /api/v1/products/<slug>/recommendations/?limit=5
```

## API Modules

| Module | Functionality |
|---|---|
| Accounts | Authentication, profiles, addresses |
| Categories | Category management |
| Products | Product and image management |
| Cart | Shopping cart |
| Wishlist | Wishlist management |
| Orders | Checkout and order management |
| Payments | SSLCommerz and COD |
| Reviews | Product reviews and ratings |
| Services | Qdrant and AI search integration |

## Development Status

**Current Stage:** Core Backend and AI Integration Implemented

### Completed
- Django and DRF project setup
- PostgreSQL integration
- JWT authentication
- Accounts and address APIs
- Category management APIs
- Product and image management APIs
- Cart and wishlist APIs
- Order and checkout APIs
- SSLCommerz payment integration
- Reviews and ratings
- Qdrant Cloud integration
- Automatic product embedding synchronization
- Semantic product search
- Hybrid keyword and semantic search
- Similar product recommendations
- Swagger UI and ReDoc documentation setup
- OpenAPI schema generation

### Further Work
- Comprehensive automated test coverage
- Production deployment
- Performance optimization
- Frontend integration
- Production security configuration

## Future Frontend

The planned frontend will use:

- React
- Vite
- TypeScript
- Tailwind CSS
- React Router
- Axios

## License

This project is currently under development.