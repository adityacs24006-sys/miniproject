# 🏨 Azure Palms Resort — Management System

A full-stack resort management system with:
- **Frontend**: Pure HTML/CSS/JS (no frameworks)
- **Backend**: Python + Flask REST API
- **Database**: PostgreSQL

---

## 📁 Project Structure

```
resort_management/
├── frontend/
│   └── index.html          ← Open this in your browser
├── backend/
│   ├── app.py              ← Flask API server
│   └── requirements.txt    ← Python dependencies
└── database/
    └── schema.sql          ← PostgreSQL schema + seed data
```

---

## 🚀 Setup Instructions

### 1. PostgreSQL Database

```bash
# Start PostgreSQL and run the schema
psql -U postgres -f database/schema.sql
```

### 2. Python Backend

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Configure DB credentials (edit app.py or set env vars):
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=resort_db
export DB_USER=postgres
export DB_PASSWORD=your_password

# Start the Flask server
python app.py
# → Runs on http://localhost:5000
```

### 3. Frontend

Open `frontend/index.html` directly in your browser, or serve it:

```bash
cd frontend
python -m http.server 8080
# → Open http://localhost:8080
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/dashboard | Dashboard stats |
| GET/POST | /api/guests | List / create guests |
| GET/PUT/DELETE | /api/guests/:id | Read / update / delete guest |
| GET/POST | /api/rooms | List / create rooms |
| GET/PUT/DELETE | /api/rooms/:id | Read / update / delete room |
| GET/POST | /api/bookings | List / create bookings |
| GET/PUT/DELETE | /api/bookings/:id | Read / update / delete booking |
| GET/POST | /api/staff | List / create staff |
| GET/PUT/DELETE | /api/staff/:id | Read / update / delete staff |

---

## ✨ Features

- **Dashboard**: Live stats (occupancy, revenue, active bookings, staff count)
- **Rooms**: Add/edit/delete rooms with type, floor, capacity, pricing, amenities, status
- **Guests**: Guest registry with ID verification (Aadhar/Passport/License)
- **Bookings**: Full booking lifecycle (confirmed → checked_in → checked_out → cancelled)
- **Staff**: Staff directory with departments, roles, salary tracking
- **Search**: Live search/filter on every table
- **Responsive**: Works on desktop and tablet
