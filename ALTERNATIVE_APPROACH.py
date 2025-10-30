"""
ALTERNATIVE APPROACH: Using UPDATE with WHERE Clause
======================================================

This file explains the alternative approach mentioned in the follow-up lecture
where instead of SELECT...FOR UPDATE, we use UPDATE directly with a WHERE condition.
"""


# ============================================================================
# APPROACH 1: SELECT...FOR UPDATE (Explicit Locking)
# ============================================================================

def book_with_select_for_update(cursor, seat_id, name):
    """
    ✅ RECOMMENDED APPROACH: Explicit Two-Phase Locking
    
    Advantages:
    - Full control over the transaction
    - Clear and predictable behavior
    - Can perform multiple operations after acquiring lock
    - Works consistently across databases
    
    Disadvantages:
    - Slightly more verbose (two SQL statements)
    - Need to understand lock management
    """
    # BEGIN TRANSACTION (Phase 1: Growing - Acquire locks)
    cursor.execute("BEGIN")
    
    # ACQUIRE EXCLUSIVE LOCK
    cursor.execute("""
        SELECT * FROM seats 
        WHERE id = %s AND isbooked = 0 
        FOR UPDATE
    """, (seat_id,))
    
    result = cursor.fetchone()
    
    if not result:
        cursor.execute("ROLLBACK")
        return {"error": "Seat already booked"}
    
    # Now we can safely update (we have the lock!)
    cursor.execute("""
        UPDATE seats 
        SET isbooked = 1, name = %s 
        WHERE id = %s
    """, (name, seat_id))
    
    # COMMIT (Phase 2: Shrinking - Release locks)
    cursor.execute("COMMIT")
    return {"success": True}


# ============================================================================
# APPROACH 2: Direct UPDATE (Implicit Locking)
# ============================================================================

def book_with_update_only(cursor, seat_id, name):
    """
    🤔 ALTERNATIVE APPROACH: Let the database handle locking implicitly
    
    Advantages:
    - More concise (one SQL statement)
    - Slightly more efficient (fewer queries)
    
    Disadvantages:
    - Less control over transaction flow
    - Behavior depends on database implementation
    - Harder to perform multiple operations
    - May not work the same on all databases
    
    WHY IT WORKS (in PostgreSQL):
    -----------------------------
    1. UPDATE acquires exclusive lock on matching rows
    2. Other transactions trying to update same row WAIT
    3. When first transaction commits, PostgreSQL re-evaluates
       the WHERE condition with the NEW committed values
    4. If condition no longer matches, UPDATE affects 0 rows
    
    This is PostgreSQL-specific behavior! Other databases may differ!
    """
    cursor.execute("BEGIN")
    
    # UPDATE with WHERE condition
    # This implicitly acquires exclusive lock on row!
    cursor.execute("""
        UPDATE seats 
        SET isbooked = 1, name = %s 
        WHERE id = %s AND isbooked = 0
    """, (name, seat_id))
    
    # Check how many rows were updated
    if cursor.rowcount == 0:
        cursor.execute("ROLLBACK")
        return {"error": "Seat already booked"}
    
    cursor.execute("COMMIT")
    return {"success": True}


# ============================================================================
# DETAILED EXPLANATION: How UPDATE Approach Works
# ============================================================================

"""
Timeline Example: Two users try to book seat 1 simultaneously

Time  | Transaction A (Hussein)              | Transaction B (Rick)
------+--------------------------------------+-------------------------------------
T1    | BEGIN                                | BEGIN
      |                                      |
T2    | UPDATE seats                         |
      | SET isbooked = 1, name = 'Hussein'   |
      | WHERE id = 1 AND isbooked = 0        |
      | → Checks: id=1 ✅, isbooked=0 ✅     |
      | → Acquires EXCLUSIVE LOCK on row 1   |
      | → Updates the row                    |
      |                                      |
T3    |                                      | UPDATE seats
      |                                      | SET isbooked = 1, name = 'Rick'
      |                                      | WHERE id = 1 AND isbooked = 0
      |                                      | → Tries to get lock on row 1
      |                                      | → 🔒 BLOCKED! (A has the lock)
      |                                      | → WAITING...
      |                                      |
T4    | COMMIT                               | (still waiting...)
      | → Releases lock 🔓                   |
      | → Row now: id=1, isbooked=1          |
      |                                      |
T5    |                                      | → Unblocked! ✅
      |                                      | → PostgreSQL re-evaluates WHERE clause
      |                                      | → Checks: id=1 ✅, isbooked=0 ❌
      |                                      | → WHERE condition FALSE!
      |                                      | → UPDATE affects 0 rows
      |                                      | → cursor.rowcount = 0
      |                                      |
T6    |                                      | ROLLBACK (seat already booked)

Result: Only Hussein got the seat! Rick's update failed! ✅
"""


