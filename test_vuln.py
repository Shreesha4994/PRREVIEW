# This file contains intentional security vulnerabilities for testing the PR Security Reviewer

# Vulnerability 1: Hardcoded API Key (CRITICAL)
API_KEY = "sk-1234567890abcdef"

# Vulnerability 2: Hardcoded Password (CRITICAL)
password = "MySecret123"
db_password = "SuperSecret456"

# Vulnerability 3: SQL Injection (HIGH)
import sqlite3

def get_user(username):
    """Vulnerable function - SQL Injection"""
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    # String concatenation in SQL query - VULNERABLE!
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cursor.execute(query)
    return cursor.fetchone()

def delete_user(user_id):
    """Another SQL Injection vulnerability"""
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    query = f"DELETE FROM users WHERE id = {user_id}"  # F-string concatenation - VULNERABLE!
    cursor.execute(query)
    conn.commit()

# Vulnerability 4: Command Injection (CRITICAL)
import os

def backup_file(filename):
    """Vulnerable to command injection"""
    # Using shell=True with user input - VULNERABLE!
    os.system(f"tar -czf backup.tar.gz {filename}")

# Vulnerability 5: Path Traversal (HIGH)
def read_file(filename):
    """Vulnerable to path traversal"""
    # No path validation - VULNERABLE!
    with open(f"/var/data/{filename}", 'r') as f:
        return f.read()

# This file intentionally contains 8+ security vulnerabilities for testing purposes
# The PR Security Reviewer should detect all of them automatically