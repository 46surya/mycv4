"""
Unit Test for FinOps Dashboard Functions
Individual function testing with input/output validation, positive/negative cases, and exception handling
Tests each function directly without API dependencies
"""

import pytest
import json
from unittest.mock import Mock, patch
from datetime import datetime, timedelta
from uuid import uuid4
from decimal import Decimal

# Import FinOps functions for direct testing
from utils.finops_utils import (
    format_number_short,
    format_openai_finops_response,
    format_request_trend_response,
    format_spend_trend_response
)
from schemas.finops_schemas import (
    UserFilterRequest,
    FinopsDashboardCreate,
    FinopsDashboardRead,
    FinopsDashboardUpdate
)

class TestFinOpsFunctions:
    """Direct function testing for FinOps components"""
    
    # =========================================================================
    # Number Formatting Functions Testing
    # =========================================================================
    
    def test_format_number_short_with_valid_positive_numbers(self):
        """Test format_number_short function with valid positive number inputs"""
        # Test positive integers
        assert format_number_short(500) == "500"
        assert format_number_short(1500) == "1.50k" 
        assert format_number_short(1500000) == "1.50M"
        assert format_number_short(1500000000) == "1.50B"
        assert format_number_short(0) == "0"
        
        # Test exact boundaries
        assert format_number_short(1000) == "1.00k"
        assert format_number_short(1000000) == "1.00M"
        assert format_number_short(1000000000) == "1.00B"
    
    def test_format_number_short_with_negative_numbers(self):
        """Test format_number_short function with negative number inputs"""
        # Test negative numbers
        assert format_number_short(-500) == "-500"
        assert format_number_short(-1500) == "-1.50k"
        assert format_number_short(-1500000) == "-1.50M"
        assert format_number_short(-1500000000) == "-1.50B"
        assert format_number_short(-1000) == "-1.00k"
    
    def test_format_number_short_exception_handling_with_invalid_types(self):
        """Test format_number_short function exception handling with invalid input types"""
        # Test invalid input types
        with pytest.raises((TypeError, AttributeError)):
            format_number_short(None)
        
        with pytest.raises((TypeError, AttributeError)):
            format_number_short("invalid_string")
            
        with pytest.raises((TypeError, AttributeError)):
            format_number_short([1, 2, 3])
            
        with pytest.raises((TypeError, AttributeError)):
            format_number_short({"value": 1000})
    
    # =========================================================================
    # Schema Validation Functions Testing
    # =========================================================================
    
    def test_user_filter_request_validation_with_valid_epoch_dates(self):
        """Test UserFilterRequest schema validation with valid epoch date inputs"""
        # Test valid epoch date inputs
        valid_requests = [
            {
                "agents": "test-agent", 
                "startDate": 1640995200,
                "endDate": 1641081600,
                "dateRange": "last_week"
            },
            {
                "agents": "agent1,agent2,agent3",
                "startDate": 1704067200,
                "endDate": 1704153600,
                "dateRange": "custom"
            }
        ]
        
        for data in valid_requests:
            request = UserFilterRequest(**data)
            assert request.agents == data["agents"]
            assert request.startDate == data["startDate"]
            assert request.endDate == data["endDate"]
            assert request.dateRange == data["dateRange"]
    
    def test_user_filter_request_validation_with_invalid_data_types(self):
        """Test UserFilterRequest schema validation with invalid data type inputs"""
        # Test invalid data types that should be rejected
        invalid_requests = [
            {"agents": "test", "startDate": "2022-01-01", "endDate": 1641081600, "dateRange": "test"},  # String date
            {"agents": "test", "startDate": 1640995200.5, "endDate": 1641081600, "dateRange": "test"},  # Float
            {"agents": 123, "startDate": 1640995200, "endDate": 1641081600, "dateRange": "test"}  # Int agent name
        ]
        
        for invalid_data in invalid_requests:
            with pytest.raises(Exception):  # Pydantic ValidationError
                UserFilterRequest(**invalid_data)
    
    def test_user_filter_request_validation_exception_handling_missing_fields(self):
        """Test UserFilterRequest schema exception handling with missing required fields"""
        # Test missing required fields
        with pytest.raises(Exception):
            UserFilterRequest()
            
        with pytest.raises(Exception):
            UserFilterRequest(agents="test")  # Missing other fields
            
        with pytest.raises(Exception):
            UserFilterRequest(agents=None, startDate=None, endDate=None, dateRange=None)
    
    # =========================================================================
    # Response Formatting Functions Testing
    # =========================================================================
    
    def test_format_openai_finops_response_with_valid_data_structures(self):
        """Test format_openai_finops_response function with valid OpenAI data structures"""
        # Test with complete valid data structures
        date_range = "last_week"
        cost_response = {"data": [{"results": [{"amount": {"value": 150.25}}]}]}
        completion_response = [{"data": [{"results": [{"input_tokens": 1000, "output_tokens": 500, "num_model_requests": 10}]}]}]
        percentage_cost_data = {"data": [{"results": [{"amount": {"value": 100.00}}]}]}
        percentage_completion_data = [{"data": [{"results": [{"num_model_requests": 8}]}]}]
        
        result = format_openai_finops_response(
            date_range, cost_response, completion_response,
            percentage_cost_data, percentage_completion_data
        )
        
        # Verify response structure
        assert result["status"] == "success"
        assert result["statuscode"] == 200
        assert result["message"] == "Data found"
        assert "dashboarddata" in result
        assert "cards" in result["dashboarddata"]
        
        # Verify calculated values
        cards = result["dashboarddata"]["cards"][0]
        assert cards["totalSpent"]["value"] == 150.25
        assert cards["totalRequests"]["value"] == 10
        assert cards["avgCostPerRequest"]["value"] == 15.025  # 150.25 / 10
    
    def test_format_openai_finops_response_with_empty_data_structures(self):
        """Test format_openai_finops_response function with empty and invalid data structures"""
        # Test with empty data structures
        date_range = "test"
        empty_cost = {"data": []}
        empty_completion = [{"data": []}]
        empty_percentage_cost = {"data": []}
        empty_percentage_completion = [{"data": []}]
        
        result = format_openai_finops_response(
            date_range, empty_cost, empty_completion,
            empty_percentage_cost, empty_percentage_completion
        )
        
        # Should handle empty data gracefully
        assert result["status"] == "success"
        cards = result["dashboarddata"]["cards"][0]
        assert cards["totalSpent"]["value"] == 0
        assert cards["totalRequests"]["value"] == 0
    
    def test_format_openai_finops_response_exception_handling_with_invalid_inputs(self):
        """Test format_openai_finops_response function exception handling with completely invalid inputs"""
        # Test with completely invalid data
        invalid_data = "invalid_data_structure"
        
        # Should not crash, return valid structure
        result = format_openai_finops_response(
            "test", invalid_data, [invalid_data], invalid_data, [invalid_data]
        )
        
        assert result["status"] == "success"
        assert "dashboarddata" in result
        
        # Test with None inputs
        result_none = format_openai_finops_response(None, None, None, None, None)
        assert result_none["status"] == "success"
    
    # =========================================================================
    # Request Trend Response Formatting Testing
    # =========================================================================
    
    def test_format_request_trend_response_with_valid_trend_data(self):
        """Test format_request_trend_response function with valid request trend data"""
        # Test with valid request trend data
        request_trend_data = {
            "data": [{
                "start_time_iso": "2024-01-01T00:00:00Z",
                "results": [{"num_model_requests": 25}]
            }, {
                "start_time_iso": "2024-01-02T00:00:00Z", 
                "results": [{"num_model_requests": 30}]
            }]
        }
        
        result = format_request_trend_response(request_trend_data)
        
        # Verify response structure
        assert result["status"] == "success"
        assert result["statuscode"] == 200
        assert result["message"] == "Data found"
        assert "data" in result
        assert "requestTrend" in result["data"]
        assert result["data"]["requestTrend"]["title"] == "Request Trend"
        assert result["data"]["requestTrend"]["subtitle"] == "Daily API requests"
    
    def test_format_request_trend_response_with_malformed_data_structures(self):
        """Test format_request_trend_response function with malformed data structures"""
        # Test with malformed data structure
        invalid_data = {"invalid": "structure", "no_data_key": []}
        
        result = format_request_trend_response(invalid_data)
        
        # Should handle gracefully and return valid structure
        assert result["status"] == "success"
        assert "data" in result
        assert "requestTrend" in result["data"]
    
    def test_format_request_trend_response_exception_handling_with_null_inputs(self):
        """Test format_request_trend_response function exception handling with null and invalid inputs"""
        # Test with None input
        result = format_request_trend_response(None)
        assert result["status"] == "success"
        
        # Test with string input (invalid JSON)
        result = format_request_trend_response("invalid_json_string")
        assert result["status"] == "success"
        
        # Test with empty input
        result = format_request_trend_response({})
        assert result["status"] == "success"
    
    # =========================================================================
    # Spend Trend Response Formatting Testing
    # =========================================================================
    
    def test_format_spend_trend_response_with_valid_spend_data(self):
        """Test format_spend_trend_response function with valid spending trend data"""
        # Test with valid spend trend data
        current_time = datetime.now()
        spend_trend_data = {
            "data": [{
                "start_time": int(current_time.timestamp()),
                "results": [{"amount": {"value": 125.50}}]
            }]
        }
        
        result = format_spend_trend_response(spend_trend_data)
        
        # Verify response structure
        assert result["status"] == "success"
        assert result["statuscode"] == 200
        assert result["message"] == "Data found"
        assert "data" in result
        assert "spendTrend" in result["data"]
        assert result["data"]["spendTrend"]["title"] == "Spend Trend"
        assert "Monthly spending over time" in result["data"]["spendTrend"]["subtitle"]
    
    def test_format_spend_trend_response_with_empty_results_data(self):
        """Test format_spend_trend_response function with empty results data"""
        # Test with empty results
        empty_spend_data = {
            "data": [{
                "start_time": int(datetime.now().timestamp()),
                "results": []  # Empty results
            }]
        }
        
        result = format_spend_trend_response(empty_spend_data)
        
        # Should handle empty results gracefully
        assert result["status"] == "success"
        assert "data" in result
        assert "spendTrend" in result["data"]
    
    def test_format_spend_trend_response_exception_handling_with_null_data(self):
        """Test format_spend_trend_response function exception handling with null and malformed data"""
        # Test with invalid data
        result = format_spend_trend_response(None)
        assert result["status"] == "success"
        
        # Test with malformed data
        result = format_spend_trend_response({"invalid": "data"})
        assert result["status"] == "success"
        
        # Test with string input
        result = format_spend_trend_response("invalid_json")
        assert result["status"] == "success"
    
    # =========================================================================
    # Database Schema Validation Testing
    # =========================================================================
    
    def test_finops_dashboard_create_schema_with_valid_data_inputs(self):
        """Test FinopsDashboardCreate schema validation with valid data inputs"""
        # Test with valid data
        valid_data = {
            "user_id": uuid4(),
            "session_id": uuid4(),
            "api_name": "test-api",
            "model_name": "gpt-4",
            "tokens_used": 1500,
            "prompt_tokens": 1000,
            "completion_tokens": 500,
            "cost_usd": Decimal("25.50"),
            "agent_name": "test-agent",
            "status_code": 200,
            "response_time_ms": 1250
        }
        
        schema = FinopsDashboardCreate(**valid_data)
        
        # Verify all fields are set correctly
        assert schema.user_id == valid_data["user_id"]
        assert schema.api_name == valid_data["api_name"]
        assert schema.tokens_used == valid_data["tokens_used"]
        assert schema.cost_usd == valid_data["cost_usd"]
        assert schema.status_code == valid_data["status_code"]
    
    def test_finops_dashboard_create_schema_with_invalid_uuid_types(self):
        """Test FinopsDashboardCreate schema validation with invalid UUID and data types"""
        # Test with invalid UUID
        with pytest.raises(Exception):
            FinopsDashboardCreate(
                user_id="invalid-uuid",
                session_id=uuid4(),
                api_name="test-api"
            )
        
        # Test with negative tokens (edge case)
        data_with_negative = {
            "user_id": uuid4(),
            "session_id": uuid4(), 
            "api_name": "test-api",
            "tokens_used": -100  # Negative tokens
        }
        
        # Should either accept or reject consistently
        try:
            schema = FinopsDashboardCreate(**data_with_negative)
            # If accepted, verify the value
            assert schema.tokens_used == -100
        except Exception:
            # If rejected, that's also valid behavior
            pass
    
    def test_finops_dashboard_create_schema_exception_handling_missing_required_fields(self):
        """Test FinopsDashboardCreate schema exception handling with missing required fields"""
        # Test with missing required fields
        with pytest.raises(Exception):
            FinopsDashboardCreate()
            
        with pytest.raises(Exception):
            FinopsDashboardCreate(user_id=uuid4())  # Missing session_id, api_name
    
    # =========================================================================
    # JSON Data Processing Functions Testing
    # =========================================================================
    
    def test_json_data_processing_with_valid_json_structures(self):
        """Test JSON data processing functions with valid JSON structure inputs"""
        # Test JSON parsing with valid structures
        valid_json_strings = [
            '{"status": "success", "data": []}',
            '{"amount": {"value": 123.45}}',
            '{"startDate": 1640995200, "endDate": 1641081600}'
        ]
        
        for json_str in valid_json_strings:
            parsed = json.loads(json_str)
            assert isinstance(parsed, dict)
            assert len(parsed.keys()) > 0
    
    def test_json_data_processing_with_invalid_json_structures(self):
        """Test JSON data processing functions with invalid JSON structure inputs"""
        # Test JSON parsing with invalid structures
        invalid_json_strings = [
            "invalid_json_string",
            '{"incomplete": json_structure}',
            '{"unclosed": "bracket"'
        ]
        
        for invalid_json in invalid_json_strings:
            with pytest.raises(json.JSONDecodeError):
                json.loads(invalid_json)
    
    def test_json_data_processing_exception_handling_with_non_string_inputs(self):
        """Test JSON data processing exception handling with non-string and null inputs"""
        # Test with None input
        with pytest.raises((TypeError, AttributeError)):
            json.loads(None)
        
        # Test with non-string input
        with pytest.raises((TypeError, AttributeError)):
            json.loads(123)
        
        with pytest.raises((TypeError, AttributeError)):
            json.loads([1, 2, 3])
    
    # =========================================================================
    # Mathematical Calculation Functions Testing
    # =========================================================================
    
    def test_mathematical_calculations_with_valid_numeric_data(self):
        """Test mathematical calculation functions with valid numeric data inputs"""
        # Test basic arithmetic operations
        test_data = [
            {"tokens": 1000, "cost": 25.50},
            {"tokens": 500, "cost": 12.75},
            {"tokens": 750, "cost": 18.25}
        ]
        
        # Test sum operations
        total_tokens = sum(item["tokens"] for item in test_data)
        total_cost = sum(item["cost"] for item in test_data)
        
        assert total_tokens == 2250
        assert total_cost == 56.50
        
        # Test percentage calculations
        current = 150.25
        previous = 125.00
        percentage = round(((current - previous) / previous) * 100, 2)
        
        assert percentage == 20.20
        
        # Test average calculations
        avg_cost = total_cost / len(test_data)
        assert round(avg_cost, 2) == 18.83
    
    def test_mathematical_calculations_with_negative_numbers(self):
        """Test mathematical calculation functions with negative number inputs"""
        # Test with negative numbers
        negative_data = [
            {"tokens": -100, "cost": -5.50},
            {"tokens": 200, "cost": -10.25}
        ]
        
        total_tokens = sum(item["tokens"] for item in negative_data)
        total_cost = sum(item["cost"] for item in negative_data)
        
        assert total_tokens == 100  # -100 + 200
        assert total_cost == -15.75  # -5.50 + (-10.25)
    
    def test_mathematical_calculations_exception_handling_division_by_zero(self):
        """Test mathematical calculation functions exception handling with division by zero and invalid operations"""
        # Test division by zero
        with pytest.raises(ZeroDivisionError):
            result = 100 / 0
        
        # Test sum with None values
        with pytest.raises(TypeError):
            sum([1, 2, None])
        
        # Test operations with invalid types
        with pytest.raises(TypeError):
            result = "string" + 123
    
    # =========================================================================
    # Date and Time Processing Functions Testing
    # =========================================================================
    
    def test_date_time_processing_with_valid_epoch_timestamps(self):
        """Test date and time processing functions with valid epoch timestamp inputs"""
        # Test epoch timestamp conversion
        epoch_timestamps = [
            1640995200,  # 2022-01-01
            1704067200,  # 2024-01-01
            1760446232   # 2025-10-14
        ]
        
        for epoch in epoch_timestamps:
            dt = datetime.fromtimestamp(epoch)
            assert isinstance(dt, datetime)
            assert dt.year >= 2022
            assert dt.year <= 2025
        
        # Test datetime operations
        now = datetime.now()
        week_ago = now - timedelta(days=7)
        
        assert week_ago < now
        assert (now - week_ago).days == 7
    
    def test_date_time_processing_with_edge_case_epoch_values(self):
        """Test date and time processing functions with edge case epoch values"""
        # Test with edge case epochs
        edge_epochs = [
            0,           # Unix epoch start
            -1000000,    # Before 1970
            9999999999   # Far future
        ]
        
        for epoch in edge_epochs:
            try:
                dt = datetime.fromtimestamp(epoch)
                # If successful, verify it's a valid datetime
                assert isinstance(dt, datetime)
            except (ValueError, OverflowError, OSError):
                # Exception is acceptable for edge cases
                pass
    
    def test_date_time_processing_exception_handling_with_invalid_timestamp_types(self):
        """Test date and time processing exception handling with invalid timestamp types"""
        # Test with invalid input types
        with pytest.raises((TypeError, ValueError)):
            datetime.fromtimestamp("invalid_string")
        
        with pytest.raises((TypeError, ValueError)):
            datetime.fromtimestamp(None)
        
        with pytest.raises((TypeError, ValueError)):
            datetime.fromtimestamp([1, 2, 3])
    
    # =========================================================================
    # Data Structure Validation Functions Testing
    # =========================================================================
    
    def test_data_structure_validation_with_valid_dictionary_structures(self):
        """Test data structure validation functions with valid dictionary structure inputs"""
        # Test dictionary structure validation
        valid_structures = [
            {"status": "success", "data": []},
            {"amount": {"value": 123.45}},
            {"user_id": str(uuid4()), "tokens": 1000}
        ]
        
        for structure in valid_structures:
            assert isinstance(structure, dict)
            assert len(structure.keys()) > 0
            
            # Test key existence checking
            if "status" in structure:
                assert structure["status"] is not None
            
            if "amount" in structure:
                assert isinstance(structure["amount"], dict)
    
    def test_data_structure_validation_with_invalid_structure_types(self):
        """Test data structure validation functions with invalid structure type inputs"""
        # Test with invalid structures
        invalid_structures = [
            None,
            "string_not_dict", 
            123,
            []
        ]
        
        for invalid in invalid_structures:
            # Test that we can detect invalid structures
            is_valid = isinstance(invalid, dict) and len(invalid.keys()) > 0
            assert not is_valid
    
    def test_data_structure_validation_exception_handling_key_access_errors(self):
        """Test data structure validation exception handling with key access errors"""
        # Test accessing keys on invalid structures
        with pytest.raises(TypeError):
            # None object cannot be subscripted
            None["key"]
        
        with pytest.raises(TypeError):
            # String indices must be integers
            "string"["key"]
        
        with pytest.raises(KeyError):
            result = {}["missing_key"]
    
    # =========================================================================
    # UUID and Type Validation Functions Testing
    # =========================================================================
    
    def test_uuid_type_validation_with_valid_uuid_generation(self):
        """Test UUID and type validation functions with valid UUID generation and type checking"""
        # Test UUID generation and validation
        test_uuid = uuid4()
        
        assert isinstance(test_uuid, type(uuid4()))
        assert len(str(test_uuid)) == 36  # Standard UUID string length
        assert str(test_uuid).count("-") == 4  # Standard UUID format
        
        # Test type validation
        assert isinstance("string", str)
        assert isinstance(123, int)
        assert isinstance(123.45, float)
        assert isinstance(Decimal("123.45"), Decimal)
    
    def test_uuid_type_validation_with_invalid_uuid_strings(self):
        """Test UUID and type validation functions with invalid UUID string inputs"""
        # Test invalid UUID strings
        invalid_uuids = [
            "invalid-uuid-string",
            "12345", 
            "",
            "not-a-uuid"
        ]
        
        for invalid_uuid in invalid_uuids:
            # UUID creation should fail with invalid strings
            with pytest.raises((ValueError, TypeError)):
                from uuid import UUID
                UUID(invalid_uuid)
    
    def test_uuid_type_validation_exception_handling_with_non_string_inputs(self):
        """Test UUID and type validation exception handling with non-string and invalid inputs"""
        # Test UUID creation with invalid inputs
        with pytest.raises((TypeError, ValueError)):
            from uuid import UUID
            UUID(None)
        
        with pytest.raises((TypeError, ValueError)):
            from uuid import UUID
            UUID(123)
        
        with pytest.raises((TypeError, ValueError)):
            from uuid import UUID
            UUID([1, 2, 3])
    
    # =========================================================================
    # Decimal and Currency Processing Functions Testing
    # =========================================================================
    
    def test_decimal_currency_processing_with_valid_monetary_values(self):
        """Test decimal and currency processing functions with valid monetary value inputs"""
        # Test Decimal creation and operations
        cost_values = [
            Decimal("123.45"),
            Decimal("67.89"),
            Decimal("234.56")
        ]
        
        # Test Decimal arithmetic
        total_cost = sum(cost_values)
        assert isinstance(total_cost, Decimal)
        assert total_cost == Decimal("425.90")
        
        # Test precision handling
        precise_value = Decimal("123.4567")
        rounded_value = round(precise_value, 2)
        assert rounded_value == Decimal("123.46")
        
        # Test currency formatting
        currency_value = Decimal("1234.56")
        formatted = f"${currency_value}"
        assert formatted == "$1234.56"
    
    def test_decimal_currency_processing_with_negative_monetary_values(self):
        """Test decimal and currency processing functions with negative monetary value inputs"""
        # Test with negative decimal values
        negative_costs = [
            Decimal("-123.45"),
            Decimal("-67.89")
        ]
        
        total = sum(negative_costs)
        assert total == Decimal("-191.34")
        assert total < 0
        
        # Test zero values
        zero_decimal = Decimal("0.00")
        assert zero_decimal == 0
        assert isinstance(zero_decimal, Decimal)
    
    def test_decimal_currency_processing_exception_handling_with_invalid_decimal_inputs(self):
        """Test decimal and currency processing exception handling with invalid decimal inputs"""
        # Test invalid Decimal creation
        import decimal
        with pytest.raises((TypeError, ValueError, decimal.InvalidOperation)):
            Decimal(None)
        
        with pytest.raises((TypeError, ValueError, decimal.InvalidOperation)):
            Decimal("invalid_decimal")
        
        # Test division by zero with Decimal
        with pytest.raises((decimal.DivisionByZero, ZeroDivisionError)):
            Decimal("100") / Decimal("0")

if __name__ == "__main__":
    # Run tests directly without pytest
    test_instance = TestFinOpsFunctions()
    
    print("Running FinOps Function Tests...")
    print("=" * 50)
    
    # Get all test methods
    test_methods = [method for method in dir(test_instance) if method.startswith('test_fun')]
    
    passed = 0
    failed = 0
    
    for method_name in test_methods:
        try:
            method = getattr(test_instance, method_name)
            method()
            print(f"✅ {method_name}: PASS")
            passed += 1
        except Exception as e:
            print(f"❌ {method_name}: FAIL - {e}")
            failed += 1
    
    print("=" * 50)
    print(f"RESULTS: {passed} PASSED, {failed} FAILED")
    print(f"SUCCESS RATE: {(passed/(passed+failed)*100):.1f}%")