def determine_parsing_scheme(id_value: int) -> str:
    """Determine which parsing scheme to use based on ID ending"""
    last_digit = id_value % 10
    if last_digit == 4:
        return "extended"
    elif last_digit == 6:
        return "hex"
    else:
        return "basic"

def parse_basic(line: str) -> dict:
    """
    Parse basic format: <id>,<bytes_used>
    Example: 123,5000
    """
    parts = line.strip().split(',')
    if len(parts) != 2:
        raise ValueError(f"Invalid basic format: {line}")
    
    return {
        "record_id": int(parts[0]),
        "bytes_used": int(parts[1]),
        "mnc": None,
        "dmcc": None,
        "cellid": None,
        "ip": None
    }

def parse_extended(line: str) -> dict:
    """
    Parse extended format: <id>,<dmcc>,<mnc>,<bytes_used>,<cellid>
    Example: 1234,a03,9523,1024,193955
    """
    parts = line.strip().split(',')
    if len(parts) != 5:
        raise ValueError(f"Invalid extended format: {line}")
    
    return {
        "record_id": int(parts[0]),
        "dmcc": parts[1],
        "mnc": int(parts[2]),
        "bytes_used": int(parts[3]),
        "cellid": int(parts[4]),
        "ip": None
    }

def parse_hex_string(hex_string: str) -> dict:
    """
    Parse 24-character hex string into components:
    - Bytes 1-2 (chars 0-3): mnc
    - Bytes 3-4 (chars 4-7): bytes_used
    - Bytes 5-8 (chars 8-15): cellid
    - Bytes 9-12 (chars 16-23): ip (each byte is one octet)
    """
    if len(hex_string) != 24:
        raise ValueError(f"Hex string must be 24 characters, got {len(hex_string)}")
    
    # Parse each component
    mnc = int(hex_string[0:4], 16)
    bytes_used = int(hex_string[4:8], 16)
    cellid = int(hex_string[8:16], 16)
    
    # Parse IP address (4 bytes, each 2 hex chars = 1 octet)
    ip_octets = [
        str(int(hex_string[16:18], 16)),
        str(int(hex_string[18:20], 16)),
        str(int(hex_string[20:22], 16)),
        str(int(hex_string[22:24], 16))
    ]
    ip = '.'.join(ip_octets)
    
    return {
        "mnc": mnc,
        "bytes_used": bytes_used,
        "cellid": cellid,
        "ip": ip
    }

def parse_hex(line: str) -> dict:
    """
    Parse hex format: <id>,<hex_string>
    Example: 7296,00b600047aac0a0c0a800001
    """
    parts = line.strip().split(',')
    if len(parts) != 2:
        raise ValueError(f"Invalid hex format: {line}")
    
    record_id = int(parts[0])
    hex_data = parse_hex_string(parts[1])
    
    return {
        "record_id": record_id,
        "mnc": hex_data["mnc"],
        "bytes_used": hex_data["bytes_used"],
        "dmcc": None,
        "cellid": hex_data["cellid"],
        "ip": hex_data["ip"]
    }

def parse_cdr_line(line: str) -> dict:
    """Parse a single CDR line based on ID"""
    if not line.strip():
        return None
    
    # Get the ID to determine parsing scheme
    parts = line.split(',', 1)
    if len(parts) < 2:
        raise ValueError(f"Invalid line format: {line}")
    
    record_id = int(parts[0])
    scheme = determine_parsing_scheme(record_id)
    
    # Parse based on scheme
    if scheme == "basic":
        return parse_basic(line)
    elif scheme == "extended":
        return parse_extended(line)
    elif scheme == "hex":
        return parse_hex(line)
    else:
        raise ValueError(f"Unknown parsing scheme: {scheme}")

def parse_cdr_file(file_content: str) -> list[dict]:
    """Parse entire CDR file and return list of records"""
    records = []
    errors = []
    
    for line_num, line in enumerate(file_content.splitlines(), 1):
        if not line.strip():
            continue
        
        try:
            record = parse_cdr_line(line)
            if record:
                records.append(record)
        except Exception as e:
            errors.append(f"Line {line_num}: {str(e)}")
    
    if errors:
        print(f"Parsing errors: {errors}")
    
    return records
