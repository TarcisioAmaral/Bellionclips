"""
Test JSON parsing logic with various malformed outputs
"""
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.append(str(PROJECT_ROOT))

from services.analysis import AnalysisService

# Test cases with various malformed JSON outputs
test_cases = [
    {
        "name": "Newline before JSON array",
        "input": '\n    [\n  {"title": "Test", "start_time": 10}\n]',
        "expected_success": True
    },
    {
        "name": "Text before JSON",
        "input": 'Here are the clips:\n[\n  {"title": "Test", "start_time": 10}\n]',
        "expected_success": True
    },
    {
        "name": "Markdown code block",
        "input": '```json\n[\n  {"title": "Test", "start_time": 10}\n]\n```',
        "expected_success": True
    },
    {
        "name": "Text after JSON",
        "input": '[\n  {"title": "Test", "start_time": 10}\n]\nThese are the best clips.',
        "expected_success": True
    },
    {
        "name": "Nested dict with clips key",
        "input": '{"viral_clips": [{"title": "Test", "start_time": 10}]}',
        "expected_success": True
    },
    {
        "name": "Invalid JSON",
        "input": 'This is not JSON at all',
        "expected_success": False
    }
]

def test_parsing():
    service = AnalysisService()
    
    print("=" * 80)
    print("TESTING JSON PARSING LOGIC")
    print("=" * 80)
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test['name']}")
        print(f"Input (first 100 chars): {test['input'][:100]}")
        
        try:
            result = service._parse_crew_output(test['input'])
            if test['expected_success']:
                print(f"  ✓ PASS - Successfully parsed {len(result)} clips")
                passed += 1
            else:
                print(f"  ✗ FAIL - Expected to fail but succeeded")
                failed += 1
        except Exception as e:
            if not test['expected_success']:
                print(f"  ✓ PASS - Failed as expected: {str(e)[:50]}")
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
