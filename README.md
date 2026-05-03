# Flight Booking Management System
### Industry-Standard Microservices Architecture | Python FastAPI + PostgreSQL

Inspired by how **Booking.com**, **Cleartrip**, **MakeMyTrip**, **Expedia**, and **Skyscanner** design their flight booking backends — a production-grade, cloud-native platform built as independent microservices.

---

## How Real Flight Booking Platforms Work (Industry Architecture)

### The Global Distribution System (GDS) Model
Real platforms (Booking.com, Cleartrip) integrate with **GDS providers** (Amadeus, Sabre, Travelport) via APIs to pull live flight inventory. This system simulates the same flow internally.

```
User (Browser/App)
       │
       ▼
┌─────────────────────────────────────────────────────────────────┐
│                     API GATEWAY  :8000                          │
│  • JWT validation           • Rate limiting                     │
│  • Request routing          • CORS headers                      │
│  • Auth header injection    • Circuit breaking                  │
└──────────┬──────────────┬───────────┬──────────────┬───────────┘
           │              │           │              │
    ┌──────▼──────┐ ┌─────▼─────┐ ┌──▼──────┐ ┌────▼────────┐
    │ auth-service│ │  search   │ │booking  │ │  payment    │
    │   :8001     │ │ service   │ │service  │ │  service    │
    │             │ │  :8003    │ │ :8004   │ │   :8005     │
    └─────────────┘ └─────┬─────┘ └──┬──────┘ └────┬────────┘
                          │          │              │
                    ┌─────▼──────────▼──────────────▼────────┐
                    │         flight-service :8002            │
                    │  Airlines │ Airports │ Flights │ Seats  │
                    └────────────────────────────────────────┘
                                        │
                           ┌────────────▼────────────┐
                           │  notification-service    │
                           │         :8006            │
                           └──────────────────────────┘
```

---

## Complete Booking Flow (Step-by-Step)

This mirrors exactly how Cleartrip / Booking.com process a flight booking:

```
STEP 1 — SEARCH
══════════════
 User → GET /api/search/flights?origin=DEL&destination=BOM&departure_date=2024-12-01
                                &cabin_class=ECONOMY&adults=2
  │
  ├─ API Gateway validates JWT (open endpoint, skip auth)
  ├─ Routes to search-service
  ├─ search-service calls flight-service /api/flights/search
  ├─ Applies business logic:
  │    • Filter by available seats >= requested passengers
  │    • Map cabin class → price field
  │    • Calculate total price (price × passengers)
  │    • Sort by price / duration / departure
  └─ Returns ranked list of available flights

STEP 2 — SELECT FLIGHT & VIEW SEATS
════════════════════════════════════
 User → GET /api/flights/{flight_id}/seats
  │
  └─ Returns seat map: window/aisle/middle, AVAILABLE/RESERVED/BOOKED status

STEP 3 — CREATE BOOKING
═══════════════════════
 User → POST /api/bookings
        {
          "flight_id": 42,
          "cabin_class": "ECONOMY",
          "passengers": [
            { "title": "Mr", "first_name": "John", "last_name": "Doe",
              "date_of_birth": "1990-01-15", "passport_number": "A1234567",
              "nationality": "IN", "seat_number": "12A" },
            { ... passenger 2 ... }
          ],
          "contact_email": "john@example.com",
          "contact_phone": "+91-9876543210"
        }
  │
  ├─ Booking service generates unique PNR (e.g. FBMS-A1B2C3)
  ├─ Calls flight-service to validate seats are still AVAILABLE
  ├─ Creates booking with status = PENDING
  ├─ Returns booking_id + PNR + payment_deadline (15 mins)
  └─ Seats are temporarily RESERVED

STEP 4 — PAYMENT
════════════════
 User → POST /api/payments
        {
          "booking_id": 101,
          "amount": 12500.00,
          "currency": "INR",
          "payment_method": "CARD",
          "card_number": "4111111111111111",
          "card_expiry": "12/26",
          "card_cvv": "123"
        }
  │
  ├─ payment-service validates amount matches booking total
  ├─ Calls payment gateway (Stripe/Razorpay in real systems)
  ├─ On SUCCESS:
  │    • Sets payment status = COMPLETED
  │    • Calls booking-service → status CONFIRMED
  │    • Calls flight-service → seat status = BOOKED
  │    • Calls notification-service → send confirmation email
  └─ On FAILURE:
       • Sets payment status = FAILED
       • Calls booking-service → status PAYMENT_FAILED
       • Calls flight-service → seat status = AVAILABLE (release)

STEP 5 — CONFIRMATION
══════════════════════
 Notification Service sends email:
  • Booking reference (PNR): FBMS-A1B2C3
  • Flight details (flight number, times, airports)
  • Passenger names + seat numbers
  • E-ticket PDF link

STEP 6 — MANAGE BOOKING
════════════════════════
 User → GET  /api/bookings/my-bookings          (list all bookings)
 User → GET  /api/bookings/{booking_id}         (booking detail)
 User → POST /api/bookings/{booking_id}/cancel  (cancel booking)
  │
  ├─ Booking status → CANCELLED
  ├─ payment-service processes refund based on cancellation policy
  └─ notification-service sends cancellation email
```

