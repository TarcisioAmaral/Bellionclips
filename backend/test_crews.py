"""
Test script to verify ViralCutsCrew and SeoCrew execution and output parsing.
"""
import sys
import os
from pathlib import Path
import json

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from projeto_cortes.src.viral_cuts.crew import ViralCutsCrew, SeoCrew

# Sample transcript for testing
SAMPLE_TRANSCRIPT = """
Hoje eu vou ensinar voce como criar um negocio online lucrativo do zero.
Primeiro, voce precisa entender que o mercado digital esta crescendo exponencialmente.
Segundo, voce precisa escolher um nicho especifico onde voce tem conhecimento.
Terceiro, crie conteudo de valor que realmente ajude as pessoas.
E por ultimo, seja consistente. A consistencia e a chave para o sucesso a longo prazo.
"""

def test_viral_crew():
    print("=" * 80)
    print("TESTING VIRALCUTSCREW")
    print("=" * 80)
    
    try:
        print("\n1. Initializing ViralCutsCrew...")
        crew_instance = ViralCutsCrew()
        print("   ✓ ViralCutsCrew initialized")
        
        print("\n2. Creating crew...")
        crew = crew_instance.crew()
        print(f"   ✓ Crew created with {len(crew.agents)} agent(s) and {len(crew.tasks)} task(s)")
        
        print("\n3. Executing crew with sample transcript...")
        inputs = {
            'transcript': SAMPLE_TRANSCRIPT,
            'clip_duration_min': 30,
            'clip_duration_max': 90
        }
        
        result = crew.kickoff(inputs=inputs)
        print(f"   ✓ Crew execution completed")
        print(f"\n4. Raw output (first 500 chars):\n{str(result)[:500]}")
        
        # Try to parse as JSON
        print("\n5. Attempting to parse output as JSON...")
        result_str = str(result).strip()
        
        # Try to find JSON in the output
        json_start = -1
        for i, char in enumerate(result_str):
            if char in '[{':
                json_start = i
                break
        
        if json_start >= 0:
            result_str = result_str[json_start:]
            
            # Find matching bracket
            if result_str.startswith('['):
                bracket_count = 0
                json_end = -1
                for i, char in enumerate(result_str):
                    if char == '[':
                        bracket_count += 1
                    elif char == ']':
                        bracket_count -= 1
                        if bracket_count == 0:
                            json_end = i + 1
                            break
                if json_end > 0:
                    result_str = result_str[:json_end]
            
            try:
                data = json.loads(result_str)
                print(f"   ✓ Successfully parsed JSON!")
                print(f"   ✓ Type: {type(data)}")
                if isinstance(data, list):
                    print(f"   ✓ Found {len(data)} clips")
                    if data:
                        print(f"\n   First clip keys: {list(data[0].keys())}")
                elif isinstance(data, dict):
                    print(f"   ✓ Dict keys: {list(data.keys())}")
                return True
            except json.JSONDecodeError as e:
                print(f"   ✗ JSON parsing failed: {e}")
                print(f"   ✗ Error at line {e.lineno}, column {e.colno}")
                print(f"   ✗ Attempted to parse:\n{result_str[:500]}")
                return False
        else:
            print(f"   ✗ No JSON found in output")
            return False
            
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_seo_crew():
    print("\n" + "=" * 80)
    print("TESTING SEOCREW")
    print("=" * 80)
    
    try:
        print("\n1. Initializing SeoCrew...")
        crew_instance = SeoCrew()
        print("   ✓ SeoCrew initialized")
        
        print("\n2. Creating crew...")
        crew = crew_instance.crew()
        print(f"   ✓ Crew created with {len(crew.agents)} agent(s) and {len(crew.tasks)} task(s)")
        
        print("\n3. Executing crew with sample clip...")
        inputs = {
            'clip_transcript': "Hoje eu vou ensinar voce como criar um negocio online lucrativo do zero."
        }
        
        result = crew.kickoff(inputs=inputs)
        print(f"   ✓ Crew execution completed")
        print(f"\n4. Raw output:\n{str(result)}")
        
        return True
            
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    viral_success = test_viral_crew()
    seo_success = test_seo_crew()
    
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"ViralCutsCrew: {'✓ PASSED' if viral_success else '✗ FAILED'}")
    print(f"SeoCrew: {'✓ PASSED' if seo_success else '✗ FAILED'}")
    
    if viral_success and seo_success:
        print("\n🎉 ALL TESTS PASSED!")
        sys.exit(0)
    else:
        print("\n❌ SOME TESTS FAILED")
        sys.exit(1)
