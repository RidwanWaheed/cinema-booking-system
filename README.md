# 🎬 Online Booking System - Double Booking Prevention

A practical demonstration of database locking mechanisms to prevent race conditions in concurrent booking systems.

## 📚 What You'll Learn

1. **Race Conditions**: See the double booking bug in action
2. **SELECT...FOR UPDATE**: Learn how to prevent race conditions with exclusive locks
3. **Two-Phase Locking**: Understand the acquiring and releasing of locks
4. **Transactions**: Master BEGIN/COMMIT/ROLLBACK in practice

---

## 🏗️ Architecture

```
┌─────────────┐
│   Browser   │  (HTML/JavaScript)
│  (Frontend) │
└──────┬──────┘
       │ HTTP Requests
       ▼
┌─────────────┐
│   Flask     │  (Python Backend)
│   Server    │
└──────┬──────┘
       │ SQL Queries
       ▼
┌─────────────┐
│ PostgreSQL  │  (Database)
│  Database   │
└─────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

1. **PostgreSQL** installed and running
2. **Python 3.7+** installed
3. Basic knowledge of databases

### Step 1: Install Dependencies

```bash
# Install Python packages
pip install -r requirements.txt
```

### Step 2: Configure Database

Edit `setup_db.py` and `app.py` if your PostgreSQL credentials are different:

```python
DB_HOST = 'localhost'
DB_PORT = 5432
DB_USER = 'postgres'
DB_PASSWORD = 'postgres'  # Change this!
```

### Step 3: Setup Database

```bash
python setup_db.py
```

This will:
- Create a database called `booking_db`
- Create a `seats` table
- Insert 15 sample seats (all available)

### Step 4: Run the Application

```bash
python app.py
```

### Step 5: Open Browser

Navigate to: **http://localhost:8080**

---

## 🧪 Testing the Race Condition

### Test 1: See the BUG (Race Condition)

1. **Edit `app.py`** and set:
   ```python
   USE_SELECT_FOR_UPDATE = False  # ❌ WRONG WAY
   ```

2. **Uncomment the sleep line** (around line 94):
   ```python
   import time
   time.sleep(2)  # Makes race condition more visible
   ```

3. **Restart the server**

4. **Open TWO browser tabs** side by side

5. **Simultaneously click the same seat** in both tabs
   - Enter different names (Alice, Bob)
   - Click OK quickly in both tabs

6. **What happens?** 💥
   - Both requests see the seat as available
   - Both proceed to book
   - Last one wins!
   - **DOUBLE BOOKING** occurs!

### Test 2: See the FIX (SELECT FOR UPDATE)

1. **Edit `app.py`** and set:
   ```python
   USE_SELECT_FOR_UPDATE = True  # ✅ RIGHT WAY
   ```

2. **Keep the sleep uncommented** for dramatic effect

3. **Restart the server**

4. **Open TWO browser tabs** again

5. **Simultaneously click the same seat** in both tabs

6. **What happens?** ✅
   - First request acquires EXCLUSIVE LOCK
   - Second request **WAITS** (you'll see the delay!)
   - First request commits and releases lock
   - Second request checks and sees seat is booked
   - Second request **FAILS** with error
   - **NO DOUBLE BOOKING!**

---

## 🔍 Understanding the Code

### The WRONG Way (Race Condition)

```python
# ❌ NO LOCK - Race condition possible!
cursor.execute("SELECT * FROM seats WHERE id = %s AND isbooked = 0", (seat_id,))
result = cursor.fetchone()

# Problem: Another transaction can check here too!
# Both see seat available → Both book it!

if result:
    cursor.execute("UPDATE seats SET isbooked = 1, name = %s WHERE id = %s", (name, seat_id))
```

**Timeline:**
```
Transaction A: SELECT (available) → sleep → UPDATE (success)
Transaction B: SELECT (available) → sleep → UPDATE (success)
Result: 💥 Both booked! Last writer wins!
```

### The RIGHT Way (SELECT FOR UPDATE)

```python
# ✅ EXCLUSIVE LOCK - Prevents race conditions!
cursor.execute("SELECT * FROM seats WHERE id = %s AND isbooked = 0 FOR UPDATE", (seat_id,))
result = cursor.fetchone()

# Lock acquired! No one else can read/write this row until we commit!

if result:
    cursor.execute("UPDATE seats SET isbooked = 1, name = %s WHERE id = %s", (name, seat_id))