---

## Services

| Service | Port | DB | Responsibility |
|---|---|---|---|
| **api-gateway** | 8000 | — | JWT auth, reverse proxy, CORS |
| **auth-service** | 8001 | auth_db (5441) | Register, login, user profiles |
| **flight-service** | 8002 | flight_db (5442) | Airlines, airports, routes, flights, seats |
| **search-service** | 8003 | — | Flight search, pricing, sorting (stateless) |
| **booking-service** | 8004 | booking_db (5443) | PNR, passengers, booking lifecycle |
| **payment-service** | 8005 | payment_db (5444) | Payment processing, refunds |
| **notification-service** | 8006 | notification_db (5445) | Email/SMS/in-app notifications |

---

## Folder Structure

```
FLIGHT-BOOKING-MS/
├── docker-compose.yml
├── .env
├── README.md
│
├── api-gateway/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py          # Reverse proxy + JWT check
│       ├── config.py
│       └── auth.py          # Token verification
│
├── auth-service/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── database.py
│       ├── dependencies.py
│       ├── models/
│       │   └── user.py      # User, UserRole enum
│       ├── schemas/
│       │   ├── auth.py      # RegisterRequest, LoginRequest, TokenResponse
│       │   └── user.py      # UserResponse, UserUpdate
│       ├── repositories/
│       │   └── user_repository.py
│       ├── services/
│       │   ├── auth_service.py   # BCrypt, JWT generation
│       │   └── user_service.py
│       ├── routers/
│       │   ├── auth.py      # /api/auth/register, /api/auth/login
│       │   └── users.py     # /api/users/me, /api/users/{id}
│       └── exceptions/
│           └── handlers.py
│
├── flight-service/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── database.py
│       ├── dependencies.py
│       ├── models/
│       │   ├── airline.py
│       │   ├── airport.py
│       │   ├── route.py
│       │   ├── aircraft.py
│       │   ├── flight.py        # FlightStatus, CabinClass enums
│       │   └── flight_seat.py   # SeatStatus enum
│       ├── schemas/
│       │   ├── common.py        # ApiResponse<T>, PagedResponse<T>
│       │   ├── airline.py
│       │   ├── airport.py
│       │   ├── flight.py
│       │   └── flight_seat.py
│       ├── repositories/
│       │   ├── airline_repository.py
│       │   ├── airport_repository.py
│       │   ├── flight_repository.py
│       │   └── seat_repository.py
│       ├── services/
│       │   ├── airline_service.py
│       │   ├── airport_service.py
│       │   └── flight_service.py
│       └── routers/
│           ├── airlines.py    # /api/airlines
│           ├── airports.py    # /api/airports
│           └── flights.py     # /api/flights, /api/flights/search
│
├── search-service/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── schemas.py        # FlightSearchRequest, SearchResponse
│       ├── client.py         # httpx call to flight-service
│       ├── service.py        # Business logic: pricing, filtering, sorting
│       └── routers.py        # GET /api/search/flights
│
├── booking-service/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── database.py
│       ├── dependencies.py
│       ├── models/
│       │   ├── booking.py        # BookingStatus enum, Booking
│       │   ├── passenger.py      # Passenger, CabinClass
│       │   └── booking_history.py
│       ├── schemas/
│       │   ├── booking.py        # CreateBookingRequest, BookingResponse
│       │   └── passenger.py
│       ├── repositories/
│       │   └── booking_repository.py
│       ├── services/
│       │   └── booking_service.py  # PNR generation, seat validation, status FSM
│       ├── clients/
│       │   ├── flight_client.py    # httpx → flight-service
│       │   └── notification_client.py
│       └── routers/
│           └── bookings.py
│
├── payment-service/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── database.py
│       ├── dependencies.py
│       ├── models/
│       │   ├── payment.py    # PaymentStatus, PaymentMethod
│       │   └── refund.py
│       ├── schemas/
│       │   ├── payment.py    # ProcessPaymentRequest, PaymentResponse
│       │   └── refund.py
│       ├── repositories/
│       │   └── payment_repository.py
│       ├── services/
│       │   └── payment_service.py  # Gateway simulation, refund logic
│       ├── clients/
│       │   ├── booking_client.py
│       │   └── notification_client.py
│       └── routers/
│           └── payments.py
│
└── notification-service/
    ├── Dockerfile
    ├── requirements.txt
    └── app/
        ├── main.py
        ├── config.py
        ├── database.py
        ├── models/
        │   └── notification.py   # NotificationType, NotificationStatus
        ├── schemas/
        │   └── notification.py
        ├── repositories/
        │   └── notification_repository.py
        ├── services/
        │   └── notification_service.py  # Email sender (aiosmtplib)
        └── routers/
            └── notifications.py
```

