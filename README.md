# AI Smart Shop API

An AI-powered e-commerce backend built with **Python, Django REST Framework, and PostgreSQL**. The project aims to provide a scalable shopping platform with AI-powered semantic product search and personalized product recommendations using Qdrant Cloud.

## Project Overview

AI Smart Shop is a modern e-commerce platform designed to combine traditional online shopping functionality with AI-powered product discovery.

The backend will provide RESTful APIs for authentication, product management, shopping carts, wishlists, orders, payments, reviews, and intelligent product search.

## Technology Stack

### Backend
- Python
- Django
- Django REST Framework
- PostgreSQL
- JWT Authentication

### AI Integration
- Qdrant Cloud
- Qdrant Cloud Inference
- Text Embeddings
- Semantic Product Search
- Similar Product Recommendations

### Payment
- SSLCommerz Payment Gateway
- Cash on Delivery (COD)

## Planned Features

- User registration and authentication
- JWT-based authentication
- User profile and address management
- Product and category management
- Product search, filtering, sorting, and pagination
- Shopping cart management
- Wishlist management
- Order placement and order tracking
- SSLCommerz payment integration
- Cash on Delivery
- Product reviews and ratings
- Inventory and stock management
- Admin dashboard APIs
- AI-powered semantic product search
- Similar product recommendations
- Hybrid keyword and semantic search

## Project Structure

```text
AIsmartShop-API/
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

The project will follow a modular, feature-based Django architecture as development progresses.

## Getting Started

### Prerequisites

- Python 3.14+
- Git
- GitHub Desktop (optional)

### 1. Clone the Repository

```bash
git clone https://github.com/jahir002201/AIsmartShop-API.git
```

```bash
cd AIsmartShop-API
```

Replace `YOUR_USERNAME` with your GitHub username.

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

### 5. Run Development Server

```bash
python manage.py runserver
```

Open the following URL in your browser:

http://127.0.0.1:8000/

## Environment Variables

Environment variables will be configured as the database, authentication, AI, and payment integrations are implemented.

Never commit secret keys, database credentials, or payment gateway credentials to GitHub.

## Development Status

**Current Stage:** Initial Backend Setup

Completed:
- Django project initialization
- Django REST Framework installation
- Python virtual environment setup
- Requirements file configuration
- Git ignore configuration

Upcoming:
- PostgreSQL database configuration
- Django REST Framework configuration
- Modular application architecture
- JWT authentication
- Core e-commerce APIs
- Payment integration
- Qdrant Cloud AI integration
- API testing and deployment

## Project Goals

Build a secure, maintainable, and scalable e-commerce backend with intelligent product discovery and a modern REST API architecture.

## License

This project is currently under development.