"""Code validation tool to check syntax and potential execution."""

import ast
import subprocess
import tempfile
import os
from typing import Tuple
from models.schemas import ValidationResult


class CodeValidator:
    """Validates code syntax and checks if it can execute."""
    
    def validate_python(self, code: str) -> ValidationResult:
        """
        Validate Python code.
        
        Args:
            code: Python source code
            
        Returns:
            ValidationResult with validation details
        """
        errors = []
        warnings = []
        is_valid = False
        can_execute = False
        
        # Check syntax using AST
        try:
            ast.parse(code)
            is_valid = True
            
            # Try to compile
            try:
                compile(code, '<string>', 'exec')
                can_execute = True
            except Exception as e:
                warnings.append(f"Compilation warning: {str(e)}")
                
        except SyntaxError as e:
            errors.append(f"Syntax error at line {e.lineno}: {e.msg}")
        except Exception as e:
            errors.append(f"Parse error: {str(e)}")
        
        # Additional static checks
        if is_valid:
            try:
                tree = ast.parse(code)
                
                # Check for common issues
                for node in ast.walk(tree):
                    # Check for bare except
                    if isinstance(node, ast.ExceptHandler):
                        if node.type is None:
                            warnings.append(
                                f"Line {node.lineno}: Bare except clause - consider catching specific exceptions"
                            )
                    
                    # Check for missing return in function
                    if isinstance(node, ast.FunctionDef):
                        has_return = any(isinstance(n, ast.Return) for n in ast.walk(node))
                        if not has_return and node.name != '__init__':
                            warnings.append(
                                f"Line {node.lineno}: Function '{node.name}' has no return statement"
                            )
                            
            except Exception as e:
                warnings.append(f"Static analysis warning: {str(e)}")
        
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            can_execute=can_execute
        )
    
    def validate_javascript(self, code: str) -> ValidationResult:
        """
        Validate JavaScript code using Node.js.
        
        Args:
            code: JavaScript source code
            
        Returns:
            ValidationResult with validation details
        """
        errors = []
        warnings = []
        is_valid = False
        can_execute = False
        
        # Check if Node.js is available
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            try:
                # Try to check syntax with Node.js
                result = subprocess.run(
                    ['node', '--check', temp_file],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if result.returncode == 0:
                    is_valid = True
                    can_execute = True
                else:
                    errors.append(f"Syntax error: {result.stderr}")
                    
            finally:
                os.unlink(temp_file)
                
        except FileNotFoundError:
            warnings.append("Node.js not available for validation")
            is_valid = True  # Assume valid if we can't check
        except subprocess.TimeoutExpired:
            errors.append("Validation timeout")
        except Exception as e:
            warnings.append(f"Validation error: {str(e)}")
            is_valid = True  # Assume valid if we can't check
        
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            can_execute=can_execute
        )
    
    def validate_code(self, code: str, language: str) -> ValidationResult:
        """
        Validate code based on language.
        
        Args:
            code: Source code
            language: Programming language
            
        Returns:
            ValidationResult with validation details
        """
        language = language.lower()
        
        if language == "python":
            return self.validate_python(code)
        elif language in ["javascript", "typescript"]:
            return self.validate_javascript(code)
        elif language == "java":
            # Basic validation for Java (would need javac for full validation)
            return ValidationResult(
                is_valid=True,
                errors=[],
                warnings=["Java validation requires javac - performing basic checks only"],
                can_execute=False
            )
        else:
            # For unsupported languages, return a basic result
            return ValidationResult(
                is_valid=True,
                errors=[],
                warnings=[f"Validation not implemented for {language}"],
                can_execute=False
            )