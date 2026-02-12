"""Validator Agent for verifying secure code fixes."""

from typing import Dict, Any
from agents.base_agent import BaseAgent
from tools.code_validator import CodeValidator
from models.schemas import ValidationResult


class ValidatorAgent(BaseAgent):
    """Agent responsible for validating fixed code."""
    
    INSTRUCTIONS = """You are a code validation expert specializing in security and quality assurance.
Your role is to:
1. Validate that security fixes are properly implemented
2. Ensure code is syntactically correct and can compile/execute
3. Verify that no new issues were introduced during remediation
4. Check that original functionality is maintained
5. Provide feedback on code quality and security posture

Be thorough in your validation and provide specific feedback."""
    
    def __init__(self):
        """Initialize the Validator Agent."""
        super().__init__(role="validator", instructions=self.INSTRUCTIONS)
        self.code_validator = CodeValidator()
    
    def validate_secure_code(
        self,
        original_code: str,
        secure_code: str,
        language: str = "python"
    ) -> Dict[str, Any]:
        """
        Validate secure code fixes.
        
        Args:
            original_code: Original vulnerable code
            secure_code: Fixed secure code
            language: Programming language
            
        Returns:
            Dictionary with validation results
        """
        # Step 1: Syntax validation
        syntax_validation = self.code_validator.validate_code(secure_code, language)
        
        # Step 2: AI-based security validation
        security_validation = self._validate_security_fixes(
            original_code,
            secure_code,
            language
        )
        
        # Step 3: Functionality check
        functionality_check = self._check_functionality_preservation(
            original_code,
            secure_code,
            language
        )
        
        return {
            "syntax_validation": syntax_validation,
            "security_validation": security_validation,
            "functionality_check": functionality_check,
            "overall_status": self._determine_overall_status(
                syntax_validation,
                security_validation
            )
        }
    
    def _validate_security_fixes(
        self,
        original_code: str,
        secure_code: str,
        language: str
    ) -> Dict[str, Any]:
        """Validate that security issues were properly fixed."""
        prompt = f"""Validate that security vulnerabilities were properly fixed in this code.

ORIGINAL VULNERABLE CODE:
```{language}
{original_code}
```

FIXED SECURE CODE:
```{language}
{secure_code}
```

Analyze:
1. Were all security vulnerabilities addressed?
2. Are the fixes implemented correctly?
3. Were any new vulnerabilities introduced?
4. Does the code follow security best practices?
5. Are there any remaining security concerns?

Provide a detailed assessment."""
        
        try:
            response = self.generate_content(prompt)
            return {
                "assessment": response,
                "passed": self._check_if_secure(response)
            }
        except Exception as e:
            return {
                "assessment": f"Error during validation: {e}",
                "passed": False
            }
    
    def _check_functionality_preservation(
        self,
        original_code: str,
        secure_code: str,
        language: str
    ) -> Dict[str, Any]:
        """Check if original functionality was preserved."""
        prompt = f"""Analyze if the original functionality was preserved in the secure code.

ORIGINAL CODE:
```{language}
{original_code}
```

SECURE CODE:
```{language}
{secure_code}
```

Determine:
1. Is the core functionality intact?
2. Were any features removed or broken?
3. Are the inputs/outputs the same?
4. Would this be a drop-in replacement?

Provide a clear yes/no answer with explanation."""
        
        try:
            response = self.generate_content(prompt)
            return {
                "assessment": response,
                "preserved": "yes" in response.lower()[:200]  # Check first part of response
            }
        except Exception as e:
            return {
                "assessment": f"Error checking functionality: {e}",
                "preserved": False
            }
    
    def _check_if_secure(self, assessment: str) -> bool:
        """Determine if code is secure based on assessment."""
        assessment_lower = assessment.lower()
        
        # Look for positive indicators
        positive_indicators = [
            "all vulnerabilities addressed",
            "properly fixed",
            "secure",
            "no remaining concerns",
            "correctly implemented"
        ]
        
        # Look for negative indicators
        negative_indicators = [
            "not fixed",
            "still vulnerable",
            "new vulnerability",
            "security concern remains",
            "incorrectly implemented"
        ]
        
        positive_count = sum(1 for phrase in positive_indicators if phrase in assessment_lower)
        negative_count = sum(1 for phrase in negative_indicators if phrase in assessment_lower)
        
        return positive_count > negative_count
    
    def _determine_overall_status(
        self,
        syntax_validation: ValidationResult,
        security_validation: Dict[str, Any]
    ) -> str:
        """Determine overall validation status."""
        if not syntax_validation.is_valid:
            return "FAILED - Syntax errors"
        
        if not security_validation.get("passed", False):
            return "FAILED - Security issues remain"
        
        if syntax_validation.errors:
            return "FAILED - Validation errors"
        
        if syntax_validation.warnings:
            return "PASSED WITH WARNINGS"
        
        return "PASSED"
    
    def quick_validate(self, code: str, language: str = "python") -> ValidationResult:
        """
        Quick syntax validation only.
        
        Args:
            code: Code to validate
            language: Programming language
            
        Returns:
            ValidationResult
        """
        return self.code_validator.validate_code(code, language)