---

## Database Schema

### auth_db
```sql
users (id, email, username, password_hash, first_name, last_name,
       phone, role, is_active, is_email_verified, created_at)
```

### flight_db
```sql
airlines    (id, iata_code, name, country, logo_url, is_active)
airports    (id, iata_code, name, city, country, timezone, latitude, longitude)
routes      (id, origin_airport_id, destination_airport_id, distance_km, duration_minutes)
aircraft    (id, airline_id, registration, model, total_seats, economy_seats, business_seats)
flights     (id, flight_number, airline_id, route_id, aircraft_id,
             departure_time, arrival_time, duration_minutes, status,
             economy_price, business_price, first_class_price,
             available_economy_seats, available_business_seats)
flight_seats(id, flight_id, seat_number, cabin_class, status,
             price, is_window, is_aisle, is_extra_legroom)
```

### booking_db
```sql
bookings         (id, pnr, user_id, flight_id, cabin_class, status,
                  total_amount, contact_email, contact_phone,
                  payment_deadline, created_at)
passengers       (id, booking_id, title, first_name, last_name,
                  date_of_birth, passport_number, nationality, seat_number)
booking_history  (id, booking_id, status, comment, created_at)
```

### payment_db
```sql
payments (id, booking_id, amount, currency, payment_method,
          status, transaction_id, gateway_response, created_at)
refunds  (id, payment_id, amount, reason, status, created_at)
```

### notification_db
```sql
notifications (id, user_id, booking_id, type, channel,
               recipient, subject, body, status, created_at)
```

---

## API Reference

### Base URL (via Gateway)
```
http://localhost:8000
```

### Authentication

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register` | ✗ | Register new user |
| POST | `/api/auth/login` | ✗ | Login → JWT token |
| GET | `/api/users/me` | ✓ | My profile |
| PUT | `/api/users/me` | ✓ | Update profile |

### Flight Search

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/search/flights` | ✗ | Search flights with filters |
| GET | `/api/flights/{id}` | ✗ | Flight detail |
| GET | `/api/flights/{id}/seats` | ✗ | Seat map |
| GET | `/api/airports/search?q=Delhi` | ✗ | Airport autocomplete |

**Search query params:**
```
?origin=DEL&destination=BOM&departure_date=2024-12-01
&cabin_class=ECONOMY&adults=2&children=0
&sort_by=price&sort_order=asc
```

