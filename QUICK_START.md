# 🚀 QUICK START GUIDE

Get up and running in 5 minutes!

## Step 1: Install Requirements (30 seconds)

```bash
pip install Flask psycopg2-binary requests
```

## Step 2: Start PostgreSQL

Make sure PostgreSQL is running on your machine.

**Mac:**
```bash
brew services start postgresql
```

**Linux:**
```bash
sudo systemctl start postgresql
```

**Windows:**
- Start PostgreSQL from Services or pgAdmin

## Step 3: Setup Database (30 seconds)

```bash
python setup_db.py
```

If you get connection errors, edit the DB credentials in `setup_db.py`:
```python
DB_USER = 'postgres'
DB_PASSWORD = 'your_password_here'  # Change this!
```

## Step 4: Run the Application (10 seconds)

```bash
python app.py
```

## Step 5: Open Browser (10 seconds)

Go to: **http://localhost:8080**

You'll see a beautiful, modern interface with:
- 🎬 Cinema-themed design
- 📚 Toggle-able learning content
- 🟢 Green seats (available)
- 🔴 Red seats (booked)
- Smooth animations and effects!

---

## 🧪 Quick Test

### See the BUG (Double Booking):

1. Edit `app.py`:
   ```python
   USE_SELECT_FOR_UPDATE = False  # Line 28
   ```

2. Uncomment line 94:
   ```python
   import time
   time.sleep(2)
   ```

3. Restart: `python app.py`

4. Open **two browser tabs**

5. Click **same seat** in both tabs quickly

6. Enter different names

7. **Result:** Both succeed! 💥 DOUBLE BOOKING!

### See the FIX:

1. Edit `app.py`:
   ```python
   USE_SELECT_FOR_UPDATE = True  # Line 28
   ```

2. Restart: `python app.py`

3. Try the same test

4. **Result:** One succeeds, one fails! ✅ NO DOUBLE BOOKING!

---

## 🎯 Understanding the Fix

**Before (WRONG):**
```python
# Check if available
SELECT * FROM seats WHERE id = 1 AND isbooked = 0
# ⚠️ NO LOCK - Another user can check here too!

# Update if available
UPDATE seats SET isbooked = 1 WHERE id = 1
```

**After (RIGHT):**
```python
# Check AND lock in one step!
SELECT * FROM seats WHERE id = 1 AND isbooked = 0 FOR UPDATE
# 🔒 EXCLUSIVE LOCK - No one else can touch this row!

# Now safe to update
UPDATE seats SET isbooked = 1 WHERE id = 1
```

---

## 📁 Files Explained

| File | Purpose |
|------|---------|
| `app.py` | Flask web server |
| `setup_db.py` | Database setup script |
| `index.html` | Frontend UI |
| `test_concurrent.py` | Automated tests |
| `README.md` | Full documentation |
| `ALTERNATIVE_APPROACH.py` | Alternative solution explanation |

---

## 🔧 Troubleshooting

**"Connection refused"**
→ PostgreSQL not running, start it!

**"Authentication failed"**
→ Wrong password, update `app.py` and `setup_db.py`

**"Database does not exist"**
→ Run `python setup_db.py` first

**Can't import Flask**
→ Run `pip install Flask psycopg2-binary`

---

## 📚 Next Steps

1. ✅ Get it running
2. ✅ Test the race condition (USE_SELECT_FOR_UPDATE = False)
3. ✅ Test the fix (USE_SELECT_FOR_UPDATE = True)
4. 📖 Read `README.md` for detailed explanations
5. 📖 Study `ALTERNATIVE_APPROACH.py` for advanced concepts
6. 🧪 Run `python test_concurrent.py` for automated tests

---

## 💡 Key Takeaways

1. **Race conditions** happen when multiple users access the same data simultaneously
2. **SELECT...FOR UPDATE** acquires an exclusive lock
3. **Two-Phase Locking**: Acquire locks, then release locks (never mix!)
4. **Transactions** ensure atomicity (all-or-nothing)

---

## 🎓 Learning Tip

Don't just make it work - understand **WHY** it works!

Try changing things and see what breaks. That's how you learn!

---

**Questions?** Check the full `README.md` or review the lecture transcripts!
