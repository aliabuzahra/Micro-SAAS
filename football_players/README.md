# Football Players Micro SaaS Platform

A production-ready Micro SaaS platform for amateur football players and venues, focused on match organization, player completion, and ratings. This platform is offered strictly as technical services (no bookings, no payments).

## 🏗️ Architecture

- **Backend**: FastAPI (Python)
- **Frontend**: Next.js (React + TypeScript)
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Auth**: JWT (email + OTP stub)
- **Notifications**: Stub interface (future WhatsApp/SMS)

## 📋 Features

### Players

- Register / login with JWT authentication
- Profile with name, city, average rating, and matches played
- View matches needing players
- Join / leave matches
- Rate players after match completion (1-5 stars)

### Matches

- Create matches with city, venue (optional), location (lat/long), date & time, and required players
- Auto-close when full
- Status: OPEN, FULL, COMPLETED
- Match creator can mark match as completed

### Ratings

- Rating allowed only if:
  - Both players joined the same match
  - Match status = COMPLETED
  - 1–5 stars
  - No comments (MVP)
  - Prevents duplicate ratings
  - Auto-calculates player average rating

### Venues

- Venue profile with name, city, and location
- Venue dashboard with:
  - Number of matches
  - Players traffic
  - Peak times
- Venue does not accept bookings (tech-only)

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL 12+

### Backend Setup

1. Navigate to backend directory:

```bash
cd backend
```

2. Create virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create `.env` file from `.env.example`:

```bash
cp .env.example .env
```

5. Update `.env` with your database credentials:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/football_players
SECRET_KEY=your-secret-key-change-in-production
FRONTEND_URL=http://localhost:3000
```

6. Create database:

```bash
createdb football_players
```

7. Run migrations:

```bash
alembic upgrade head
```

8. Seed database (optional):

```bash
python seed_data.py
```

9. Start the server:

```bash
uvicorn app.main:app --reload
```

Backend will run on `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:

```bash
cd frontend
```

2. Install dependencies:

```bash
npm install
```

3. Create `.env.local` file:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. Start the development server:

```bash
npm run dev
```

Frontend will run on `http://localhost:3000`

## 📁 Project Structure

```
football_players/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       │   ├── auth.py
│   │   │       │   ├── matches.py
│   │   │       │   ├── ratings.py
│   │   │       │   ├── venues.py
│   │   │       │   └── users.py
│   │   │       └── api.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   └── security.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── venue.py
│   │   │   ├── match.py
│   │   │   └── rating.py
│   │   ├── schemas/
│   │   │   ├── user.py
│   │   │   ├── auth.py
│   │   │   ├── match.py
│   │   │   ├── rating.py
│   │   │   └── venue.py
│   │   └── main.py
│   ├── alembic/
│   ├── requirements.txt
│   ├── seed_data.py
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── matches/
│   │   ├── users/
│   │   ├── venues/
│   │   ├── login/
│   │   ├── register/
│   │   └── layout.tsx
│   ├── components/
│   ├── contexts/
│   ├── lib/
│   ├── package.json
│   └── .env.example
└── README.md
```

## 🔌 API Endpoints

### Auth

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user

### Matches

- `POST /api/v1/matches` - Create match
- `GET /api/v1/matches?city=` - List matches (optional city filter)
- `GET /api/v1/matches/{id}` - Get match details
- `POST /api/v1/matches/{id}/join` - Join match
- `POST /api/v1/matches/{id}/complete` - Complete match (creator only)

### Ratings

- `POST /api/v1/ratings` - Create rating
- `GET /api/v1/ratings/users/{id}` - Get user ratings

### Venues

- `POST /api/v1/venues` - Create venue
- `GET /api/v1/venues/{id}` - Get venue
- `GET /api/v1/venues/{id}/stats` - Get venue statistics

### Users

- `GET /api/v1/users/me` - Get current user profile
- `GET /api/v1/users/{id}` - Get user profile

## 🧪 Testing

### Backend Tests

Run the comprehensive test suite:

```bash
cd backend
pytest
```

- **Coverage**: 97.32% (enforced minimum: 80%)
- **Tests**: 74 tests covering all endpoints and business logic
- **Reports**: HTML coverage report in `htmlcov/index.html`

See `backend/TESTING.md` and `backend/COVERAGE.md` for details.

### Frontend Tests

```bash
cd frontend
npm test          # Component tests
npm run test:e2e  # E2E tests with Playwright
```

See `frontend/TESTING.md` for details.

### Backend API Documentation

Once the backend is running, visit:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Test Credentials (from seed data)

For MVP, use OTP: `123456`

Users created by seed script:

- Email: `player1@example.com` to `player10@example.com`
- Password: `password123`

## 🔒 Security Notes

- JWT tokens are stored in HTTP-only cookies (frontend uses js-cookie for MVP)
- Passwords are hashed using bcrypt
- OTP is stubbed for MVP (accepts any 6-digit code)
- CORS is configured for frontend URL

## 🚫 Explicitly NOT Included

- Payments
- Booking systems
- Chat
- Ads
- Admin super panels

## 📝 Business Rules

1. One user = one rating per player per match
2. Creator can mark match as completed
3. Ratings update avg_rating asynchronously
4. No deletion of ratings
5. Match auto-closes when full (status changes to FULL)
6. Ratings only allowed for COMPLETED matches where both users participated

## 🛠️ Development

### Running Migrations

```bash
cd backend
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

### Adding Seed Data

Edit `backend/seed_data.py` and run:

```bash
python seed_data.py
```

## 📦 Deployment

### Backend

1. Set production environment variables
2. Use production-grade WSGI server (e.g., Gunicorn)
3. Configure PostgreSQL connection pool
4. Set up proper CORS origins

### Frontend

1. Build for production:

```bash
npm run build
```

2. Start production server:

```bash
npm start
```

3. Configure environment variables for production API URL

## 📄 License

This is a Micro SaaS MVP platform built for technical services.

## 🎯 Goal

Deliver a lean, scalable Micro SaaS MVP that can be launched within 14 days and sold as a technical service to players and sports venues.