### Bookings

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/bookings` | ✓ | Create booking |
| GET | `/api/bookings/my-bookings` | ✓ | My bookings |
| GET | `/api/bookings/{id}` | ✓ | Booking detail |
| GET | `/api/bookings/pnr/{pnr}` | ✓ | Lookup by PNR |
| POST | `/api/bookings/{id}/cancel` | ✓ | Cancel booking |
| PATCH | `/api/bookings/{id}/status` | Admin | Update status |

### Payments

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/payments` | ✓ | Process payment |
| GET | `/api/payments/{id}` | ✓ | Payment detail |
| GET | `/api/payments/booking/{booking_id}` | ✓ | Payment by booking |
| POST | `/api/payments/{id}/refund` | ✓ | Request refund |

### Admin — Airlines, Airports, Flights

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/airlines` | Admin | Create airline |
| POST | `/api/airports` | Admin | Create airport |
| POST | `/api/flights` | Admin | Create flight schedule |
| PUT | `/api/flights/{id}` | Admin | Update flight |
| PATCH | `/api/flights/{id}/seats/{num}` | Admin | Update seat status |

---

## Booking Status State Machine

```
         ┌──────────────────────────────────────────────┐
         │                BOOKING FSM                    │
         │                                               │
         │  PENDING ──► CONFIRMED ──► CHECKED_IN ──► COMPLETED
         │     │             │
         │     ▼             ▼
         │  PAYMENT    CANCELLED ──► (refund initiated)
         │   FAILED
         │     │
         │     ▼
         │  EXPIRED (payment window elapsed)
         └──────────────────────────────────────────────┘
```

| Transition | Trigger |
|---|---|
| PENDING → CONFIRMED | Successful payment |
| PENDING → PAYMENT_FAILED | Payment declined |
| PENDING → EXPIRED | 15-min payment window elapsed |
| CONFIRMED → CHECKED_IN | Web check-in |
| CONFIRMED → CANCELLED | User cancels (refund eligible) |
| CHECKED_IN → COMPLETED | Flight departed |

---

## Payment Flow Detail

```
POST /api/payments
     │
     ├─ Validate booking exists + status = PENDING
     ├─ Validate amount matches booking.total_amount
     ├─ Call payment gateway (Stripe/Razorpay):
     │    • Tokenize card (PCI-DSS compliant)
     │    • Charge customer
     │
     ├─ SUCCESS:
     │    • payment.status = COMPLETED
     │    • booking-service: PENDING → CONFIRMED
     │    • flight-service: seat.status = BOOKED
     │    • notification-service: BOOKING_CONFIRMATION email
     │
     └─ FAILURE:
          • payment.status = FAILED
          • booking-service: PENDING → PAYMENT_FAILED
          • flight-service: seat.status = AVAILABLE (release)
          • notification-service: PAYMENT_FAILED email
```

---

## Industry Patterns Used

| Pattern | Implementation |
|---|---|
| **Database per Service** | Each service owns its PostgreSQL database |
| **API Gateway** | Single entry point with JWT validation + header injection |
| **Strangler Fig** | Services can be replaced independently |
| **Saga (Orchestration)** | Booking → Payment → Inventory → Notification flow |
| **Repository Pattern** | Data access isolated from business logic |
| **Service Layer** | Business logic separate from HTTP concerns |
| **Idempotency** | PNR generation ensures unique booking references |
| **Circuit Breaker** | httpx timeout + exception handling on inter-service calls |
| **Health Checks** | `/health` endpoint on every service |
| **Stateless JWT** | No server-side session; role + user context in token |

---

## How Cleartrip / Booking.com Differ from This System

| Feature | This System | Cleartrip / Booking.com |
|---|---|---|
| Flight Data | Internal flight-service | GDS (Amadeus, Sabre) + airline direct APIs |
| Pricing | Static price fields | Dynamic pricing engine (demand, time, load factor) |
| Seat Maps | Simple AVAILABLE/BOOKED | Seatguru-style rich seat maps per aircraft model |
| Payments | Simulated gateway | Razorpay, Stripe, PayU, net banking, UPI |
| Search | Direct DB query | Elasticsearch / Lucene for speed |
| Caching | None | Redis for search results (5-min TTL) |
| Messaging | Direct HTTP | Kafka/RabbitMQ for async events |
| Notifications | Synchronous | Async worker queue (Celery + Redis) |
| Fare Classes | ECONOMY/BUSINESS/FIRST | SAVER, FLEXI, FULL-FLEXI, etc. per airline |
| Loyalty | Not implemented | Frequent flyer miles integration |

---

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local dev)

### Run with Docker Compose

```bash
cd C:\JAVA_MS_2027\FLIGHT-BOOKING-MS
docker-compose up --build
```

### Run a Single Service Locally

```bash
cd auth-service
python -m venv venv && venv\Scripts\activate     # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### Swagger UI (per service)

