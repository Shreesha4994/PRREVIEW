"""Remediation Agent for generating secure code fixes."""

from typing import List, Dict, Any
from agents.base_agent import BaseAgent
from models.schemas import VulnerabilityDetail, SecureCodeSuggestion


class RemediationAgent(BaseAgent):
    """Agent responsible for generating secure code fixes."""
    
    INSTRUCTIONS = """You are a security remediation expert specializing in fixing vulnerable code.
Your role is to:
1. Take vulnerable code snippets and rewrite them securely
2. Ensure all security issues are properly addressed
3. Follow secure coding best practices for the target language
4. Maintain code functionality while fixing security issues
5. Generate clean, production-ready code that compiles and runs

CRITICAL: You must output COMPLETE, EXECUTABLE CODE, not just descriptions or explanations.
The code you generate must be syntactically correct and ready to use.

Follow these principles:
- Use environment variables for secrets
- Use parameterized queries for SQL
- Sanitize all user inputs
- Use secure cryptographic libraries
- Implement proper error handling
- Add security-focused comments"""
    
    def __init__(self):
        """Initialize the Remediation Agent."""
        super().__init__(role="remediator", instructions=self.INSTRUCTIONS)
    
    def generate_secure_code(
        self,
        code: str,
        vulnerabilities: List[VulnerabilityDetail],
        language: str = "python"
    ) -> Dict[str, Any]:
        """
        Generate secure version of vulnerable code.
        
        Args:
            code: Original vulnerable code
            vulnerabilities: List of detected vulnerabilities
            language: Programming language
            
        Returns:
            Dictionary with secure code and suggestions
        """
        if not vulnerabilities:
            return {
                "secure_code": code,
                "suggestions": [],
                "message": "No vulnerabilities found to fix"
            }
        
        # Build vulnerability context
        vuln_context = self._build_vulnerability_context(vulnerabilities)
        
        # Generate complete secure code
        secure_code = self._generate_complete_fix(code, vuln_context, language)
        
        # Generate line-by-line suggestions
        suggestions = self._generate_suggestions(code, vulnerabilities, language)
        
        return {
            "secure_code": secure_code,
            "suggestions": suggestions,
            "message": f"Fixed {len(vulnerabilities)} vulnerability(ies)"
        }
    
    def _build_vulnerability_context(
        self,
        vulnerabilities: List[VulnerabilityDetail]
    ) -> str:
        """Build context from vulnerabilities."""
        context_parts = []
        
        for i, vuln in enumerate(vulnerabilities, 1):
            context_parts.append(
                f"{i}. {vuln.type.upper()} (Line {vuln.line_number})\n"
                f"   Description: {vuln.description}\n"
                f"   Vulnerable Code: {vuln.vulnerable_code}\n"
                f"   Fix: {vuln.remediation}"
            )
        
        return "\n\n".join(context_parts)
    
    def _generate_complete_fix(
        self,
        code: str,
        vuln_context: str,
        language: str
    ) -> str:
        """Generate complete secure version of the code."""
        prompt = f"""Fix ALL security vulnerabilities in this {language} code.

ORIGINAL VULNERABLE CODE:
```{language}
{code}
```

VULNERABILITIES TO FIX:
{vuln_context}

REQUIREMENTS:
1. Output ONLY the complete, fixed code - no explanations before or after
2. Fix ALL identified vulnerabilities
3. Maintain the original functionality
4. Ensure the code is syntactically correct and can compile/run
5. Add brief comments explaining security fixes
6. Follow {language} best practices

OUTPUT THE COMPLETE SECURE CODE NOW:"""
        
        try:
            response = self.generate_content(prompt)
            # Clean up the response to extract just the code
            return self._extract_code_from_response(response, language)
        except Exception as e:
            print(f"Error generating secure code: {e}")
            return code  # Return original if generation fails
    
    def _extract_code_from_response(self, response: str, language: str) -> str:
        """Extract code from AI response, removing markdown formatting."""
        # Remove markdown code blocks if present
        lines = response.strip().split('\n')
        
        # Check if response starts with code block marker
        if lines[0].startswith('```'):
            # Remove first and last lines (code block markers)
            if lines[-1].strip() == '```':
                return '\n'.join(lines[1:-1])
            else:
                return '\n'.join(lines[1:])
        
        return response.strip()
    
    def _generate_suggestions(
        self,
        code: str,
        vulnerabilities: List[VulnerabilityDetail],
        language: str
    ) -> List[SecureCodeSuggestion]:
        """Generate line-by-line secure code suggestions."""
        suggestions = []
        
        for vuln in vulnerabilities:
            suggestion = self._create_suggestion_for_vulnerability(
                vuln,
                language
            )
            if suggestion:
                suggestions.append(suggestion)
        
        return suggestions
    
    def _create_suggestion_for_vulnerability(
        self,
        vuln: VulnerabilityDetail,
        language: str
    ) -> SecureCodeSuggestion:
        """Create a secure code suggestion for a specific vulnerability."""
        prompt = f"""Generate a secure code replacement for this vulnerability.

Language: {language}
Vulnerability Type: {vuln.type}
Vulnerable Code:
```{language}
{vuln.vulnerable_code}
```

Generate:
1. The exact secure replacement code
2. A brief explanation of what was changed and why

Format your response as:
SECURE CODE:
[secure code here]

EXPLANATION:
[explanation here]"""
        
        try:
            response = self.generate_content(prompt)
            
            # Parse response
            parts = response.split('EXPLANATION:', 1)
            if len(parts) == 2:
                secure_code_part = parts[0].replace('SECURE CODE:', '').strip()
                explanation = parts[1].strip()
                
                # Extract code from markdown if present
                secure_code = self._extract_code_from_response(
                    secure_code_part,
                    language
                )
                
                return SecureCodeSuggestion(
                    original_code=vuln.vulnerable_code,
                    secure_code=secure_code,
                    explanation=explanation,
                    line_start=vuln.line_number,
                    line_end=vuln.line_number
                )
        except Exception as e:
            print(f"Error creating suggestion: {e}")
        
        return None
    
    def fix_specific_vulnerability(
        self,
        code_snippet: str,
        vuln_type: str,
        language: str = "python"
    ) -> str:
        """
        Fix a specific vulnerability type in a code snippet.
        
        Args:
            code_snippet: Vulnerable code snippet
            vuln_type: Type of vulnerability
            language: Programming language
            
        Returns:
            Secure version of the code
        """
        prompt = f"""Fix this {vuln_type} vulnerability in {language} code.

VULNERABLE CODE:
```{language}
{code_snippet}
```

Output ONLY the secure, fixed code. No explanations."""
        
        try:
            response = self.generate_content(prompt)
            return self._extract_code_from_response(response, language)
        except Exception as e:
            print(f"Error fixing vulnerability: {e}")
            return code_snippet