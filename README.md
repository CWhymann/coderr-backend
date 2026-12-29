# Coderr Backend

REST API for a service marketplace. Business users publish offers, customers place orders, and both sides interact through reviews.

[build](https://github.com/CWhymann/coderr-backend#tests) ([image](https://img.shields.io/badge/build-passing-brightgreen)) [version](https://github.com/CWhymann/coderr-backend#quickstart) ([image](https://img.shields.io/badge/version-1.0.0-blue)) [license](https://github.com/CWhymann/coderr-backend#license) ([image](https://img.shields.io/badge/license-MIT-blue))


## Quickstart

**Prerequisites:** Python 3.12+, Git

```powershell
git clone https://github.com/CWhymann/coderr-backend.git
cd coderr-backend
python -m venv venv
# On Windows:
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Server live at `http://127.0.0.1:8000/api/`

Admin interface: `http://127.0.0.1:8000/admin/`

An optional `.env` file can be created in the project root:

```env
SECRET_KEY=your-long-random-secret-key
```

If `.env` is missing, a temporary key is generated via `get_random_secret_key()`.

## Usage

### Authentication

The API uses Token-based authentication. Register or log in to receive a token, then pass it in the `Authorization` header.

```powershell
# Register
curl.exe -X POST http://127.0.0.1:8000/api/registration/ `
  -H "Content-Type: application/json" `
  -d '{"username":"max","email":"max@example.com","password":"SecurePass123!","repeated_password":"SecurePass123!","type":"customer"}'

# Login
curl.exe -X POST http://127.0.0.1:8000/api/login/ `
  -H "Content-Type: application/json" `
  -d '{"username":"max","password":"SecurePass123!"}'

# Authenticated request
curl.exe http://127.0.0.1:8000/api/offers/ `
  -H "Authorization: Token <your_token>"
```

### Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/api/registration/` | – | Register a customer or business user |
| `POST` | `/api/login/` | – | Login and receive a token |
| `GET` | `/api/profile/{pk}/` | Token | Retrieve a profile |
| `PATCH` | `/api/profile/{pk}/` | Token (owner) | Update own profile |
| `GET` | `/api/profiles/business/` | Token | List business profiles |
| `GET` | `/api/profiles/customer/` | Token | List customer profiles |
| `GET` | `/api/offers/` | – | List offers |
| `POST` | `/api/offers/` | Token (business) | Create an offer with exactly 3 details |
| `GET` | `/api/offers/{id}/` | Token | Retrieve an offer |
| `PATCH` | `/api/offers/{id}/` | Token (owner) | Update offer and details |
| `DELETE` | `/api/offers/{id}/` | Token (owner) | Delete an offer |
| `GET` | `/api/offerdetails/{id}/` | Token | Retrieve an offer detail |
| `GET` | `/api/orders/` | Token | List orders of the current user |
| `POST` | `/api/orders/` | Token (customer) | Create an order from an offer detail |
| `PATCH` | `/api/orders/{id}/` | Token (business owner) | Update order status |
| `GET` | `/api/order-count/{business_user_id}/` | Token | Count in-progress orders |
| `GET` | `/api/completed-order-count/{business_user_id}/` | Token | Count completed orders |
| `GET` | `/api/reviews/` | Token | List reviews |
| `POST` | `/api/reviews/` | Token (customer) | Create a review |
| `PATCH` | `/api/reviews/{id}/` | Token (author) | Update rating and description |
| `DELETE` | `/api/reviews/{id}/` | Token (author) | Delete a review |
| `GET` | `/api/base-info/` | – | Aggregated platform statistics |

## Project Structure

```text
coderr-backend/
├── core/
├── auth_app/
├── profiles_app/
├── offers_app/
├── orders_app/
├── reviews_app/
├── base_info_app/
├── manage.py
└── requirements.txt
```

## Tests

Run the test suite:

```powershell
python manage.py test
```

Coverage:

```powershell
coverage run --source=. manage.py test
coverage report -m
```

## Notes

- An offer must contain exactly three details with unique `offer_type` values: `basic`, `standard`, and `premium`.
- When updating offer details via `PATCH /api/offers/{id}/`, each detail is identified by `offer_type`. Missing, duplicate, or unknown values return `400 Bad Request`.
- A customer can review a business user only once. Duplicate reviews return `400 Bad Request`; non-customers receive `403 Forbidden`.
- Only the business user associated with an order can change its status: `in_progress`, `completed`, `cancelled`.
- Profile text fields are returned as empty strings instead of `null`.
- Offer pagination uses `page_size` (default: 6, maximum: 100).
- `SECRET_KEY` is read from `.env`. The file is ignored by Git.
- `db.sqlite3` and `media/` are not tracked by Git.