| Service | URL |
|---|---|
| API Gateway | http://localhost:8000/docs |
| Auth | http://localhost:8001/docs |
| Flights | http://localhost:8002/docs |
| Search | http://localhost:8003/docs |
| Booking | http://localhost:8004/docs |
| Payment | http://localhost:8005/docs |
| Notification | http://localhost:8006/docs |

---

## Sample API Calls

### 1. Register & Login
```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","username":"johndoe","password":"secret123","first_name":"John","last_name":"Doe"}'

# Login → get token
curl -X POST http://localhost:8000/api/auth/login \
  -d '{"email":"john@example.com","password":"secret123"}'
```

### 2. Search Flights
```bash
curl "http://localhost:8000/api/search/flights?origin=DEL&destination=BOM&departure_date=2024-12-15&cabin_class=ECONOMY&adults=1"
```

### 3. Create Booking
```bash
curl -X POST http://localhost:8000/api/bookings \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "flight_id": 1,
    "cabin_class": "ECONOMY",
    "passengers": [{"title":"Mr","first_name":"John","last_name":"Doe",
      "date_of_birth":"1990-01-01","passport_number":"A123456","nationality":"IN","seat_number":"12A"}],
    "contact_email": "john@example.com",
    "contact_phone": "+91-9876543210"
  }'
```

### 4. Pay
```bash
curl -X POST http://localhost:8000/api/payments \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"booking_id":1,"amount":5500.00,"currency":"INR","payment_method":"CARD"}'
```

---

## Environment Variables

| Variable | Default | Service |
|---|---|---|
| `JWT_SECRET` | flight-booking-secret-... | gateway, auth |
| `DATABASE_URL` | postgresql+asyncpg://... | all DB services |
| `FLIGHT_SERVICE_URL` | http://flight-service:8002 | search, booking |
| `BOOKING_SERVICE_URL` | http://booking-service:8004 | payment |
| `PAYMENT_SERVICE_URL` | http://payment-service:8005 | booking |
| `NOTIFICATION_SERVICE_URL` | http://notification-service:8006 | booking, payment |
| `SMTP_HOST` | smtp.gmail.com | notification |
| `SMTP_PORT` | 587 | notification |

---

*Built with FastAPI • SQLAlchemy 2.0 async • PostgreSQL • Docker*


### Everything is now complete. Here's a summary of what was just finished:

 

flight-service/app/config.py — added service_name, service_port, consul_host, consul_port
search-service/app/config.py — same, plus updated flight_service_url to Docker hostname
booking-service/app/config.py — same, plus Docker hostnames for all inter-service URLs
payment-service/app/config.py — same
notification-service/app/config.py — same
New files created:

.gitignore at project root
.dockerignore in all 7 service directories
Flight Booking MS is now 100% complete. The full stack includes:

7 FastAPI services (auth, flight, search, booking, payment, notification, api-gateway)
Consul for service discovery (UI at http://localhost:8500)
Prometheus for metrics scraping (http://localhost:9090)
Grafana for dashboards (http://localhost:3000, login admin/admin)
All services register/deregister with Consul on startup/shutdown
All services expose /metrics for Prometheus scraping
To start everything: docker compose up --build from C:\JAVA_MS_2027\FLIGHT-BOOKING-MS\