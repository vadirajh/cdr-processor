import pytest
from app.parsers.cdr_parser import (
    determine_parsing_scheme,
    parse_basic,
    parse_extended,
    parse_hex,
    parse_hex_string,
    parse_cdr_line
)


class TestDetermineParsingScheme:
    """Test scheme detection based on ID ending"""
    
    def test_basic_scheme_ending_in_0(self):
        assert determine_parsing_scheme(10) == "basic"
    
    def test_basic_scheme_ending_in_3(self):
        assert determine_parsing_scheme(123) == "basic"
    
    def test_extended_scheme_ending_in_4(self):
        assert determine_parsing_scheme(1234) == "extended"
    
    def test_hex_scheme_ending_in_6(self):
        assert determine_parsing_scheme(7296) == "hex"


class TestParseBasic:
    """Test basic format parsing"""
    
    def test_valid_basic_line(self):
        result = parse_basic("123,5000")
        assert result["record_id"] == 123
        assert result["bytes_used"] == 5000
        assert result["mnc"] is None
        assert result["dmcc"] is None
        assert result["cellid"] is None
        assert result["ip"] is None
    
    def test_basic_with_large_bytes(self):
        result = parse_basic("457,1048576")
        assert result["record_id"] == 457
        assert result["bytes_used"] == 1048576
    
    def test_invalid_basic_format(self):
        with pytest.raises(ValueError, match="Invalid basic format"):
            parse_basic("123,456,789")
    
    def test_basic_with_non_integer_id(self):
        with pytest.raises(ValueError):
            parse_basic("abc,5000")
    
    def test_basic_with_non_integer_bytes(self):
        with pytest.raises(ValueError):
            parse_basic("123,abc")


class TestParseExtended:
    """Test extended format parsing"""
    
    def test_valid_extended_line(self):
        result = parse_extended("1234,a03,9523,1024,193955")
        assert result["record_id"] == 1234
        assert result["dmcc"] == "a03"
        assert result["mnc"] == 9523
        assert result["bytes_used"] == 1024
        assert result["cellid"] == 193955
        assert result["ip"] is None
    
    def test_extended_with_different_dmcc(self):
        result = parse_extended("1004,xyz,100,512,10001")
        assert result["dmcc"] == "xyz"
    
    def test_invalid_extended_format_too_few_fields(self):
        with pytest.raises(ValueError, match="Invalid extended format"):
            parse_extended("1234,a03,9523")
    
    def test_invalid_extended_format_too_many_fields(self):
        with pytest.raises(ValueError, match="Invalid extended format"):
            parse_extended("1234,a03,9523,1024,193955,extra")
    
    def test_extended_with_non_integer_mnc(self):
        with pytest.raises(ValueError):
            parse_extended("1234,a03,abc,1024,193955")


class TestParseHexString:
    """Test hex string decoding"""
    
    def test_valid_hex_string(self):
        result = parse_hex_string("00b600047aacc0a800000001")
        assert result["mnc"] == 182  # 0x00b6
        assert result["bytes_used"] == 4  # 0x0004
        assert result["cellid"] == 2058141864  # 0x7aacc0a8
        assert result["ip"] == "0.0.0.1"  # 0x00000001
    
    def test_hex_string_with_real_ip(self):
        # Format: mnc(4) + bytes(4) + cellid(8) + ip(8) = 24 chars
        # IP 192.168.0.1 = c0a80001
        result = parse_hex_string("00b6000412345678c0a80001")
        assert result["mnc"] == 182
        assert result["bytes_used"] == 4
        assert result["cellid"] == 305419896  # 0x12345678
        assert result["ip"] == "192.168.0.1"  # 0xc0a80001
    
    def test_hex_string_large_values(self):
        result = parse_hex_string("03e8009027d8c0a80000000a")
        assert result["mnc"] == 1000  # 0x03e8
        assert result["bytes_used"] == 144  # 0x0090
    
    def test_hex_string_wrong_length(self):
        with pytest.raises(ValueError, match="24 characters"):
            parse_hex_string("00b60004")
    
    def test_hex_string_invalid_characters(self):
        with pytest.raises(ValueError):
            parse_hex_string("zzzzzzzzzzzzzzzzzzzzzzzz")


class TestParseHex:
    """Test complete hex line parsing"""
    
    def test_valid_hex_line(self):
        result = parse_hex("7296,00b600047aacc0a800000001")
        assert result["record_id"] == 7296
        assert result["mnc"] == 182
        assert result["bytes_used"] == 4
        assert result["cellid"] == 2058141864
        assert result["ip"] == "0.0.0.1"
        assert result["dmcc"] is None
    
    def test_hex_invalid_format(self):
        with pytest.raises(ValueError, match="Invalid hex format"):
            parse_hex("7296")


class TestParseCDRLine:
    """Test end-to-end line parsing"""
    
    def test_parse_basic_line(self):
        result = parse_cdr_line("123,5000")
        assert result["record_id"] == 123
        assert result["bytes_used"] == 5000
    
    def test_parse_extended_line(self):
        result = parse_cdr_line("1234,a03,9523,1024,193955")
        assert result["record_id"] == 1234
        assert result["dmcc"] == "a03"
    
    def test_parse_hex_line(self):
        result = parse_cdr_line("7296,00b600047aacc0a800000001")
        assert result["record_id"] == 7296
        assert result["ip"] == "0.0.0.1"
    
    def test_parse_empty_line(self):
        result = parse_cdr_line("   ")
        assert result is None
    
    def test_parse_invalid_line(self):
        with pytest.raises(ValueError):
            parse_cdr_line("invalid")


class TestEdgeCases:
    """Test edge cases and error conditions"""
    
    def test_zero_bytes(self):
        result = parse_basic("123,0")
        assert result["bytes_used"] == 0
    
    def test_very_large_bytes(self):
        result = parse_basic("457,99999999999")
        assert result["bytes_used"] == 99999999999
    
    def test_hex_all_zeros(self):
        result = parse_hex_string("000000000000000000000000")
        assert result["mnc"] == 0
        assert result["bytes_used"] == 0
        assert result["cellid"] == 0
        assert result["ip"] == "0.0.0.0"
    
    def test_hex_all_max(self):
        result = parse_hex_string("ffffffffffffffffffffffff")
        assert result["mnc"] == 65535
        assert result["bytes_used"] == 65535
        assert result["ip"] == "255.255.255.255"
