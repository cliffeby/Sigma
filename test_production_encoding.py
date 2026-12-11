#!/usr/bin/env python3
"""
Test script for production encoding on rows 2-6.
Runs the scroll test and text display functions automatically.
"""

import RPi.GPIO as GPIO
import time
import sys

# Baseline from Rg_final.py Case B: CLK=23, DATA=22, STB=27 (low->high latches), OE=17 (HIGH = on)
CLK, DATA, STB, OE = 23, 22, 27, 17
A0, A1 = 5, 6
ROW_GPIOS = [5, 6, 13, 19]
ROW_J2_PINS = [1, 3, 5, 6]
ROW_PINS = ROW_GPIOS

GPIO.setmode(GPIO.BCM)
for p in [CLK, DATA, STB]:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)
GPIO.setup(OE, GPIO.OUT, initial=GPIO.LOW)
for p in ROW_PINS:
    GPIO.setup(p, GPIO.OUT, initial=GPIO.LOW)


def set_row(r):
    GPIO.output(13, GPIO.HIGH)
    GPIO.output(5, GPIO.HIGH if r & 1 else GPIO.LOW)
    GPIO.output(19, GPIO.HIGH if r & 2 else GPIO.LOW)
    GPIO.output(6, GPIO.HIGH if r & 4 else GPIO.LOW)


def send(bits):
    GPIO.output(STB, GPIO.LOW)
    for b in bits:
        GPIO.output(DATA, GPIO.HIGH if b else GPIO.LOW)
        GPIO.output(CLK, GPIO.HIGH)
        time.sleep(0.0001)
        GPIO.output(CLK, GPIO.LOW)
        time.sleep(0.0001)
    GPIO.output(STB, GPIO.HIGH)
    GPIO.output(OE, GPIO.HIGH)


def send_clean(bits):
    send([0] * 160 + list(bits))


def test_production_encoding():
    """Test production encoding on rows 2-6."""
    
    print("\n" + "="*70)
    print("PRODUCTION ENCODING TEST - Rows 2-6")
    print("="*70)
    print("Using verified encoding: Bits 1+3 → RED/YELLOW/GREEN zones")
    print("Testing rows 2, 3, 4, 5, 6 for consistency and smooth scrolling.")
    print("="*70)
    
    test_rows = [2, 3, 4, 5, 6]
    scroll_speed = 0.08
    num_scrolls = 24
    
    all_pass = True
    
    for row in test_rows:
        print(f"\n--- Testing Row {row} ---")
        set_row(row)
        
        # Bits 1+3: [0, 1, 0, 1] creates organized zones
        base_pattern = [0, 1, 0, 1]
        full_bits = base_pattern * 16
        
        print(f"Sending pattern (Bits 1+3): {base_pattern}")
        print("Expected: Panels 1-3 RED, Panel 4 YELLOW, Panels 5-8 GREEN")
        
        # Static display
        send_clean(full_bits)
        GPIO.output(OE, GPIO.HIGH)
        
        print(f"Display visible for 2 seconds (Row {row})...")
        time.sleep(2)
        GPIO.output(OE, GPIO.LOW)
        
        # Scrolling test
        print(f"Testing scroll on Row {row}...")
        for scroll_pos in range(num_scrolls):
            rotated = full_bits[scroll_pos % 64:] + full_bits[:scroll_pos % 64]
            send_clean(rotated)
            GPIO.output(OE, GPIO.HIGH)
            time.sleep(scroll_speed)
            GPIO.output(OE, GPIO.LOW)
        
        print(f"✓ Row {row} scroll test complete")
        time.sleep(0.3)
    
    print("\n" + "="*70)
    print("ENCODING TEST COMPLETE")
    print("="*70)
    print("If all rows 2-6 showed RED/YELLOW/GREEN zones and scrolled smoothly,")
    print("then production encoding is VALIDATED.")
    print("="*70)
    
    GPIO.output(OE, GPIO.LOW)


def test_text_display():
    """Test text scrolling on rows 2-6."""
    
    print("\n" + "="*70)
    print("TEXT DISPLAY TEST - Rows 2-6")
    print("="*70)
    print("Displaying scrolling letters using production encoding.")
    print("="*70)
    
    # Simple letter encoding
    letter_patterns = {
        'A': [0, 1, 0, 1, 1, 0, 1, 0],
        'B': [1, 1, 0, 1, 1, 1, 0, 1],
        'C': [0, 1, 1, 0, 1, 1, 0, 1],
        'D': [1, 1, 0, 1, 0, 1, 1, 1],
        ' ': [0, 0, 0, 0, 0, 0, 0, 0],
    }
    
    test_rows = [2, 3, 4, 5, 6]
    text = "ABC"
    scroll_speed = 0.12
    
    for row in test_rows:
        print(f"\n--- Displaying '{text}' on Row {row} ---")
        set_row(row)
        
        # Build text pattern
        text_bits = []
        for char in text:
            letter = letter_patterns.get(char, letter_patterns[' '])
            for bit in letter:
                if bit:
                    text_bits.extend([0, 1, 0, 1])  # Bits 1+3
                else:
                    text_bits.extend([0, 0, 0, 0])  # Blank
        
        # Pad to 64 bits
        text_bits = (text_bits * ((64 // len(text_bits)) + 1))[:64]
        
        print(f"Scrolling '{text}' on Row {row}...")
        
        # Scroll the text
        for scroll_pos in range(80):
            padded_bits = [0] * 64 + text_bits + [0] * 64
            window = padded_bits[scroll_pos:scroll_pos + 64]
            
            send_clean(window)
            GPIO.output(OE, GPIO.HIGH)
            time.sleep(scroll_speed)
            GPIO.output(OE, GPIO.LOW)
        
        print(f"✓ Text scroll complete on Row {row}")
        time.sleep(0.3)
    
    print("\n" + "="*70)
    print("TEXT DISPLAY TEST COMPLETE")
    print("="*70)
    print("If text scrolled smoothly across all rows 2-6,")
    print("production encoding successfully handles dynamic content.")
    print("="*70)
    
    GPIO.output(OE, GPIO.LOW)


if __name__ == "__main__":
    try:
        print("\nStarting Production Encoding Test Suite...")
        print("Test 1: Static pattern and scrolling on rows 2-6")
        test_production_encoding()
        
        print("\n" + "="*70)
        input("Press Enter to run Test 2 (text display)...")
        
        print("\nTest 2: Scrolling text on rows 2-6")
        test_text_display()
        
        print("\n" + "="*70)
        print("ALL TESTS COMPLETE")
        print("="*70)
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user.")
    except Exception as e:
        print(f"\n\nError during test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        GPIO.output(OE, GPIO.LOW)
        for p in [CLK, DATA, STB] + ROW_PINS:
            GPIO.output(p, GPIO.HIGH)
        GPIO.cleanup()
        print("GPIO cleaned up.")
