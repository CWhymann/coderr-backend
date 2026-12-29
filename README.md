# Coderr Backend

A REST API for a service marketplace built with Django and Django REST Framework.

The application connects customers and business users. Businesses can publish offers with different service packages. Customers can place orders, and customers can review businesses after their interaction.

## Tech Stack

- Python
- Django
- Django REST Framework
- SQLite
- Token Authentication
- django-filter

## Installation

```powershell
git clone https://github.com/CWhymann/coderr-backend.git
cd coderr-backend

python -m venv venv
venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API is available at `http://127.0.0.1:8000/api/`.

The Django admin interface is available at `http://127.0.0.1:8000/admin/`.

For local development, a `.env` file can be used to provide a `SECRET_KEY`. If none is configured, a random development key is generated at startup.

## API Overview

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/registration/` | User registration |
| POST | `/api/login/` | Token authentication |
| GET, PATCH | `/api/profile/{pk}/` | Retrieve or update a profile |
| GET | `/api/profiles/business/` | List business profiles |
| GET | `/api/profiles/customer/` | List customer profiles |
| GET, POST | `/api/offers/` | List or create offers |
| GET, PATCH, DELETE | `/api/offers/{id}/` | Retrieve, update or delete an offer |
| GET | `/api/offerdetails/{id}/` | Retrieve offer details |
| GET, POST | `/api/orders/` | List or create orders |
| PATCH | `/api/orders/{id}/` | Update order status |
| GET | `/api/order-count/{business_user_id}/` | Count in-progress orders |
| GET | `/api/completed-order-count/{business_user_id}/` | Count completed orders |
| GET, POST | `/api/reviews/` | List or create reviews |
| PATCH, DELETE | `/api/reviews/{id}/` | Update or delete a review |
| GET | `/api/base-info/` | Platform statistics |

## Main Features

- Separate customer and business user roles
- Token-based authentication
- Profile management
- Offer management with three service packages: `basic`, `standard` and `premium`
- Order creation based on offer details
- Order status management
- Customer reviews and ownership-based permissions
- Filtering, ordering and pagination

## Project Structure

```text
coderr-backend/
├── auth_app/
├── base_info_app/
├── core/
├── offers_app/
├── orders_app/
├── profiles_app/
├── reviews_app/
├── .gitignore
├── manage.py
├── README.md
└── requirements.txt
```

## Tests

Run the test suite:

```powershell
python manage.py test
```

Run test coverage:

```powershell
coverage run --source=. manage.py test
coverage report -m
```

## Notes

- Offers contain exactly three details with unique offer types.
- Offer details are identified by `offer_type` during updates.
- Customers can submit one review per business user.
- Only the associated business user can update an order's status.
- Profile text fields are serialized as empty strings instead of `null`.
- Offer pagination uses `page_size` (default: 6, maximum: 100).

## Configuration

The project uses environment variables for sensitive settings. The `.env` file, SQLite database and uploaded media files are excluded from version control.

The current Django settings are intended for development, not production deployment.