# ============================================================================
# IMPORTANT: Database-Specific Behavior
# ============================================================================

"""
PostgreSQL Behavior:
--------------------
✅ RE-EVALUATES the WHERE condition after lock is released
✅ Uses READ COMMITTED isolation level by default
✅ Sees the committed changes from other transactions
✅ UPDATE affects 0 rows if condition no longer matches

This is WHY the UPDATE-only approach works in PostgreSQL!


MySQL Behavior:
---------------
⚠️  May behave differently depending on:
   - Storage engine (InnoDB vs MyISAM)
   - Isolation level
   - Version
   
Always test on your specific database!


SQL Server Behavior:
--------------------
⚠️  Different locking mechanisms
⚠️  May need READ_COMMITTED_SNAPSHOT or hints

Oracle Behavior:
----------------
✅ Similar to PostgreSQL (re-evaluates conditions)
✅ But has different MVCC implementation


Key Takeaway:
-------------
The UPDATE-only approach works, but its behavior is DATABASE-SPECIFIC.
For maximum portability and control, use SELECT...FOR UPDATE!
"""


# ============================================================================
# When to Use Each Approach
# ============================================================================

"""
Use SELECT...FOR UPDATE when:
------------------------------
✅ You need to perform multiple operations after checking
✅ You want explicit control over locking
✅ You need predictable behavior across databases
✅ You're learning database concepts (clearer semantics)
✅ You need to read values before updating


Use UPDATE-only when:
---------------------
✅ You're certain about your database's behavior
✅ You only need a single atomic operation
✅ You want slightly better performance
✅ You're using PostgreSQL and understand its semantics
❌ You're targeting multiple database systems


RECOMMENDATION:
---------------
Start with SELECT...FOR UPDATE!
- It's clearer
- It's more portable
- It teaches correct concepts
- You can always optimize later

As the instructor said:
"You really need to understand WHY it works, not just that it works!"
"""


# ============================================================================
# Code Comparison
# ============================================================================

def comparison_example():
    """
    Side-by-side comparison of both approaches
    """
    
    # Approach 1: SELECT FOR UPDATE (Explicit)
    # -----------------------------------------
    # PRO: Clear two-phase locking
    # PRO: Can do more operations after lock
    # PRO: Works predictably everywhere
    
    cursor.execute("BEGIN")
    cursor.execute("SELECT * FROM seats WHERE id = %s AND isbooked = 0 FOR UPDATE", (seat_id,))
    if cursor.rowcount > 0:
        # We have the lock! Can do multiple things:
        # - Check other tables
        # - Calculate prices
        # - Log the action
        cursor.execute("UPDATE seats SET isbooked = 1, name = %s WHERE id = %s", (name, seat_id))
        cursor.execute("COMMIT")
    else:
        cursor.execute("ROLLBACK")
    
    
    # Approach 2: UPDATE only (Implicit)
    # -----------------------------------
    # PRO: More concise
    # CON: Less control
    # CON: Database-dependent behavior
    
    cursor.execute("BEGIN")
    cursor.execute("UPDATE seats SET isbooked = 1, name = %s WHERE id = %s AND isbooked = 0", (name, seat_id))
    if cursor.rowcount > 0:
        cursor.execute("COMMIT")
    else:
        cursor.execute("ROLLBACK")


# ============================================================================
# Final Notes from the Instructor
# ============================================================================

"""
"This is all code written by humans... nothing is perfect."
- Understand the fundamentals
- Ask the right questions
- Don't take things at surface value
- Different databases have different implementations
- What works in one may not work in another

"When you understand why it works, you become unstoppable!"
"""
