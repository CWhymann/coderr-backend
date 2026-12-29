# Coderr Backend

REST API for a service marketplace. Business users publish offers, customers place orders, and both sides interact through reviews.

## Quickstart

### Prerequisites

- Python 3.12 or newer
- Git

### Installation (Windows PowerShell)

Clone the repository and navigate into the project directory:

```powershell
git clone https://github.com/CWhymann/coderr-backend.git
cd coderr-backend
```

Create and activate a virtual environment:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

Apply database migrations:

```powershell
python manage.py migrate
```

Create an administrator account:

```powershell
python manage.py createsuperuser
```

Start the development server:

```powershell
python manage.py runserver
```

The API is available at:

http://127.0.0.1:8000/api/

The Django administration interface is available at:

http://127.0.0.1:8000/admin/

### Environment Configuration

The project uses `python-dotenv` to load environment variables from a `.env` file in the project root.

Create a `.env` file containing:

```env
SECRET_KEY=your-long-random-secret-key
```

If no `SECRET_KEY` is provided, Django generates a random development key at startup.

**Important:** The current configuration is intended for local development. Before deploying the project, configure a persistent secret key, `DEBUG=False`, and the appropriate `ALLOWED_HOSTS` settings.

The `.env` file is excluded from Git.

## Usage

### Authentication

The API uses token-based authentication.

Register a customer or business user:

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/registration/ `
  -H "Content-Type: application/json" `
  -d '{"username":"max","email":"max@example.com","password":"SecurePass123!","repeated_password":"SecurePass123!","type":"customer"}'
```

Log in to receive an authentication token:

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/login/ `
  -H "Content-Type: application/json" `
  -d '{"username":"max","password":"SecurePass123!"}'
```

Use the returned token in the `Authorization` header for authenticated requests:

```powershell
curl.exe http://127.0.0.1:8000/api/offers/ `
  -H "Authorization: Token <token>"
```

### API Endpoints

| Method | Path | Authentication | Description |
|---|---|---|---|
| POST | `/api/registration/` | Public | Register a customer or business user |
| POST | `/api/login/` | Public | Login and receive a token |
| GET | `/api/profile/{pk}/` | Token | Retrieve a profile |
| PATCH | `/api/profile/{pk}/` | Token (owner) | Update own profile |
| GET | `/api/profiles/business/` | Token | List business profiles |
| GET | `/api/profiles/customer/` | Token | List customer profiles |
| GET | `/api/offers/` | Public | List offers |
| POST | `/api/offers/` | Token (business) | Create an offer with exactly 3 details |
| GET | `/api/offers/{id}/` | Token | Retrieve an offer |
| PATCH | `/api/offers/{id}/` | Token (owner) | Update an offer and its details |
| DELETE | `/api/offers/{id}/` | Token (owner) | Delete an offer |
| GET | `/api/offerdetails/{id}/` | Token | Retrieve an offer detail |
| GET | `/api/orders/` | Token | List orders of the current user |
| POST | `/api/orders/` | Token (customer) | Create an order from an offer detail |
| PATCH | `/api/orders/{id}/` | Token (business owner) | Update order status |
| GET | `/api/order-count/{business_user_id}/` | Token | Count in-progress orders |
| GET | `/api/completed-order-count/{business_user_id}/` | Token | Count completed orders |
| GET | `/api/reviews/` | Token | List reviews |
| POST | `/api/reviews/` | Token (customer) | Create a review |
| PATCH | `/api/reviews/{id}/` | Token (author) | Update rating and description |
| DELETE | `/api/reviews/{id}/` | Token (author) | Delete a review |
| GET | `/api/base-info/` | Public | Retrieve aggregated platform statistics |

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

Run the complete test suite:

```powershell
python manage.py test
```

### Test Coverage

Run the tests with coverage measurement:

```powershell
coverage run --source=. manage.py test
```

Display the coverage report:

```powershell
coverage report -m
```

## Notes

- An offer must contain exactly three details with unique `offer_type` values: `basic`, `standard`, and `premium`.
- When updating offer details via `PATCH /api/offers/{id}/`, each detail is identified by its `offer_type`. Missing, duplicate, or unknown values result in a `400 Bad Request` response.
- A customer can review a business user only once. Duplicate reviews result in a `400 Bad Request` response.
- Only customers can create reviews. Other user types receive a `403 Forbidden` response.
- Only the business user associated with an order can change its status.
- Valid order statuses are `in_progress`, `completed`, and `cancelled`.
- Profile text fields are returned as empty strings instead of `null`.
- Offer pagination uses `page_size`, with a default of 6 and a maximum of 100.
- The `SECRET_KEY` is loaded from the `.env` file or generated for local development if no environment variable is provided.
- The `.env` file is excluded from version control.
- The SQLite database (`db.sqlite3`) and uploaded media files (`media/`) are not tracked by Git.

