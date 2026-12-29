# Coderr Backend

REST API for a service marketplace built with Django and Django REST Framework. Business users publish offers, customers place orders, and both sides interact through reviews.

## Quickstart

Prerequisites: Python 3.12+, Git

Clone the repository and install the dependencies:

```powershell
git clone https://github.com/CWhymann/coderr-backend.git
cd coderr-backend
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Apply migrations and create an administrator account:

```powershell
python manage.py migrate
python manage.py createsuperuser
```

Start the development server:

```powershell
python manage.py runserver
```

The API is available at http://127.0.0.1:8000/api/.
The admin interface is available at http://127.0.0.1:8000/admin/.

For local development, an optional `.env` file can be created in the project root:

```env
SECRET_KEY=your-long-random-secret-key
```

If no `SECRET_KEY` is configured, Django generates a random development key at startup. The `.env` file is excluded from Git.

## Usage

### Authentication

The API uses token-based authentication. Register or log in to receive an authentication token. Include this token in the `Authorization` header for authenticated requests.

Register a customer:

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/registration/ `
  -H "Content-Type: application/json" `
  -d '{"username":"max","email":"max@example.com","password":"SecurePass123!","repeated_password":"SecurePass123!","type":"customer"}'
```

Log in:

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/login/ `
  -H "Content-Type: application/json" `
  -d '{"username":"max","password":"SecurePass123!"}'
```

Use the returned token:

```powershell
curl.exe http://127.0.0.1:8000/api/offers/ `
  -H "Authorization: Token <token>"
```

### Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | /api/registration/ | Public | Register a customer or business user |
| POST | /api/login/ | Public | Login and receive a token |
| GET | /api/profile/{pk}/ | Token | Retrieve a profile |
| PATCH | /api/profile/{pk}/ | Token (owner) | Update own profile |
| GET | /api/profiles/business/ | Token | List business profiles |
| GET | /api/profiles/customer/ | Token | List customer profiles |
| GET | /api/offers/ | Public | List offers |
| POST | /api/offers/ | Token (business) | Create an offer with exactly 3 details |
| GET | /api/offers/{id}/ | Token | Retrieve an offer |
| PATCH | /api/offers/{id}/ | Token (owner) | Update an offer and its details |
| DELETE | /api/offers/{id}/ | Token (owner) | Delete an offer |
| GET | /api/offerdetails/{id}/ | Token | Retrieve an offer detail |
| GET | /api/orders/ | Token | List orders of the current user |
| POST | /api/orders/ | Token (customer) | Create an order from an offer detail |
| PATCH | /api/orders/{id}/ | Token (business owner) | Update order status |
| GET | /api/order-count/{business_user_id}/ | Token | Count in-progress orders |
| GET | /api/completed-order-count/{business_user_id}/ | Token | Count completed orders |
| GET | /api/reviews/ | Token | List reviews |
| POST | /api/reviews/ | Token (customer) | Create a review |
| PATCH | /api/reviews/{id}/ | Token (author) | Update rating and description |
| DELETE | /api/reviews/{id}/ | Token (author) | Delete a review |
| GET | /api/base-info/ | Public | Aggregated platform statistics |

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

Coverage:

```powershell
coverage run --source=. manage.py test
coverage report -m
```

## Notes

- An offer must contain exactly three details with unique `offer_type` values: `basic`, `standard`, and `premium`.
- When updating offer details via `PATCH /api/offers/{id}/`, each detail is identified by `offer_type`. Missing, duplicate, or unknown values result in a `400 Bad Request` response.
- A customer can review a business user only once. Duplicate reviews return `400 Bad Request`.
- Only customers can create reviews. Other user types receive `403 Forbidden`.
- Only the business user associated with an order can change its status.
- Valid order statuses are `in_progress`, `completed`, and `cancelled`.
- Profile text fields are returned as empty strings instead of `null`.
- Offer pagination uses `page_size` (default: 6, maximum: 100).
- `SECRET_KEY` is loaded from `.env` or generated for local development if no environment variable is provided.
- The `.env` file is excluded from Git.
- `db.sqlite3` and uploaded files in `media/` are not tracked by Git.

**Production note:** The current Django settings are intended for development. A production deployment requires appropriate settings for `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS.