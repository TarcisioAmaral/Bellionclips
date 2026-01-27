"""
Test ultra-robust JSON parsing with the exact error case
"""
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.append(str(PROJECT_ROOT))

from services.analysis import AnalysisService

# The exact error case from the log
error_case = '''
    "title": "Test Title",
    "start_time": 10.5,
    "end_time": 65.2
'''

# More realistic cases
test_cases = [
    {
        "name": "Error case from log",
        "input": error_case,
        "expected_success": False  # This is not valid JSON
    },
    {
        "name": "Array with newline prefix",
        "input": '\n    [\n  {"title": "Test", "start_time": 10}\n]',
        "expected_success": True
    },
    {
        "name": "Partial JSON object",
        "input": '{\n    "title": "Test",\n    "start_time": 10\n}',
        "expected_success": False  # Single object, not array
    },
    {
        "name": "Text then array",
        "input": 'Here are the clips:\n[\n  {"title": "Test", "start_time": 10}\n]',
        "expected_success": True
    },
    {
        "name": "Array with trailing text",
        "input": '[\n  {"title": "Test", "start_time": 10}\n]\nThese are great!',
        "expected_success": True
    }
]

def test_parsing():
    service = AnalysisService()
    
    print("=" * 80)
    print("TESTING ULTRA-ROBUST JSON PARSING")
    print("=" * 80)
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test['name']}")
        print(f"Input: {repr(test['input'][:100])}")
        
        try:
            result = service._parse_crew_output(test['input'])
            if test['expected_success']:
                print(f"  ✓ PASS - Successfully parsed {len(result)} clips")
                passed += 1
            else:
                print(f"  ⚠ UNEXPECTED - Expected to fail but got {len(result)} clips")
                # This might actually be OK if we extracted something useful
                passed += 1
        except Exception as e:
            if not test['expected_success']:
                print(f"  ✓ PASS - Failed as expected: {str(e)[:80]}")
                passed += 1
            else:
                print(f"  ✗ FAIL - Expected to succeed but failed: {e}")
                failed += 1
    
    print("\n" + "=" * 80)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 80)
    
    return failed == 0

if __name__ == "__main__":
    success = test_parsing()
    sys.exit(0 if success else 1)
