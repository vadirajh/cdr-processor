#!/usr/bin/env python3
"""
Generate large CDR test files to see progress bar in action
"""
import random

def generate_basic_cdr(record_id):
    """Basic format: <id>,<bytes_used>"""
    bytes_used = random.randint(100, 50000)
    return f"{record_id},{bytes_used}"

def generate_extended_cdr(record_id):
    """Extended format: <id>,<dmcc>,<mnc>,<bytes_used>,<cellid>"""
    dmcc = random.choice(['a01', 'a02', 'a03', 'b04', 'c05'])
    mnc = random.randint(1000, 9999)
    bytes_used = random.randint(100, 50000)
    cellid = random.randint(100000, 999999)
    return f"{record_id},{dmcc},{mnc},{bytes_used},{cellid}"

def generate_hex_cdr(record_id):
    """Hex format: <id>,<24_char_hex_string>"""
    # Generate random hex values
    mnc = random.randint(100, 999)
    bytes_used = random.randint(1, 65535)
    cellid = random.randint(1000000, 99999999)
    
    # Generate random IP address
    ip_octets = [random.randint(0, 255) for _ in range(4)]
    
    # Format as hex (24 characters)
    hex_string = (
        f"{mnc:04x}"           # MNC (4 hex chars)
        f"{bytes_used:04x}"    # Bytes (4 hex chars)
        f"{cellid:08x}"        # Cell ID (8 hex chars)
        f"{ip_octets[0]:02x}{ip_octets[1]:02x}"
        f"{ip_octets[2]:02x}{ip_octets[3]:02x}"  # IP (8 hex chars)
    )
    
    return f"{record_id},{hex_string}"

def generate_cdr_file(filename, num_records=10000):
    """Generate a CDR file with mixed formats"""
    print(f"Generating {num_records:,} CDR records...")
    
    with open(filename, 'w') as f:
        for i in range(num_records):
            record_id = i + 1
            
            # Determine format based on last digit
            last_digit = record_id % 10
            
            if last_digit == 6:
                line = generate_hex_cdr(record_id)
            elif last_digit == 4:
                line = generate_extended_cdr(record_id)
            else:  # 0,1,2,3,5,7,8,9
                line = generate_basic_cdr(record_id)
            
            f.write(line + '\n')
            
            # Progress indicator
            if (i + 1) % 1000 == 0:
                print(f"  Generated {i + 1:,} records...")
    
    print(f"✅ Done! Created {filename} with {num_records:,} records")
    print(f"📊 Format breakdown:")
    print(f"   - Basic: ~{num_records * 0.8:.0f} records (80%)")
    print(f"   - Extended: ~{num_records * 0.1:.0f} records (10%)")
    print(f"   - Hex: ~{num_records * 0.1:.0f} records (10%)")

if __name__ == "__main__":
    # Generate different sized files
    files = [
        ("small_test.txt", 100),        # Fast, barely see progress
        ("medium_test.txt", 1000),      # 1 second, see some progress
        ("large_test.txt", 10000),      # 10 seconds, nice progress bar
        ("huge_test.txt", 50000),       # 50 seconds, great for testing
    ]
    
    print("=" * 60)
    print("CDR Test File Generator")
    print("=" * 60)
    print()
    
    for filename, count in files:
        generate_cdr_file(filename, count)
        print()
    
    print("=" * 60)
    print("🎯 Recommendation: Upload 'large_test.txt' (10K records)")
    print("   This will take ~5-10 seconds and show nice progress")
    print("=" * 60)
