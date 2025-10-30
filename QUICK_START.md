# Quick Start Guide

Get the cinema booking system running quickly.

## Prerequisites

- Python 3.7+
- PostgreSQL 12+
- pip package manager

## Installation

### Step 1: Install Dependencies

```bash
pip install Flask psycopg2-binary requests
```

Or use the requirements file:
```bash
pip install -r requirements.txt
```

### Step 2: Configure Database

Update database credentials in `setup_db.py` and `app.py`:

```python
DB_HOST = 'localhost'
DB_PORT = 5432
DB_USER = 'postgres'
DB_PASSWORD = 'your_password'
DB_NAME = 'booking_db'
```

### Step 3: Initialize Database

```bash
python setup_db.py
```

This creates the database, tables, and inserts 15 sample seats.

### Step 4: Start Application

```bash
python app.py
```

### Step 5: Access Interface

Navigate to: `http://localhost:8080`

## Testing Race Conditions

### Demonstrate the Problem

1. Edit `app.py` line 28:
```python
USE_SELECT_FOR_UPDATE = False
```

2. Uncomment line 94 to add delay:
```python
import time
time.sleep(2)
```

3. Restart server

4. Open two browser tabs

5. Click the same seat in both tabs

6. Enter different names

**Result:** Both bookings succeed (double booking occurs)

### Demonstrate the Solution

1. Edit `app.py` line 28:
```python
USE_SELECT_FOR_UPDATE = True
```

2. Restart server

3. Repeat the test

**Result:** Only one booking succeeds

## Automated Testing

Run concurrent test suite:

```bash
python test_concurrent.py
```

This simulates 10 users booking the same seat simultaneously.

## Understanding the Fix

### Without Locking (Bug)

```sql
SELECT * FROM seats WHERE id = 1 AND isbooked = 0;
-- Other transactions can check here too
UPDATE seats SET isbooked = 1 WHERE id = 1;
```

Multiple users see the seat as available and proceed to book.

### With Locking (Fix)

```sql
SELECT * FROM seats WHERE id = 1 AND isbooked = 0 FOR UPDATE;
-- Exclusive lock acquired - others must wait
UPDATE seats SET isbooked = 1 WHERE id = 1;
```

First user acquires lock. Second user waits until first transaction completes.

## Troubleshooting

### PostgreSQL Connection Error

Ensure PostgreSQL is running:

```bash
# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql
```

### Authentication Failed

Update credentials in both `setup_db.py` and `app.py`

### Module Not Found

Install required packages:

```bash
pip install Flask psycopg2-binary
```

### Port Already in Use

Change port in `app.py`:

```python
app.run(host='0.0.0.0', port=8081, debug=True)
```

## Project Files

| File | Purpose |
|------|---------|
| `app.py` | Flask backend server |
| `setup_db.py` | Database initialization |
| `index.html` | Frontend interface |
| `test_concurrent.py` | Automated tests |
| `requirements.txt` | Dependencies |
| `README.md` | Full documentation |

## Key Concepts

**Race Condition:** Multiple users accessing the same resource simultaneously without synchronization

**SELECT FOR UPDATE:** Acquires exclusive lock on selected database rows

**Two-Phase Locking:** Acquire locks (growing phase), then release locks (shrinking phase)

**Transaction:** Series of database operations treated as a single unit

## Quick Commands

```bash
# Setup
python setup_db.py

# Run server
python app.py

# Run tests
python test_concurrent.py

# Access application
http://localhost:8080
```

## Next Steps

1. Review `README.md` for detailed explanations
2. Examine locking implementation in `app.py`
3. Run automated tests
4. Experiment with toggling `USE_SELECT_FOR_UPDATE`

## Support

For detailed information, refer to `README.md`
