"""Sample vulnerable code snippets for testing."""

VULNERABLE_SAMPLES = {
    "hardcoded_credentials": {
        "language": "python",
        "code": '''
import requests

# Hardcoded API credentials
API_KEY = "sk-1234567890abcdefghijklmnopqrstuvwxyz"
DATABASE_PASSWORD = "MySecretPassword123!"

def connect_to_api():
    """Connect to external API with hardcoded credentials."""
    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }
    response = requests.get("https://api.example.com/data", headers=headers)
    return response.json()

def connect_to_database():
    """Connect to database with hardcoded password."""
    import psycopg2
    conn = psycopg2.connect(
        host="localhost",
        database="mydb",
        user="admin",
        password=DATABASE_PASSWORD
    )
    return conn
''',
        "description": "Contains hardcoded API key and database password"
    },
    
    "sql_injection": {
        "language": "python",
        "code": '''
import sqlite3

def get_user_data(user_id):
    """Fetch user data - VULNERABLE to SQL injection."""
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    
    # Vulnerable: String concatenation in SQL query
    query = "SELECT * FROM users WHERE id = '" + user_id + "'"
    cursor.execute(query)
    
    result = cursor.fetchone()
    conn.close()
    return result

def search_users(search_term):
    """Search users - VULNERABLE to SQL injection."""
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    
    # Vulnerable: f-string in SQL query
    query = f"SELECT * FROM users WHERE name LIKE '%{search_term}%'"
    cursor.execute(query)
    
    results = cursor.fetchall()
    conn.close()
    return results
''',
        "description": "SQL injection vulnerabilities in database queries"
    },
    
    "command_injection": {
        "language": "python",
        "code": '''
import os
import subprocess

def ping_host(hostname):
    """Ping a host - VULNERABLE to command injection."""
    # Vulnerable: Using os.system with user input
    os.system(f"ping -c 4 {hostname}")

def process_file(filename):
    """Process a file - VULNERABLE to command injection."""
    # Vulnerable: subprocess with shell=True
    subprocess.run(f"cat {filename} | grep 'important'", shell=True)

def compress_file(file_path):
    """Compress a file - VULNERABLE."""
    # Vulnerable: String concatenation with subprocess
    command = "tar -czf archive.tar.gz " + file_path
    os.system(command)
''',
        "description": "Command injection vulnerabilities in system calls"
    },
    
    "path_traversal": {
        "language": "python",
        "code": '''
def read_file(filename):
    """Read file - VULNERABLE to path traversal."""
    # Vulnerable: No path validation
    file_path = "/var/www/uploads/" + filename
    with open(file_path, 'r') as f:
        content = f.read()
    return content

def save_user_file(filename, content):
    """Save user file - VULNERABLE to path traversal."""
    # Vulnerable: User-controlled path
    base_dir = "/tmp/uploads"
    full_path = base_dir + "/" + filename
    with open(full_path, 'w') as f:
        f.write(content)
''',
        "description": "Path traversal vulnerabilities allowing directory access"
    },
    
    "insecure_crypto": {
        "language": "python",
        "code": '''
import hashlib
from Crypto.Cipher import AES
from Crypto import Random

def hash_password(password):
    """Hash password - VULNERABLE: Uses weak MD5."""
    return hashlib.md5(password.encode()).hexdigest()

def encrypt_data(data, key):
    """Encrypt data - VULNERABLE: Uses insecure ECB mode."""
    cipher = AES.new(key, AES.MODE_ECB)
    padded_data = data + (16 - len(data) % 16) * ' '
    encrypted = cipher.encrypt(padded_data.encode())
    return encrypted

def verify_password(password, stored_hash):
    """Verify password - VULNERABLE: Uses SHA1."""
    hashed = hashlib.sha1(password.encode()).hexdigest()
    return hashed == stored_hash
''',
        "description": "Weak cryptographic algorithms (MD5, SHA1, ECB mode)"
    },
    
    "dangerous_functions": {
        "language": "python",
        "code": '''
def execute_user_code(user_input):
    """Execute user-provided code - EXTREMELY DANGEROUS."""
    # Vulnerable: Using eval with user input
    result = eval(user_input)
    return result

def load_config(config_string):
    """Load configuration - VULNERABLE."""
    # Vulnerable: Using exec
    exec(config_string)

def calculate(expression):
    """Calculate mathematical expression - VULNERABLE."""
    # Vulnerable: eval on user input
    return eval(expression)
''',
        "description": "Use of dangerous functions eval() and exec()"
    },
    
    "mixed_vulnerabilities": {
        "language": "python",
        "code": '''
import os
import sqlite3
import hashlib

# Hardcoded credentials
DB_PASSWORD = "admin123"
API_SECRET = "sk-prod-1234567890"

class UserManager:
    def __init__(self):
        self.db_conn = sqlite3.connect('users.db')
        
    def authenticate(self, username, password):
        """Authenticate user - Multiple vulnerabilities."""
        # Vulnerable: SQL injection
        query = f"SELECT * FROM users WHERE username='{username}'"
        cursor = self.db_conn.cursor()
        cursor.execute(query)
        user = cursor.fetchone()
        
        if user:
            # Vulnerable: Weak hash (MD5)
            password_hash = hashlib.md5(password.encode()).hexdigest()
            return password_hash == user[2]
        return False
    
    def delete_user_files(self, user_id):
        """Delete user files - Command injection."""
        # Vulnerable: Command injection
        os.system(f"rm -rf /tmp/user_{user_id}/*")
''',
        "description": "Multiple vulnerabilities in authentication system"
    }
}


def get_sample(sample_name: str) -> dict:
    """Get a vulnerable code sample by name."""
    return VULNERABLE_SAMPLES.get(sample_name)


def get_all_samples() -> dict:
    """Get all vulnerable code samples."""
    return VULNERABLE_SAMPLES