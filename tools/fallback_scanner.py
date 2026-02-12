"""Fallback scanner that works without ADK agents."""

from typing import List, Dict
from models.schemas import VulnerabilityDetail
from tools.vulnerability_scanner import VulnerabilityScanner


class FallbackScanner:
    """Pattern-based scanner that doesn't require ADK agents."""
    
    def __init__(self):
        """Initialize the fallback scanner."""
        self.scanner = VulnerabilityScanner()
    
    def analyze_code(self, code: str, language: str = "python", filename: str = "unknown") -> Dict:
        """
        Analyze code using pattern-based detection only.
        
        Args:
            code: Source code to analyze
            language: Programming language
            filename: Name of the file
            
        Returns:
            Dictionary with vulnerabilities and analysis results
        """
        # Use pattern-based scanner
        vulnerabilities = self.scanner.scan_code(code, language)
        
        return {
            "vulnerabilities": vulnerabilities,
            "analysis_method": "pattern-based",
            "ai_insights": {
                "method": "rule-based pattern matching",
                "confidence": "high" if vulnerabilities else "n/a"
            }
        }
    
    def generate_secure_code(self, code: str, vulnerabilities: List[VulnerabilityDetail], language: str = "python") -> Dict:
        """
        Generate basic suggestions for fixing vulnerabilities.
        
        Args:
            code: Original vulnerable code
            vulnerabilities: List of detected vulnerabilities
            language: Programming language
            
        Returns:
            Dictionary with suggestions
        """
        suggestions = []
        
        for vuln in vulnerabilities:
            if vuln.type == "SQL_INJECTION":
                suggestions.append("Use parameterized queries or prepared statements")
                suggestions.append("Use an ORM library like SQLAlchemy")
            elif vuln.type == "HARDCODED_CREDENTIALS":
                suggestions.append("Move credentials to environment variables")
                suggestions.append("Use a secrets management service")
            elif vuln.type == "COMMAND_INJECTION":
                suggestions.append("Use subprocess with shell=False")
                suggestions.append("Validate and sanitize all user inputs")
            elif vuln.type == "PATH_TRAVERSAL":
                suggestions.append("Use os.path.abspath() to resolve paths")
                suggestions.append("Validate paths against a whitelist")
            elif vuln.type == "XSS":
                suggestions.append("Escape HTML output")
                suggestions.append("Use template engines with auto-escaping")
        
        # Remove duplicates
        suggestions = list(set(suggestions))
        
        return {
            "secure_code": None,  # Pattern-based scanner doesn't generate code
            "suggestions": suggestions,
            "method": "rule-based recommendations"
        }