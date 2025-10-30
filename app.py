"""
Online Booking System - Double Booking Prevention Demo
This demonstrates both WRONG and RIGHT ways to handle concurrent bookings
"""

from flask import Flask, jsonify, request, send_file
import psycopg2
from psycopg2 import pool
import os

app = Flask(__name__)

# Database connection pool
# IMPORTANT: Update these credentials for your PostgreSQL database
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'user': 'postgres',
    'password': 'postgres',
    'database': 'booking_db'
}

# Create connection pool
connection_pool = psycopg2.pool.SimpleConnectionPool(
    1, 20,  # min and max connections
    **DB_CONFIG
)

# Toggle between WRONG (False) and RIGHT (True) implementation
USE_SELECT_FOR_UPDATE = True  # Change this to False to see the race condition!


@app.route('/')
def index():
    """Serve the HTML frontend"""
    return send_file('index.html')


@app.route('/seats', methods=['GET'])
def get_seats():
    """Get all seats from database"""
    conn = connection_pool.getconn()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, isbooked, name FROM seats ORDER BY id")
        
        seats = []
        for row in cursor.fetchall():
            seats.append({
                'id': row[0],
                'isbooked': bool(row[1]),
                'name': row[2]
            })
        
        cursor.close()
        return jsonify(seats)
    finally:
        connection_pool.putconn(conn)


@app.route('/<int:seat_id>/<name>', methods=['PUT'])
def book_seat(seat_id, name):
    """
    Book a seat - This implements BOTH wrong and right approaches
    Toggle USE_SELECT_FOR_UPDATE to switch between them
    """
    conn = connection_pool.getconn()
    cursor = None
    
    try:
        cursor = conn.cursor()
        
        # BEGIN TRANSACTION
        cursor.execute("BEGIN")
        print(f"\n{'='*60}")
        print(f"Transaction started for: {name} booking seat {seat_id}")
        print(f"Using SELECT FOR UPDATE: {USE_SELECT_FOR_UPDATE}")
        print(f"{'='*60}")
        
        if USE_SELECT_FOR_UPDATE:
            # ✅ RIGHT WAY: Use SELECT...FOR UPDATE (Two-Phase Locking)
            print("🔒 Acquiring EXCLUSIVE LOCK with SELECT...FOR UPDATE")
            sql = "SELECT * FROM seats WHERE id = %s AND isbooked = 0 FOR UPDATE"
        else:
            # ❌ WRONG WAY: Regular SELECT (No lock!)
            print("⚠️  WARNING: Using regular SELECT (no lock) - Race condition possible!")
            sql = "SELECT * FROM seats WHERE id = %s AND isbooked = 0"
        
        cursor.execute(sql, (seat_id,))
        result = cursor.fetchone()
        
        # Simulate some processing time to make race condition more visible
        # Uncomment this to test with debugger/multiple requests
        import time
        time.sleep(2)  # This makes the race condition more obvious!
        
        if not result:
            # Seat already booked or doesn't exist
            print(f"❌ Seat {seat_id} is already booked!")
            cursor.execute("ROLLBACK")
            cursor.close()
            return jsonify({'error': 'Seat already booked'}), 400
        
        print(f"✅ Seat {seat_id} is available, proceeding to book...")
        
        # Update the seat
        update_sql = "UPDATE seats SET isbooked = 1, name = %s WHERE id = %s"
        cursor.execute(update_sql, (name, seat_id))
        
        # COMMIT TRANSACTION
        cursor.execute("COMMIT")
        print(f"✅ Transaction committed - Seat {seat_id} booked for {name}")
        print(f"{'='*60}\n")
        
        cursor.close()
        return jsonify({'success': True, 'message': 'Seat booked successfully'})
        
    except Exception as e:
        print(f"💥 ERROR: {e}")
        if cursor:
            cursor.execute("ROLLBACK")
            cursor.close()
        return jsonify({'error': str(e)}), 500
    finally:
        connection_pool.putconn(conn)


@app.route('/reset', methods=['POST'])
def reset_seats():
    """Reset all seats to available (for testing)"""
    conn = connection_pool.getconn()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE seats SET isbooked = 0, name = NULL")
        conn.commit()
        cursor.close()
        return jsonify({'success': True, 'message': 'All seats reset'})
    finally:
        connection_pool.putconn(conn)


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🎬 ONLINE BOOKING SYSTEM - DOUBLE BOOKING PREVENTION DEMO")
    print("="*60)
    print(f"SELECT FOR UPDATE enabled: {USE_SELECT_FOR_UPDATE}")
    print("\nTo test race conditions:")
    print("1. Set USE_SELECT_FOR_UPDATE = False to see the BUG")
    print("2. Set USE_SELECT_FOR_UPDATE = True to see the FIX")
    print("3. Open multiple browser tabs to simulate concurrent users")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=8080, debug=True, threaded=True)
