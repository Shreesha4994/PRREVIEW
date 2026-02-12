"""Analyzer Agent for detecting security vulnerabilities."""

from typing import List, Dict, Any
from agents.base_agent import BaseAgent
from tools.vulnerability_scanner import VulnerabilityScanner
from models.schemas import VulnerabilityDetail


class AnalyzerAgent(BaseAgent):
    """Agent responsible for analyzing code and detecting vulnerabilities."""
    
    INSTRUCTIONS = """You are a security expert analyzing code for vulnerabilities.
Your role is to:
1. Analyze the provided code for security vulnerabilities
2. Identify specific security issues like SQL injection, hardcoded credentials, command injection, etc.
3. Provide detailed explanations of each vulnerability found
4. Assess the severity of each vulnerability
5. Suggest specific remediation strategies

Be thorough but concise. Focus on actionable security issues.
Always provide line numbers and specific code snippets when identifying vulnerabilities."""
    
    def __init__(self):
        """Initialize the Analyzer Agent."""
        super().__init__(role="analyzer", instructions=self.INSTRUCTIONS)
        self.scanner = VulnerabilityScanner()
    
    def analyze_code(
        self,
        code: str,
        language: str = "python",
        filename: str = None
    ) -> Dict[str, Any]:
        """
        Analyze code for vulnerabilities.
        
        Args:
            code: Source code to analyze
            language: Programming language
            filename: Optional filename for context
            
        Returns:
            Dictionary containing analysis results
        """
        # Step 1: Pattern-based scanning
        vulnerabilities = self.scanner.scan_code(code, language)
        
        # Step 2: AI-enhanced analysis
        if vulnerabilities:
            ai_analysis = self._enhance_with_ai(code, vulnerabilities, language, filename)
        else:
            # Even if no patterns matched, do AI analysis
            ai_analysis = self._analyze_with_ai(code, language, filename)
            vulnerabilities = ai_analysis.get("vulnerabilities", [])
        
        return {
            "vulnerabilities": vulnerabilities,
            "ai_insights": ai_analysis,
            "total_found": len(vulnerabilities)
        }
    
    def _enhance_with_ai(
        self,
        code: str,
        vulnerabilities: List[VulnerabilityDetail],
        language: str,
        filename: str = None
    ) -> Dict[str, Any]:
        """Enhance vulnerability detection with AI analysis."""
        vuln_summary = "\n".join([
            f"- {v.type}: {v.description} (Line {v.line_number})"
            for v in vulnerabilities
        ])
        
        prompt = f"""Analyze this {language} code for security vulnerabilities.

{"Filename: " + filename if filename else ""}

Code:
```{language}
{code}
```

Pattern-based scan found these issues:
{vuln_summary}

Please:
1. Validate these findings
2. Identify any additional security concerns not caught by patterns
3. Provide context-aware security insights
4. Suggest specific fixes for each issue

Focus on practical security issues that could be exploited."""
        
        try:
            response = self.generate_content(prompt)
            return {
                "ai_analysis": response,
                "vulnerabilities": vulnerabilities
            }
        except Exception as e:
            print(f"AI enhancement error: {e}")
            return {"vulnerabilities": vulnerabilities}
    
    def _analyze_with_ai(
        self,
        code: str,
        language: str,
        filename: str = None
    ) -> Dict[str, Any]:
        """Perform AI-only analysis when no patterns matched."""
        prompt = f"""Analyze this {language} code for security vulnerabilities.

{"Filename: " + filename if filename else ""}

Code:
```{language}
{code}
```

Perform a comprehensive security analysis:
1. Check for common vulnerabilities (SQL injection, XSS, hardcoded secrets, etc.)
2. Identify insecure coding patterns
3. Look for authentication/authorization issues
4. Check for input validation problems
5. Identify any other security concerns

Provide specific findings with line numbers if possible."""
        
        try:
            response = self.generate_content(prompt)
            return {
                "ai_analysis": response,
                "vulnerabilities": []
            }
        except Exception as e:
            print(f"AI analysis error: {e}")
            return {"vulnerabilities": []}
    
    def explain_vulnerability(self, vulnerability: VulnerabilityDetail) -> str:
        """
        Get detailed explanation of a vulnerability.
        
        Args:
            vulnerability: Vulnerability to explain
            
        Returns:
            Detailed explanation
        """
        prompt = f"""Explain this security vulnerability in detail:

Type: {vulnerability.type}
Severity: {vulnerability.severity}
Description: {vulnerability.description}
Vulnerable Code:
```
{vulnerability.vulnerable_code}
```

Provide:
1. What makes this code vulnerable
2. How it could be exploited
3. Real-world attack scenarios
4. Specific remediation steps"""
        
        try:
            return self.generate_content(prompt)
        except Exception as e:
            return f"Error getting explanation: {e}"