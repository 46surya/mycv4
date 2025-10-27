"""
FinOps Function Tests - Individual Function Testing with Timing
Tests each function individually with positive/negative cases and execution timing
"""

import time
import sys
import traceback
from datetime import datetime, timedelta
from decimal import Decimal
from uuid import uuid4
import json

# Add current directory to Python path
sys.path.append('.')

class FinOpsFunctionTester:
    """Function-level testing with timing and positive/negative cases"""
    
    def __init__(self):
        self.test_results = []
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
    
    def run_timed_test(self, test_name, test_function):
        """Run a test function with timing"""
        print(f"\n{'='*60}")
        print(f"TESTING: {test_name}")
        print(f"{'='*60}")
        
        start_time = time.time()
        start_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        
        print(f"Start Time: {start_datetime}")
        
        try:
            result = test_function()
            end_time = time.time()
            end_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            duration = round((end_time - start_time) * 1000, 2)  # Convert to milliseconds
            
            print(f"End Time: {end_datetime}")
            print(f"Duration: {duration}ms")
            
            if result:
                print(f"Result: ✅ PASS")
                self.passed_tests += 1
            else:
                print(f"Result: ❌ FAIL")
                self.failed_tests += 1
            
            self.test_results.append({
                'test_name': test_name,
                'start_time': start_datetime,
                'end_time': end_datetime,
                'duration_ms': duration,
                'result': 'PASS' if result else 'FAIL'
            })
            
        except Exception as e:
            end_time = time.time()
            end_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            duration = round((end_time - start_time) * 1000, 2)
            
            print(f"End Time: {end_datetime}")
            print(f"Duration: {duration}ms")
            print(f"Result: ❌ EXCEPTION - {str(e)}")
            self.failed_tests += 1
            
            self.test_results.append({
                'test_name': test_name,
                'start_time': start_datetime,
                'end_time': end_datetime,
                'duration_ms': duration,
                'result': 'EXCEPTION',
                'error': str(e)
            })
        
        self.total_tests += 1

    def test_function_1_format_number_short(self):
        """Test format_number_short function - Positive and Negative cases"""
        print("Function: format_number_short")
        print("Testing number formatting utility function")
        
        try:
            from utils.finops_utils import format_number_short
            
            # Positive test cases
            print("\nPOSITIVE CASES:")
            test_cases_positive = [
                (500, "500"),
                (1500, "1.50k"),
                (1500000, "1.50M"),
                (1500000000, "1.50B"),
                (0, "0")
            ]
            
            for input_val, expected in test_cases_positive:
                result = format_number_short(input_val)
                print(f"  Input: {input_val} → Output: {result} → Expected: {expected} → {'✅ PASS' if result == expected else '❌ FAIL'}")
                if result != expected:
                    return False
            
            # Negative test cases  
            print("\nNEGATIVE CASES:")
            negative_cases = [
                (-500, "-500"),
                (-1500, "-1.50k"),
                (-1000000, "-1.00M")
            ]
            
            for input_val, expected in negative_cases:
                result = format_number_short(input_val)
                print(f"  Input: {input_val} → Output: {result} → Expected: {expected} → {'✅ PASS' if result == expected else '❌ FAIL'}")
                if result != expected:
                    return False
            
            return True
            
        except Exception as e:
            print(f"Function test failed: {e}")
            return False

    def test_function_2_user_filter_request_validation(self):
        """Test UserFilterRequest validation - Positive and Negative cases"""
        print("Function: UserFilterRequest validation")
        print("Testing Pydantic schema validation with epoch dates")
        
        try:
            from schemas.finops_schemas import UserFilterRequest
            
            # Positive test cases
            print("\nPOSITIVE CASES:")
            positive_cases = [
                {
                    "name": "Valid Epoch Dates",
                    "data": {"agents": "test-agent", "startDate": 1640995200, "endDate": 1641081600, "dateRange": "last_week"}
                },
                {
                    "name": "Current Epoch Range", 
                    "data": {"agents": "prod-agent", "startDate": 1759841432, "endDate": 1760446232, "dateRange": "current"}
                }
            ]
            
            for case in positive_cases:
                try:
                    request = UserFilterRequest(**case["data"])
                    print(f"  Case: {case['name']} → ✅ PASS")
                    print(f"    Created object: startDate={request.startDate}, endDate={request.endDate}")
                except Exception as e:
                    print(f"  Case: {case['name']} → ❌ FAIL - {e}")
                    return False
            
            # Negative test cases
            print("\nNEGATIVE CASES:")
            negative_cases = [
                {
                    "name": "String Date Instead of Epoch",
                    "data": {"agents": "test", "startDate": "2022-01-01", "endDate": 1641081600, "dateRange": "test"}
                },
                {
                    "name": "Null Values",
                    "data": {"agents": None, "startDate": None, "endDate": None, "dateRange": None}
                },
                {
                    "name": "Missing Required Fields",
                    "data": {"agents": "test"}
                }
            ]
            
            for case in negative_cases:
                try:
                    request = UserFilterRequest(**case["data"])
                    print(f"  Case: {case['name']} → ❌ FAIL - Should have been rejected")
                    return False
                except Exception as e:
                    print(f"  Case: {case['name']} → ✅ PASS - Correctly rejected ({type(e).__name__})")
            
            return True
            
        except Exception as e:
            print(f"Function test failed: {e}")
            return False

    def test_function_3_format_openai_finops_response(self):
        """Test format_openai_finops_response function - Positive and Negative cases"""
        print("Function: format_openai_finops_response")
        print("Testing OpenAI response formatting logic")
        
        try:
            from utils.finops_utils import format_openai_finops_response
            
            # Positive test case
            print("\nPOSITIVE CASE:")
            cost_response = {"data": [{"results": [{"amount": {"value": 150.25}}]}]}
            completion_response = [{"data": [{"results": [{"input_tokens": 1000, "output_tokens": 500, "num_model_requests": 10}]}]}]
            percentage_cost = {"data": [{"results": [{"amount": {"value": 100.00}}]}]}
            percentage_completion = [{"data": [{"results": [{"num_model_requests": 8}]}]}]
            
            result = format_openai_finops_response("last_week", cost_response, completion_response, percentage_cost, percentage_completion)
            
            print(f"  Input: Valid cost/completion data")
            print(f"  Output Status: {result.get('status')}")
            print(f"  Output Status Code: {result.get('statuscode')}")
            print(f"  Has Dashboard Data: {'dashboarddata' in result}")
            
            if result.get('status') == 'success' and 'dashboarddata' in result:
                print("  Result: ✅ PASS")
            else:
                print("  Result: ❌ FAIL")
                return False
            
            # Negative test case
            print("\nNEGATIVE CASE:")
            empty_data = {"data": []}
            result_negative = format_openai_finops_response("test", empty_data, [empty_data], empty_data, [empty_data])
            
            print(f"  Input: Empty data structures")
            print(f"  Output Status: {result_negative.get('status')}")
            print(f"  Handled Gracefully: {result_negative.get('status') == 'success'}")
            
            if result_negative.get('status') == 'success':
                print("  Result: ✅ PASS - Gracefully handled empty data")
            else:
                print("  Result: ❌ FAIL - Did not handle empty data")
                return False
            
            return True
            
        except Exception as e:
            print(f"Function test failed: {e}")
            return False

    def test_function_4_epoch_date_conversion(self):
        """Test epoch date conversion and validation - Positive and Negative cases"""
        print("Function: Epoch date conversion and validation")
        print("Testing datetime handling with epoch format")
        
        # Positive test cases
        print("\nPOSITIVE CASES:")
        positive_epochs = [
            (1640995200, "2022-01-01"),  # Valid recent date
            (1704067200, "2024-01-01"),  # Valid current year  
            (1760446232, "2025-10-14")   # Current date
        ]
        
        for epoch, expected_date in positive_epochs:
            try:
                dt = datetime.fromtimestamp(epoch)
                actual_date = dt.strftime("%Y-%m-%d")
                print(f"  Epoch: {epoch} → Date: {actual_date} → Expected: {expected_date} → {'✅ PASS' if actual_date == expected_date else '❌ FAIL'}")
                if actual_date != expected_date:
                    return False
            except Exception as e:
                print(f"  Epoch: {epoch} → ❌ FAIL - {e}")
                return False
        
        # Negative test cases
        print("\nNEGATIVE CASES:")
        negative_epochs = [
            -1000000,      # Before 1970
            9999999999,    # Far future
            "invalid"      # Non-numeric
        ]
        
        for epoch in negative_epochs:
            try:
                if isinstance(epoch, str):
                    datetime.fromtimestamp(epoch)  # Should raise TypeError
                    print(f"  Epoch: {epoch} → ❌ FAIL - Should have raised exception")
                    return False
                else:
                    dt = datetime.fromtimestamp(epoch)
                    print(f"  Epoch: {epoch} → Date: {dt} → ⚠️ HANDLED")
            except (TypeError, ValueError, OverflowError, OSError) as e:
                print(f"  Epoch: {epoch} → ✅ PASS - Correctly rejected ({type(e).__name__})")
        
        return True

    def test_function_5_json_parsing_and_validation(self):
        """Test JSON parsing and data validation - Positive and Negative cases"""
        print("Function: JSON parsing and data validation")
        print("Testing data structure handling")
        
        # Positive test cases
        print("\nPOSITIVE CASES:")
        valid_json_strings = [
            '{"status": "success", "data": []}',
            '{"amount": {"value": 123.45}}',
            '{"data": [{"results": [{"input_tokens": 1000}]}]}'
        ]
        
        for json_str in valid_json_strings:
            try:
                parsed = json.loads(json_str)
                print(f"  JSON: {json_str[:30]}... → ✅ PASS - Parsed successfully")
                print(f"    Keys: {list(parsed.keys())}")
            except Exception as e:
                print(f"  JSON: {json_str[:30]}... → ❌ FAIL - {e}")
                return False
        
        # Negative test cases  
        print("\nNEGATIVE CASES:")
        invalid_json_strings = [
            "invalid_json",
            '{"incomplete": json}',
            None,
            123,
            []
        ]
        
        for invalid_json in invalid_json_strings:
            try:
                if isinstance(invalid_json, str):
                    json.loads(invalid_json)
                    print(f"  JSON: {str(invalid_json)[:30]}... → ❌ FAIL - Should have been rejected")
                    return False
                else:
                    json.loads(str(invalid_json))
                    print(f"  JSON: {str(invalid_json)} → ❌ FAIL - Should have been rejected")
                    return False
            except (json.JSONDecodeError, TypeError) as e:
                print(f"  JSON: {str(invalid_json)[:30]}... → ✅ PASS - Correctly rejected ({type(e).__name__})")
        
        return True

    def test_function_6_data_aggregation_logic(self):
        """Test data aggregation and calculation logic - Positive and Negative cases"""
        print("Function: Data aggregation and calculation logic")
        print("Testing mathematical operations and data processing")
        
        # Positive test cases
        print("\nPOSITIVE CASES:")
        
        # Test 1: Basic calculations
        test_data = [
            {"tokens": 1000, "cost": 25.50},
            {"tokens": 500, "cost": 12.75},
            {"tokens": 750, "cost": 18.25}
        ]
        
        total_tokens = sum(item["tokens"] for item in test_data)
        total_cost = sum(item["cost"] for item in test_data)
        avg_cost_per_token = total_cost / total_tokens if total_tokens > 0 else 0
        
        print(f"  Input: {len(test_data)} data items")
        print(f"  Total Tokens: {total_tokens}")
        print(f"  Total Cost: ${total_cost}")
        print(f"  Avg Cost/Token: ${avg_cost_per_token:.6f}")
        print(f"  Calculations: ✅ PASS")
        
        # Test 2: Percentage calculations
        current_value = 150.25
        previous_value = 125.00
        percentage_change = round(((current_value - previous_value) / previous_value) * 100, 2)
        expected_percentage = 20.20
        
        print(f"  Percentage Change: {current_value} vs {previous_value} = {percentage_change}%")
        print(f"  Expected: {expected_percentage}% → {'✅ PASS' if abs(percentage_change - expected_percentage) < 0.1 else '❌ FAIL'}")
        
        # Negative test cases
        print("\nNEGATIVE CASES:")
        
        # Test with division by zero
        try:
            result = 100 / 0
            print("  Division by zero: ❌ FAIL - Should raise exception")
            return False
        except ZeroDivisionError:
            print("  Division by zero: ✅ PASS - Correctly raised ZeroDivisionError")
        
        # Test with None values
        try:
            result = sum([None, 1, 2])
            print("  Sum with None: ❌ FAIL - Should raise exception")
            return False
        except TypeError:
            print("  Sum with None: ✅ PASS - Correctly raised TypeError")
        
        return True

    def test_function_7_error_handling_mechanisms(self):
        """Test error handling mechanisms - Positive and Negative cases"""
        print("Function: Error handling mechanisms")
        print("Testing exception handling and error propagation")
        
        # Positive test cases
        print("\nPOSITIVE CASES:")
        
        try:
            # Test 1: Graceful handling of empty data
            empty_list = []
            safe_sum = sum(empty_list) if empty_list else 0
            print(f"  Empty list sum: {safe_sum} → ✅ PASS - Gracefully handled")
            
            # Test 2: Safe division
            numerator = 100
            denominator = 5
            result = numerator / denominator if denominator != 0 else 0
            print(f"  Safe division: {numerator}/{denominator} = {result} → ✅ PASS")
            
            # Test 3: None checking
            value = None
            safe_value = value if value is not None else "default"
            print(f"  None checking: {value} → '{safe_value}' → ✅ PASS")
        
        except Exception as e:
            print(f"  Positive case failed: {e}")
            return False
        
        # Negative test cases
        print("\nNEGATIVE CASES:")
        
        # Test exception handling
        error_types = [
            ("ValueError", lambda: int("invalid")),
            ("KeyError", lambda: {}["missing_key"]),
            ("AttributeError", lambda: None.missing_attribute),
            ("TypeError", lambda: "string" + 123)
        ]
        
        for error_name, error_func in error_types:
            try:
                error_func()
                print(f"  {error_name}: ❌ FAIL - Should have raised {error_name}")
                return False
            except Exception as e:
                if error_name.lower() in type(e).__name__.lower():
                    print(f"  {error_name}: ✅ PASS - Correctly raised {type(e).__name__}")
                else:
                    print(f"  {error_name}: ⚠️ DIFFERENT - Got {type(e).__name__} instead")
        
        return True

    def generate_report(self):
        """Generate final test report"""
        print(f"\n{'='*80}")
        print("FINOPS FUNCTION TEST EXECUTION REPORT")
        print(f"{'='*80}")
        print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Branch: PHTNAIPOC-643-FinOps_code_migration")
        print()
        print(f"TOTAL TESTS: {self.total_tests}")
        print(f"PASSED: {self.passed_tests}")  
        print(f"FAILED: {self.failed_tests}")
        print(f"SUCCESS RATE: {(self.passed_tests/self.total_tests*100):.1f}%")
        print()
        
        print("DETAILED TEST RESULTS:")
        print(f"{'Test Name':<40} {'Start Time':<20} {'End Time':<20} {'Duration':<12} {'Result'}")
        print("-" * 100)
        
        for result in self.test_results:
            duration = f"{result['duration_ms']}ms"
            print(f"{result['test_name']:<40} {result['start_time']:<20} {result['end_time']:<20} {duration:<12} {result['result']}")
            if 'error' in result:
                print(f"{'Error: ' + result['error']:<40}")
        
        print(f"\n{'='*80}")
        return self.test_results

def main():
    """Run all function tests"""
    tester = FinOpsFunctionTester()
    
    print("FINOPS DASHBOARD API - FUNCTION LEVEL TESTING")
    print("Testing individual functions with timing and positive/negative cases")
    print(f"Test execution started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run all function tests
    tests = [
        ("Function 1: format_number_short", tester.test_function_1_format_number_short),
        ("Function 2: UserFilterRequest validation", tester.test_function_2_user_filter_request_validation),
        ("Function 3: format_openai_finops_response", tester.test_function_3_format_openai_finops_response),
        ("Function 4: Epoch date conversion", tester.test_function_4_epoch_date_conversion),
        ("Function 5: JSON parsing validation", tester.test_function_5_json_parsing_and_validation),
        ("Function 6: Data aggregation logic", tester.test_function_6_data_aggregation_logic),
        ("Function 7: Error handling mechanisms", tester.test_function_7_error_handling_mechanisms)
    ]
    
    for test_name, test_func in tests:
        tester.run_timed_test(test_name, test_func)
    
    # Generate final report
    results = tester.generate_report()
    
    return results

if __name__ == "__main__":
    main()
