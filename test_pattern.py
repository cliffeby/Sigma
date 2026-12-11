#!/usr/bin/env python

SIMPLE_CHARS = {
    'H': (
        [0, 1, 0, 1,
         0, 0, 0, 0,
         0, 1, 0, 1,
         0, 1, 0, 1,
         0, 1, 0, 1,
         0, 0, 0, 0,
         0, 1, 0, 1,
         0, 0, 0, 0]
        * 2
    ),
}

h_pattern = SIMPLE_CHARS['H']
print(f"Type of SIMPLE_CHARS['H']: {type(h_pattern)}")
print(f"Length: {len(h_pattern)}")
print(f"Full pattern:\n{h_pattern}")

# Check if it matches the working pattern
working = [0, 1, 0, 1] * 16
print(f"\nMatches [0, 1, 0, 1] * 16? {h_pattern == working}")

# Count ones
ones_count = sum(h_pattern)
print(f"Number of 1s: {ones_count}")
print(f"Number of 0s: {len(h_pattern) - ones_count}")
