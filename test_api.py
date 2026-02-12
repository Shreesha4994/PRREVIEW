#!/usr/bin/env python3
"""Test script for PR Security Reviewer API."""

import requests
import json
from tests.vulnerable_samples import VULNERABLE_SAMPLES


def test_health(base_url: str):
    """Test health endpoint."""
    print("🏥 Testing health endpoint...")
    response = requests.get(f"{base_url}/health")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Health check passed")
        print(f"   Status: {data['status']}")
        print(f"   Vertex AI: {data['vertex_ai_configured']}")
    else:
        print(f"❌ Health check failed: {response.status_code}")
    
    print()


def test_vulnerability_detection(base_url: str, sample_name: str):
    """Test vulnerability detection with a sample."""
    print(f"🔍 Testing with sample: {sample_name}")
    
    sample = VULNERABLE_SAMPLES[sample_name]
    
    payload = {
        "code": sample["code"],
        "language": sample["language"],
        "filename": f"test_{sample_name}.py"
    }
    
    print(f"   Description: {sample['description']}")
    print(f"   Sending request to /api/v1/review...")
    
    try:
        response = requests.post(
            f"{base_url}/api/v1/review",
            json=payload,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"✅ Analysis complete")
            print(f"   Vulnerabilities found: {data['vulnerabilities_found']}")
            print(f"   Analysis time: {data['analysis_time_ms']:.2f}ms")
            
            if data['vulnerabilities_found'] > 0:
                print(f"\n   📋 Vulnerabilities:")
                for i, vuln in enumerate(data['vulnerabilities'], 1):
                    print(f"      {i}. {vuln['type']} (Line {vuln.get('line_number', 'N/A')})")
                    print(f"         Severity: {vuln['severity']}")
                    print(f"         {vuln['description']}")
                
                if data.get('secure_code'):
                    print(f"\n   🔧 Secure code generated:")
                    print(f"      {len(data['secure_code'])} characters")
                    
                if data.get('validation'):
                    val = data['validation']
                    print(f"\n   ✓ Validation:")
                    print(f"      Valid: {val['is_valid']}")
                    print(f"      Can execute: {val['can_execute']}")
                    if val.get('errors'):
                        print(f"      Errors: {len(val['errors'])}")
            else:
                print(f"   ℹ️  No vulnerabilities detected")
        else:
            print(f"❌ Request failed: {response.status_code}")
            print(f"   {response.text}")
    
    except requests.exceptions.Timeout:
        print(f"❌ Request timed out")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()


def test_analyze_only(base_url: str):
    """Test analyze-only endpoint."""
    print("🔍 Testing analyze-only endpoint...")
    
    code = '''
import os
password = "secret123"
user_input = input()
os.system("rm -rf " + user_input)
'''
    
    payload = {
        "code": code,
        "language": "python"
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/v1/analyze-only",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Analysis complete")
            print(f"   Vulnerabilities found: {data['vulnerabilities_found']}")
        else:
            print(f"❌ Request failed: {response.status_code}")
    
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()


def main():
    """Run all tests."""
    import sys
    
    # Get base URL from command line or use default
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    
    print("=" * 60)
    print("PR Security Reviewer - API Tests")
    print("=" * 60)
    print(f"Base URL: {base_url}\n")
    
    # Test health
    test_health(base_url)
    
    # Test with different vulnerability samples
    samples_to_test = [
        "hardcoded_credentials",
        "sql_injection",
        "command_injection"
    ]
    
    for sample_name in samples_to_test:
        test_vulnerability_detection(base_url, sample_name)
    
    # Test analyze-only endpoint
    test_analyze_only(base_url)
    
    print("=" * 60)
    print("✅ All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()