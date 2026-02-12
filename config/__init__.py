"""Configuration module for PR Security Reviewer."""

import os
import json
from pathlib import Path
from typing import Dict, Any

# Load security rules
CONFIG_DIR = Path(__file__).parent
SECURITY_RULES_PATH = CONFIG_DIR / "security_rules.json"

def load_security_rules() -> Dict[str, Any]:
    """Load security rules from JSON file."""
    with open(SECURITY_RULES_PATH, 'r') as f:
        return json.load(f)

SECURITY_RULES = load_security_rules()