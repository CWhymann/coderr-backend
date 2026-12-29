# Coderr Backend

REST API for a service marketplace. Business users publish offers, customers place orders, and both sides interact through reviews.

## Quickstart

Prerequisites: Python 3.12+, Git

    git clone https://github.com/CWhymann/coderr-backend.git
    cd coderr-backend
    python -m venv venv
    venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Optional: create a `.env` file in the project root containing `SECRET_KEY=<long-random-string>`. If `.env` is missing, a temporary key is generated via `get_random_secret_key()`.

Server runs at http://127.0.0.1:8000/api/. Admin at http://127.0.0.1:8000/admin/.

## Usage

### Authentication

Token-based authentication. Register or login to receive a token, then send it in the Authorization header.

    curl -X POST http://127.0.0.1:8000/api/registration/ -H "Content-Type: application/json" -d "{\"username\":\"max\",\"email\":\"max@example.com\",\"password\":\"SecurePass123!\",\"repeated_password\":\"SecurePass123!\",\"type\":\"customer\"}"
    curl -X POST http://127.0.0.1:8000/api/login/ -H "Content-Type: application/json" -d "{\"username\":\"max\",\"password\":\"SecurePass123!\"}"
    curl http://127.0.0.1:8000/api/offers/ -H "Authorization: Token <token>"

### Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | /api/registration/ | - | Register a customer or business user |
| POST | /api/login/ | - | Login and receive a token |
| GET | /api/profile/{pk}/ | Token | Retrieve a profile |
| PATCH | /api/profile/{pk}/ | Token (owner) | Update own profile |
| GET | /api/profiles/business/ | Token | List business profiles |
| GET | /api/profiles/customer/ | Token | List customer profiles |
| GET | /api/offers/ | - | List offers |
| POST | /api/offers/ | Token (business) | Create an offer with exactly 3 details |
| GET | /api/offers/{id}/ | Token | Retrieve an offer |
| PATCH | /api/offers/{id}/ | Token (owner) | Update offer and details |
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
| GET | /api/base-info/ | - | Aggregated platform statistics |

## Project Structure

    coderr_project/
    ├── core/
    ├── auth_app/
    ├── profiles_app/
    ├── offers_app/
    ├── orders_app/
    ├── reviews_app/
    ├── base_info_app/
    ├── manage.py
    └── requirements.txt

## Tests

    python manage.py test

Coverage:

    coverage run --source=. manage.py test
    coverage report -m

## Notes

- An offer must contain exactly three details with unique offer_type values: basic, standard, premium.
- On PATCH /api/offers/{id}/, details are identified by offer_type. Missing, duplicate, or unknown offer_type returns 400.
- A customer can review a business user only once. A duplicate review returns 400; a non-customer receives 403.
- Only the business user of an order can change its status: in_progress, completed, cancelled.
- Profile text fields are returned as empty strings instead of null.
- Offer pagination uses page_size (default 6, maximum 100).
- SECRET_KEY is read from .env. The file is ignored by Git.
- db.sqlite3 and media/ are not tracked in Git.
