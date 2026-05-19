# Shoe Store Management System

Full-stack shoe store built with **Django 5**, **SQLite**, **Bootstrap 5**, and **Pillow**.

## Quick Start

```powershell
cd e:\osama
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_store
python manage.py runserver
```

Open **http://127.0.0.1:8000/**

## Default Admin Account

| Field | Value |
|-------|-------|
| **Username** | `admin` |
| **Password** | `admin12345` |
| **Admin URL** | http://127.0.0.1:8000/admin/ |

> Change this password after first login in production.

## Commands Reference

| Command | Purpose |
|---------|---------|
| `python manage.py migrate` | Apply database migrations |
| `python manage.py setup_store` | Create admin user + 18 demo products with images |
| `python manage.py setup_store --reset-products` | Reload demo products (deletes existing) |
| `python manage.py setup_store --reset-products --with-demo-users` | Reload products + demo customers + sample cart |
| `python manage.py verify_project` | Smoke-test URLs, auth, and cart |
| `python manage.py runserver` | Start development server |
| `python manage.py createsuperuser` | Create additional admin (optional) |

## Project Locations

| Item | Path |
|------|------|
| **Database (SQLite)** | `e:\osama\db.sqlite3` |
| **Media (uploads)** | `e:\osama\media\` |
| **Product images** | `e:\osama\media\products\` |
| **Static files (CSS/JS)** | `e:\osama\static\` |
| **Templates** | `e:\osama\templates\` |

## Folder & App Structure

```
e:\osama\
├── manage.py              # Django CLI entry point
├── requirements.txt       # Python dependencies
├── db.sqlite3             # SQLite database (created after migrate)
├── shoe_store/            # Project config (settings, root URLs)
├── products/              # Product model, CRUD, search, landing
├── users/                 # Register, login, logout
├── cart/                  # Shopping cart (User ↔ Product)
├── templates/             # HTML templates (base, home, cart, etc.)
├── static/                # CSS and JavaScript
└── media/                 # User-uploaded product images
```

### `products` app
- **Product** model: title, description, price, category, image, is_featured, created_at
- Home page with featured section, categories, search, sort, pagination
- Staff CRUD: add / update / delete products
- Product detail page with related items

### `users` app
- Registration with email
- Login / logout with Django sessions
- Flash messages on success

### `cart` app
- **CartItem** model: links `User` + `Product` + quantity
- Add to cart, remove, update quantity, cart total
- Login required for all cart actions

### `orders` app
- **Order** + **OrderItem** models: shipping info, status, COD payment
- Checkout page, order success, order history
- WhatsApp order message to **01114052908** (one-tap send button)

### `shoe_store` project
- `settings.py` — apps, templates, static/media, auth redirects
- `urls.py` — routes admin, products, users, cart; serves media in DEBUG

## Features Checklist

- [x] Register / Login / Logout
- [x] Product CRUD (staff only)
- [x] Product list, detail, search, pagination
- [x] Categories (running, casual, sports, boots, sandals)
- [x] Featured products section
- [x] Shopping cart with quantity and total
- [x] Django admin (products, cart, users)
- [x] Bootstrap 5 responsive UI
- [x] Navbar + footer
- [x] Messages framework
- [x] Demo data command (`setup_store`)
- [x] Image uploads via Pillow
- [x] Checkout with shipping form (COD)
- [x] Order history + WhatsApp order sending

## URL Map

| URL | Name | Access |
|-----|------|--------|
| `/` | home | Public |
| `/product/<id>/` | product_detail | Public |
| `/product/add/` | add_product | Staff |
| `/product/<id>/update/` | update_product | Staff |
| `/product/<id>/delete/` | delete_product | Staff |
| `/users/register/` | register | Public |
| `/users/login/` | login | Public |
| `/users/logout/` | logout | Public |
| `/cart/` | cart | Login required |
| `/orders/checkout/` | checkout | Login required |
| `/orders/history/` | order_history | Login required |
| `/orders/success/<id>/` | order_success | Login required |
| `/admin/` | admin | Superuser |

## Production Notes

1. Set `DEBUG = False` and configure `SECRET_KEY` from environment variables.
2. Set `ALLOWED_HOSTS` to your domain.
3. Run `python manage.py collectstatic` and serve static files via your web server.
4. Use a production database (PostgreSQL) for real deployments.
5. Change the default `admin` password immediately.

## Tech Stack

- Django 5.x
- SQLite
- Pillow (image handling)
- Bootstrap 5 + Bootstrap Icons
