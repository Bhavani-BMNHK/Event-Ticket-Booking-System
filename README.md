# Event Ticket Booking System

A full-stack web application for managing events and booking tickets. Users can register, log in, browse events, book tickets and cancel bookings. Administrators can create, update and delete events and manage ticket availability.

## Technologies Used

### Backend
- Python 3.11
- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication
- Pytest

### Frontend
- React
- Vite
- JavaScript
- Tailwind CSS
- Axios
- React Router

## Features

### User
- User registration and login
- JWT-based authentication
- Browse upcoming events
- Search events
- Book event tickets
- View personal bookings
- Cancel bookings before the event starts

### Admin
- Create events
- Update event details
- Delete events
- Add additional seats
- Manage event availability

### Booking Management
- Validate ticket quantities
- Prevent bookings for past events
- Prevent bookings beyond available seats
- Calculate total booking price
- Restore seats after successful cancellation

## Project Structure

```text
Event-Ticket-Booking/
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   ├── tests/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   └── dependencies.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── index.html
│   └── package.json
├── prompts/
├── screenshots/
├── README.md
└── .gitignore
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Event-Ticket-Booking
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the frontend URL displayed in the terminal (normally http://localhost:5173).

### 4. Run Backend Tests

From the backend directory:

```bash
python -m pytest -v
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/auth/register | Register user |
| POST | /api/auth/login | User login |
| POST | /api/events/ | Create event (admin) |
| GET | /api/events/ | List upcoming events |
| GET | /api/events/search | Search events |
| PUT | /api/events/{id} | Update event (admin) |
| DELETE | /api/events/{id} | Delete event (admin) |
| POST | /api/events/{id}/book | Book tickets |
| POST | /api/events/{id}/add-seats | Add seats (admin) |
| GET | /api/bookings/me | View own bookings |
| POST | /api/bookings/{id}/cancel | Cancel booking |

## Testing

Backend automated tests:

- 47 tests passed
- 1 deprecation warning
- Frontend production build completed successfully

## Project Status

Core functionality implemented and tested locally.

## AI Assistance

AI assistance was used during development. Relevant AI interaction history and usage details are included in the `prompts` directory.

## Author

Bhavani