cursor.execute("COMMIT")  # Lock released here!
```

**Timeline:**
```
Transaction A: SELECT FOR UPDATE 🔒 → UPDATE → COMMIT 🔓
Transaction B:           WAIT...        → SELECT (booked) → FAIL ❌
Result: ✅ Only A booked! B gets error!
```

---

## 🎯 Key Concepts

### 1. SELECT...FOR UPDATE

```sql
SELECT * FROM seats WHERE id = 1 FOR UPDATE;
```

**What it does:**
- Acquires an **EXCLUSIVE LOCK** on the selected rows
- Blocks other transactions from reading (with FOR UPDATE) or writing
- Lock is released when transaction commits or rolls back

### 2. Two-Phase Locking

**Phase 1: GROWING (Acquire Locks)** 📈
```python
cursor.execute("BEGIN")
cursor.execute("SELECT ... FOR UPDATE")  # 🔒 Lock acquired
# Can acquire more locks here if needed
```

**Phase 2: SHRINKING (Release Locks)** 📉
```python
cursor.execute("COMMIT")  # 🔓 All locks released
# Cannot acquire new locks after this!
```

### 3. Transaction Isolation

This example uses **READ COMMITTED** isolation level (PostgreSQL default):
- Can only read committed data from other transactions
- Provides protection against dirty reads
- Works well with SELECT FOR UPDATE

---

## 📊 Database Schema

```sql
CREATE TABLE seats (
    id INTEGER PRIMARY KEY,           -- Seat number
    isbooked INTEGER DEFAULT 0,       -- 0 = available, 1 = booked
    name VARCHAR(100)                 -- Name of person who booked
);
```

---

## 🎨 Frontend Explanation

The HTML page (`index.html`):

```javascript
// 1. Fetch all seats on page load
const res = await fetch("/seats");
const seats = await res.json();

// 2. Display seats in a grid
// Green = Available, Red = Booked

// 3. When seat clicked, prompt for name
const name = prompt("Enter your name");

// 4. Send PUT request to book the seat
const res = await fetch(`/${seat_id}/${name}`, {"method": "PUT"});

// 5. Show success or error message
if (result.error) 
    alert("FAILED! Already booked");
else
    alert("Booked successfully!");
```

---

## 🐛 Common Issues

### Issue 1: Connection Error
```
psycopg2.OperationalError: could not connect to server
```
**Solution:** Make sure PostgreSQL is running!
```bash
# On Mac
brew services start postgresql

# On Linux
sudo systemctl start postgresql

# On Windows
# Start via Services or PostgreSQL installation folder
```

### Issue 2: Authentication Failed
```
psycopg2.OperationalError: FATAL: password authentication failed
```
**Solution:** Update credentials in `app.py` and `setup_db.py`

### Issue 3: Database Already Exists
```
Database 'booking_db' already exists
```
**Solution:** This is normal! The script detects existing databases.

---

## 📝 Exercises for Practice

### Exercise 1: Add Seat Capacity
Modify the system to handle seat capacity (e.g., 2 people per seat)

### Exercise 2: Add Timeout
Implement a timeout for locks (PostgreSQL's `lock_timeout`)

### Exercise 3: Add Reservation Time
Store booking timestamp and auto-release after 10 minutes

### Exercise 4: Implement Optimistic Locking
Try the alternative approach using UPDATE with WHERE conditions

---

## 🔗 Related Concepts

- **Deadlocks**: When two transactions wait for each other
- **Isolation Levels**: READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, SERIALIZABLE
- **MVCC**: Multi-Version Concurrency Control in PostgreSQL
- **Optimistic vs Pessimistic Locking**

---

## 🎓 Learning Path

1. ✅ Understand the problem (double booking)
2. ✅ See it happen (USE_SELECT_FOR_UPDATE = False)
3. ✅ Learn the solution (SELECT FOR UPDATE)
4. ✅ Test it (USE_SELECT_FOR_UPDATE = True)
5. 📚 Read about isolation levels
6. 📚 Study deadlock prevention
7. 📚 Explore optimistic locking

---

## 📚 Further Reading

- PostgreSQL Documentation on Row-Level Locks
- Database Transaction Processing by Philip A. Bernstein
- "Two-Phase Locking" on Wikipedia
- ACID properties in depth

---

## 🤝 Contributing

This is a learning project! Feel free to:
- Add more features
- Improve the UI
- Add more test cases
- Share your learnings

---

## 📄 License

MIT License - Feel free to use for learning!

---

**Happy Learning! 🚀**

Remember: Understanding *why* something works is more important than just making it work!
