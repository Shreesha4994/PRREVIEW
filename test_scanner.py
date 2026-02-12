#!/usr/bin/env python3
"""Test the vulnerability scanner without requiring Vertex AI."""

import sys
sys.path.insert(0, '.')

from tools.vulnerability_scanner import VulnerabilityScanner
from tests.vulnerable_samples import VULNERABLE_SAMPLES

def test_scanner():
    """Test the vulnerability scanner with sample code."""
    print("=" * 70)
    print("PR Security Reviewer - Vulnerability Scanner Test")
    print("=" * 70)
    print()
    
    scanner = VulnerabilityScanner()
    
    # Test each sample
    for sample_name, sample_data in VULNERABLE_SAMPLES.items():
        print(f"📋 Testing: {sample_name}")
        print(f"   Description: {sample_data['description']}")
        print(f"   Language: {sample_data['language']}")
        
        # Scan the code
        vulnerabilities = scanner.scan_code(
            code=sample_data['code'],
            language=sample_data['language']
        )
        
        if vulnerabilities:
            print(f"   ✅ Found {len(vulnerabilities)} vulnerability(ies):")
            for i, vuln in enumerate(vulnerabilities, 1):
                print(f"      {i}. {vuln.type}")
                print(f"         Severity: {vuln.severity}")
                print(f"         Line: {vuln.line_number}")
                print(f"         Description: {vuln.description}")
                print(f"         CWE: {vuln.cwe_id}")
        else:
            print(f"   ⚠️  No vulnerabilities detected (may need AI analysis)")
        
        print()
    
    print("=" * 70)
    print("✅ Scanner test complete!")
    print("=" * 70)

if __name__ == "__main__":
    test_scanner()