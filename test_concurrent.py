"""
Concurrent Booking Test Script
This simulates multiple users trying to book the same seat simultaneously
"""

import requests
import threading
import time


BASE_URL = "http://localhost:8080"


def book_seat(seat_id, name, delay=0):
    """
    Simulate a user booking a seat
    """
    if delay > 0:
        time.sleep(delay)
    
    print(f"🚀 {name} is attempting to book seat {seat_id}...")
    start_time = time.time()
    
    try:
        response = requests.put(f"{BASE_URL}/{seat_id}/{name}")
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            result = response.json()
            if 'error' in result:
                print(f"❌ {name} FAILED after {elapsed:.2f}s: {result['error']}")
            else:
                print(f"✅ {name} SUCCEEDED after {elapsed:.2f}s: Seat {seat_id} booked!")
        else:
            print(f"❌ {name} FAILED: HTTP {response.status_code}")
            
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"💥 {name} ERROR after {elapsed:.2f}s: {e}")


def reset_seats():
    """Reset all seats to available"""
    print("\n🔄 Resetting all seats...")
    try:
        response = requests.post(f"{BASE_URL}/reset")
        if response.status_code == 200:
            print("✅ All seats reset!\n")
        else:
            print(f"❌ Reset failed: HTTP {response.status_code}\n")
    except Exception as e:
        print(f"💥 Reset error: {e}\n")


def test_race_condition():
    """
    Test 1: Race Condition Test
    Multiple users try to book the same seat at the exact same time
    """
    print("\n" + "="*70)
    print("TEST 1: RACE CONDITION (Same Seat, Same Time)")
    print("="*70)
    print("Two users (Alice and Bob) try to book seat 5 simultaneously")
    print("Expected behavior:")
    print("  - WITH SELECT FOR UPDATE: One succeeds, one fails ✅")
    print("  - WITHOUT SELECT FOR UPDATE: Both might succeed (double booking) ❌")
    print("="*70 + "\n")
    
    reset_seats()
    time.sleep(1)
    
    # Create two threads that will execute simultaneously
    thread1 = threading.Thread(target=book_seat, args=(5, "Alice"))
    thread2 = threading.Thread(target=book_seat, args=(5, "Bob"))
    
    # Start both threads at the same time
    thread1.start()
    thread2.start()
    
    # Wait for both to complete
    thread1.join()
    thread2.join()
    
    print("\n" + "="*70)
    print("TEST 1 COMPLETE")
    print("="*70)


def test_sequential_booking():
    """
    Test 2: Sequential Booking
    Users book different seats one after another
    """
    print("\n" + "="*70)
    print("TEST 2: SEQUENTIAL BOOKING (Different Seats)")
    print("="*70)
    print("Three users book different seats sequentially")
    print("Expected behavior: All should succeed ✅")
    print("="*70 + "\n")
    
    reset_seats()
    time.sleep(1)
    
    book_seat(1, "Charlie")
    time.sleep(0.5)
    book_seat(2, "Diana")
    time.sleep(0.5)
    book_seat(3, "Eve")
    
    print("\n" + "="*70)
    print("TEST 2 COMPLETE")
    print("="*70)


def test_already_booked():
    """
    Test 3: Try to book already booked seat
    """
    print("\n" + "="*70)
    print("TEST 3: ALREADY BOOKED SEAT")
    print("="*70)
    print("Frank books seat 7, then Grace tries to book the same seat")
    print("Expected behavior: Frank succeeds, Grace fails ✅")
    print("="*70 + "\n")
    
    reset_seats()
    time.sleep(1)
    
    book_seat(7, "Frank")
    time.sleep(1)  # Wait for first booking to complete
    book_seat(7, "Grace")
    
    print("\n" + "="*70)
    print("TEST 3 COMPLETE")
    print("="*70)


def test_high_concurrency():
    """
    Test 4: High Concurrency
    Many users try to book the same seat
    """
    print("\n" + "="*70)
    print("TEST 4: HIGH CONCURRENCY (10 users, 1 seat)")
    print("="*70)
    print("10 users try to book seat 10 at the same time")
    print("Expected behavior: Only 1 succeeds, others fail ✅")
    print("="*70 + "\n")
    
    reset_seats()
    time.sleep(1)
    
    users = ["User1", "User2", "User3", "User4", "User5", 
             "User6", "User7", "User8", "User9", "User10"]
    
    threads = []
    for user in users:
        thread = threading.Thread(target=book_seat, args=(10, user))
        threads.append(thread)
    
    # Start all threads simultaneously
    for thread in threads:
        thread.start()
    
    # Wait for all to complete
    for thread in threads:
        thread.join()
    
    print("\n" + "="*70)
    print("TEST 4 COMPLETE")
    print("="*70)


def test_different_seats_concurrent():
    """
    Test 5: Concurrent booking of different seats
    """
    print("\n" + "="*70)
    print("TEST 5: CONCURRENT DIFFERENT SEATS")
    print("="*70)
    print("5 users book 5 different seats at the same time")
    print("Expected behavior: All should succeed ✅")
    print("="*70 + "\n")
    
    reset_seats()
    time.sleep(1)
    
    bookings = [
        (11, "Helen"),
        (12, "Ivan"),
        (13, "Julia"),
        (14, "Kevin"),
        (15, "Laura")
    ]
    
    threads = []
    for seat_id, name in bookings:
        thread = threading.Thread(target=book_seat, args=(seat_id, name))
        threads.append(thread)
    
    # Start all threads simultaneously
    for thread in threads:
        thread.start()
    
    # Wait for all to complete
    for thread in threads:
        thread.join()
    
    print("\n" + "="*70)
    print("TEST 5 COMPLETE")
    print("="*70)


def main():
    print("\n" + "="*70)
    print("🎬 CONCURRENT BOOKING TEST SUITE")
    print("="*70)
    print("\nMake sure the Flask server is running on http://localhost:8080")
    print("\nToggle USE_SELECT_FOR_UPDATE in app.py to see different behaviors:")
    print("  - True (with lock): Prevents double booking ✅")
    print("  - False (no lock): May cause double booking ❌")
    print("\nPress Enter to start tests...")
    print("="*70)
    
    input()
    
    try:
        # Run all tests
        test_race_condition()
        time.sleep(2)
        
        test_sequential_booking()
        time.sleep(2)
        
        test_already_booked()
        time.sleep(2)
        
        test_high_concurrency()
        time.sleep(2)
        
        test_different_seats_concurrent()
        
        print("\n" + "="*70)
        print("✅ ALL TESTS COMPLETE!")
        print("="*70)
        print("\nCheck the console output to see:")
        print("  - Which bookings succeeded/failed")
        print("  - How long each request took")
        print("  - Race condition behavior (with/without locks)")
        print("\nRefresh your browser to see the final seat status!")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n💥 Test suite error: {e}")
        print("Make sure the server is running on http://localhost:8080\n")


if __name__ == '__main__':
    main()
