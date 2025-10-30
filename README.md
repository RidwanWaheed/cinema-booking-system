# Cinema Booking System - Race Condition Prevention

A practical implementation demonstrating database locking mechanisms to prevent race conditions in concurrent booking systems.

## Overview

This project implements a cinema seat booking system that demonstrates how to prevent double bookings using database-level locking mechanisms. It showcases the SELECT...FOR UPDATE pattern and two-phase locking protocol.

## Learning Objectives

- Understand race conditions in concurrent database operations
- Implement exclusive locks using SELECT...FOR UPDATE
- Apply two-phase locking protocol in transactions
- Handle concurrent database operations safely
- Test multi-user scenarios programmatically

## Architecture

The application follows a three-tier architecture:

```
Frontend (HTML/JavaScript)
    ↓
Backend (Python Flask)
    ↓
Database (PostgreSQL)
```

## Prerequisites

- Python 3.7 or higher
- PostgreSQL 12 or higher
- pip package manager

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Database

Edit database credentials in `setup_db.py` and `app.py`:

```python
DB_HOST = 'localhost'
DB_PORT = 5432
DB_USER = 'postgres'
DB_PASSWORD = 'your_password'
DB_NAME = 'booking_db'
```

### 3. Initialize Database

```bash
python setup_db.py
```

This creates the database, tables, and inserts sample data.

### 4. Start Application

```bash
python app.py
```

Access the application at `http://localhost:8080`

## Database Schema

```sql
CREATE TABLE seats (
    id INTEGER PRIMARY KEY,
    isbooked INTEGER DEFAULT 0,
    name VARCHAR(100)
);
```

## Core Concepts

### Race Condition Problem

When multiple users attempt to book the same resource simultaneously without synchronization:

1. User A checks seat availability - available
2. User B checks seat availability - available
3. User A books the seat
4. User B books the seat
5. Result: Double booking (data inconsistency)

### Solution: SELECT FOR UPDATE

The SELECT...FOR UPDATE statement acquires an exclusive lock on selected rows:

```sql
BEGIN;
SELECT * FROM seats WHERE id = 1 AND isbooked = 0 FOR UPDATE;
-- Exclusive lock acquired - other transactions must wait
UPDATE seats SET isbooked = 1, name = 'John' WHERE id = 1;
COMMIT;
-- Lock released
```

### Two-Phase Locking Protocol

**Phase 1 (Growing):** Acquire all necessary locks  
**Phase 2 (Shrinking):** Release locks after commit/rollback

Critical rule: Once a transaction releases any lock, it cannot acquire new locks.

## Testing

### Manual Testing

1. Open application in two browser tabs
2. Attempt to book the same seat simultaneously
3. Verify only one booking succeeds

### Automated Testing

```bash
python test_concurrent.py
```

Simulates multiple concurrent users attempting to book seats.

### Toggle Race Condition Demonstration

Modify `app.py` to demonstrate the bug:

```python
USE_SELECT_FOR_UPDATE = False  # Shows race condition
USE_SELECT_FOR_UPDATE = True   # Prevents race condition
```

## API Endpoints

- `GET /` - Serve HTML interface
- `GET /seats` - Retrieve all seats (JSON)
- `PUT /:id/:name` - Book a seat
- `POST /reset` - Reset all seats to available

## Implementation Details

### Backend Transaction Handling

Each booking request:

1. Begins transaction
2. Acquires exclusive lock (SELECT FOR UPDATE)
3. Verifies seat availability
4. Updates seat if available
5. Commits or rolls back transaction

### Frontend Features

- Visual seat layout
- Real-time booking status
- Interactive booking functionality
- Educational content about database concepts

## Troubleshooting

### PostgreSQL Not Running

```bash
# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql
```

### Authentication Error

Update database credentials in `setup_db.py` and `app.py` to match your PostgreSQL configuration.

### Port Conflict

Change port in `app.py`:

```python
app.run(host='0.0.0.0', port=8081, debug=True)
```

## Project Structure

```
├── index.html              # Frontend interface
├── app.py                  # Flask backend server
├── setup_db.py            # Database initialization
├── test_concurrent.py     # Concurrent testing suite
├── requirements.txt       # Python dependencies
└── README.md             # Documentation
```

## Key Implementation

The critical locking mechanism in `app.py`:

```python
cursor.execute("BEGIN")

# Acquire exclusive lock
cursor.execute(
    "SELECT * FROM seats WHERE id = %s AND isbooked = 0 FOR UPDATE",
    (seat_id,)
)

result = cursor.fetchone()
if not result:
    cursor.execute("ROLLBACK")
    return {"error": "Seat already booked"}

# Safe to update - lock prevents concurrent modification
cursor.execute(
    "UPDATE seats SET isbooked = 1, name = %s WHERE id = %s",
    (name, seat_id)
)

cursor.execute("COMMIT")  # Lock released here
```

## Educational Value

Demonstrates:
- Transaction isolation and ACID properties
- Row-level locking mechanisms
- Pessimistic concurrency control
- Database consistency guarantees
- Error handling in concurrent systems

## References

- PostgreSQL Row-Level Locks: https://www.postgresql.org/docs/current/explicit-locking.html
- Two-Phase Locking Protocol
- Database Transaction Processing
- ACID Properties and Isolation Levels

## License

MIT License
