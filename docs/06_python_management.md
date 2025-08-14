# Python Management API

## Overview

The Python Management API provides comprehensive tools for managing your self-hosted Convex instance, including data seeding, file uploads, monitoring, and administrative operations. All tools automatically load configuration from the Docker environment.

## 🐍 Setup and Configuration

### Installation with uv

```bash
cd python-management

# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment and install dependencies
uv venv
uv pip install -r requirements.txt

# Or run directly with uv
uv run python convex_manager.py
```

### Project Structure

```
python-management/
├── convex_manager.py       # Core management client
├── examples.py             # Usage examples
├── seed_doctors.py         # Create doctor profiles
├── upload_100_files.py     # Bulk file upload
├── monitor_schedules.py    # Monitor cron/scheduled functions
├── test_schedules.py       # Test scheduling
├── create_permanent_schedules.py  # Create permanent schedules
├── pyproject.toml          # Project configuration
├── requirements.txt        # Dependencies
└── .env                   # NOT USED - loads from parent
```

## 🔧 Core Manager Class

### ConvexManager Implementation

```python
# convex_manager.py
import os
import requests
from pathlib import Path
from dotenv import load_dotenv
from typing import Dict, Any, Optional
import json

class ConvexManager:
    """
    Convex Management API Client
    Automatically loads configuration from parent .env file
    """
    
    def __init__(self, admin_key: Optional[str] = None, url: Optional[str] = None):
        # Load from parent .env (Docker configuration)
        parent_env_path = Path(__file__).parent.parent / '.env'
        if parent_env_path.exists():
            load_dotenv(parent_env_path)
            print(f"✅ Loaded configuration from {parent_env_path}")
        
        # Use provided values or load from environment
        self.admin_key = admin_key or os.getenv('ADMIN_KEY')
        self.url = url or os.getenv('CONVEX_URL', 'http://127.0.0.1:3210')
        
        if not self.admin_key:
            raise ValueError("Admin key not found. Check parent .env file")
        
        self.headers = {
            'Convex-Client': 'python-management-1.0.0',
        }
        
        print(f"📡 Connected to Convex at {self.url}")
    
    def query(self, function_name: str, args: Dict[str, Any] = {}) -> Any:
        """Execute a query function"""
        response = requests.post(
            f"{self.url}/api/query",
            headers=self.headers,
            json={
                "path": function_name,
                "args": args,
                "adminKey": self.admin_key,
                "format": "json"
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Query failed: {response.text}")
        
        result = response.json()
        
        # Unwrap nested value if present
        if isinstance(result, dict) and 'value' in result:
            return result['value']
        
        return result
    
    def mutation(self, function_name: str, args: Dict[str, Any] = {}) -> Any:
        """Execute a mutation function"""
        response = requests.post(
            f"{self.url}/api/mutation",
            headers=self.headers,
            json={
                "path": function_name,
                "args": args,
                "adminKey": self.admin_key,
                "format": "json"
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Mutation failed: {response.text}")
        
        result = response.json()
        
        # Unwrap nested value if present
        if isinstance(result, dict) and 'value' in result:
            return result['value']
        
        return result
    
    def action(self, function_name: str, args: Dict[str, Any] = {}) -> Any:
        """Execute an action function"""
        response = requests.post(
            f"{self.url}/api/action",
            headers=self.headers,
            json={
                "path": function_name,
                "args": args,
                "adminKey": self.admin_key,
                "format": "json"
            }
        )
        
        if response.status_code != 200:
            raise Exception(f"Action failed: {response.text}")
        
        result = response.json()
        
        # Unwrap nested value if present
        if isinstance(result, dict) and 'value' in result:
            return result['value']
        
        return result
    
    def upload_file(self, upload_url: str, file_content: bytes, mime_type: str) -> str:
        """Upload file to storage"""
        response = requests.post(
            upload_url,
            headers={"Content-Type": mime_type},
            data=file_content
        )
        
        if response.status_code != 200:
            raise Exception(f"Upload failed: {response.text}")
        
        return response.json()["storageId"]
```

## 📊 Data Management

### Seeding Data

```python
# seed_doctors.py
from convex_manager import ConvexManager
from faker import Faker
import random

fake = Faker()
manager = ConvexManager()

def create_doctors(count=100):
    """Create doctor profiles with faker data"""
    
    specialties = [
        "Cardiology", "Neurology", "Pediatrics", "Orthopedics",
        "Dermatology", "Psychiatry", "Oncology", "Radiology",
        "Emergency Medicine", "Family Medicine", "Internal Medicine",
        "Surgery", "Anesthesiology", "Pathology", "Ophthalmology"
    ]
    
    hospitals = [
        "City General Hospital", "St. Mary's Medical Center",
        "University Hospital", "Regional Medical Center",
        "Memorial Hospital", "Children's Hospital",
        "Veterans Hospital", "Community Health Center"
    ]
    
    doctors_created = []
    
    for i in range(count):
        # Create user first
        user_data = {
            "email": fake.email(),
            "name": f"Dr. {fake.name()}",
            "phone": fake.phone_number(),
            "password": "demo1234"  # Default password
        }
        
        try:
            # Create user account
            user_result = manager.mutation("users:create", user_data)
            user_id = user_result["id"]
            
            # Create doctor profile
            doctor_data = {
                "userId": user_id,
                "licenseNumber": f"MD{fake.random_number(digits=8)}",
                "specialty": random.choice(specialties),
                "yearsOfExperience": random.randint(1, 30),
                "education": f"{fake.company()} Medical School",
                "certifications": [
                    f"Board Certified - {random.choice(specialties)}",
                    "ACLS Certified",
                    "BLS Certified"
                ],
                "languages": random.sample(
                    ["English", "Spanish", "French", "Mandarin", "Hindi"],
                    k=random.randint(1, 3)
                ),
                "hospitalAffiliation": random.choice(hospitals),
                "acceptingPatients": random.choice([True, False]),
                "consultationFee": random.randint(100, 500),
                "availability": {
                    "monday": "9:00 AM - 5:00 PM",
                    "tuesday": "9:00 AM - 5:00 PM",
                    "wednesday": "9:00 AM - 5:00 PM",
                    "thursday": "9:00 AM - 5:00 PM",
                    "friday": "9:00 AM - 3:00 PM"
                },
                "bio": fake.paragraph(nb_sentences=5),
                "rating": round(random.uniform(3.5, 5.0), 1),
                "reviewCount": random.randint(10, 500)
            }
            
            doctor_result = manager.mutation("doctors:create", doctor_data)
            
            doctors_created.append({
                "id": doctor_result["id"],
                "name": user_data["name"],
                "email": user_data["email"],
                "specialty": doctor_data["specialty"]
            })
            
            print(f"✅ Created doctor {i+1}/{count}: {user_data['name']}")
            
        except Exception as e:
            print(f"❌ Error creating doctor {i+1}: {e}")
    
    return doctors_created

if __name__ == "__main__":
    doctors = create_doctors(100)
    print(f"\n✅ Successfully created {len(doctors)} doctor profiles!")
```

### Bulk Operations

```python
# bulk_operations.py
from convex_manager import ConvexManager
from typing import List, Dict, Any
import csv
import json

manager = ConvexManager()

class BulkOperations:
    """Bulk data operations for Convex"""
    
    @staticmethod
    def import_csv(file_path: str, table: str, mapping: Dict[str, str]):
        """Import CSV data to Convex table"""
        results = []
        
        with open(file_path, 'r') as file:
            reader = csv.DictReader(file)
            
            for row in reader:
                # Map CSV columns to Convex fields
                data = {}
                for csv_field, convex_field in mapping.items():
                    if csv_field in row:
                        data[convex_field] = row[csv_field]
                
                try:
                    result = manager.mutation(f"{table}:create", data)
                    results.append(result)
                except Exception as e:
                    print(f"Error importing row: {e}")
        
        return results
    
    @staticmethod
    def export_to_json(table: str, query_args: Dict = {}) -> List[Dict]:
        """Export Convex table to JSON"""
        data = manager.query(f"{table}:getAll", query_args)
        
        with open(f"{table}_export.json", 'w') as file:
            json.dump(data, file, indent=2)
        
        return data
    
    @staticmethod
    def batch_update(table: str, updates: List[Dict[str, Any]]):
        """Batch update records"""
        results = []
        
        for update in updates:
            try:
                result = manager.mutation(f"{table}:update", update)
                results.append(result)
            except Exception as e:
                print(f"Error updating record {update.get('id')}: {e}")
        
        return results
    
    @staticmethod
    def batch_delete(table: str, ids: List[str]):
        """Batch delete records"""
        results = []
        
        for id in ids:
            try:
                result = manager.mutation(f"{table}:delete", {"id": id})
                results.append(result)
            except Exception as e:
                print(f"Error deleting record {id}: {e}")
        
        return results
```

## 📈 Monitoring Tools

### System Monitor

```python
# system_monitor.py
from convex_manager import ConvexManager
from datetime import datetime
import time
from tabulate import tabulate

manager = ConvexManager()

class SystemMonitor:
    """Monitor Convex system metrics"""
    
    @staticmethod
    def get_system_stats():
        """Get current system statistics"""
        stats = {
            "users": manager.query("users:count", {}),
            "sessions": manager.query("authSessions:count", {}),
            "files": manager.query("files:count", {}),
            "doctors": manager.query("doctors:count", {}),
            "scheduled": manager.query("permanentScheduled:getScheduledFunctions", {"limit": 1})
        }
        return stats
    
    @staticmethod
    def monitor_realtime(interval=5):
        """Monitor system in real-time"""
        print("Starting real-time monitoring (Ctrl+C to stop)")
        print("=" * 70)
        
        while True:
            try:
                stats = SystemMonitor.get_system_stats()
                
                # Clear screen
                print("\033[2J\033[H")
                
                # Display header
                print(f"Convex System Monitor - {datetime.now()}")
                print("=" * 70)
                
                # Display stats table
                table_data = [
                    ["Total Users", stats["users"]],
                    ["Active Sessions", stats["sessions"]],
                    ["Files Stored", stats["files"]],
                    ["Doctor Profiles", stats["doctors"]],
                    ["Scheduled Functions", stats["scheduled"]["total"]]
                ]
                
                print(tabulate(table_data, headers=["Metric", "Count"], tablefmt="simple"))
                
                # Display recent activity
                print("\nRecent Activity:")
                logs = manager.query("authLogs:getRecent", {"limit": 5})
                
                if logs:
                    log_data = []
                    for log in logs:
                        timestamp = datetime.fromtimestamp(log["timestamp"] / 1000)
                        log_data.append([
                            timestamp.strftime("%H:%M:%S"),
                            log["action"],
                            "✅" if log["success"] else "❌"
                        ])
                    
                    print(tabulate(log_data, headers=["Time", "Action", "Status"], tablefmt="simple"))
                
                time.sleep(interval)
                
            except KeyboardInterrupt:
                print("\n\nMonitoring stopped")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(interval)
    
    @staticmethod
    def generate_report():
        """Generate system health report"""
        stats = SystemMonitor.get_system_stats()
        
        report = f"""
        CONVEX SYSTEM HEALTH REPORT
        Generated: {datetime.now()}
        {"=" * 50}
        
        STATISTICS:
        - Total Users: {stats['users']}
        - Active Sessions: {stats['sessions']}
        - Files Stored: {stats['files']}
        - Doctor Profiles: {stats['doctors']}
        - Scheduled Functions: {stats['scheduled']['total']}
        
        RECOMMENDATIONS:
        """
        
        # Add recommendations based on stats
        if stats['sessions'] > stats['users'] * 0.5:
            report += "\n- High session count. Consider session cleanup."
        
        if stats['files'] > 1000:
            report += "\n- Large file storage. Consider archiving old files."
        
        return report
```

## 🔄 Integration Examples

### File Management

```python
# file_management.py
from convex_manager import ConvexManager
import base64
from pathlib import Path

manager = ConvexManager()

def upload_document(file_path: str, folder: str, description: str = ""):
    """Upload a document to Convex storage"""
    
    file_path = Path(file_path)
    
    # Read file content
    with open(file_path, 'rb') as file:
        content = file.read()
    
    # Determine MIME type
    mime_types = {
        '.pdf': 'application/pdf',
        '.md': 'text/markdown',
        '.txt': 'text/plain',
        '.jpg': 'image/jpeg',
        '.png': 'image/png'
    }
    
    mime_type = mime_types.get(file_path.suffix, 'application/octet-stream')
    
    # Generate upload URL
    upload_url_result = manager.mutation("files:generateUploadUrl", {})
    upload_url = upload_url_result["url"]
    
    # Upload file
    storage_id = manager.upload_file(upload_url, content, mime_type)
    
    # Store metadata
    file_id = manager.mutation("files:storeFile", {
        "storageId": storage_id,
        "folder": folder,
        "filename": file_path.name,
        "mimeType": mime_type,
        "size": len(content),
        "description": description
    })
    
    print(f"✅ Uploaded {file_path.name} to {folder}")
    return file_id

def download_file(file_id: str, output_path: str):
    """Download a file from Convex storage"""
    
    # Get file metadata and URL
    file_data = manager.query("files:getFile", {"fileId": file_id})
    
    if not file_data:
        raise Exception("File not found")
    
    # Download file content
    import requests
    response = requests.get(file_data["url"])
    
    # Save to local file
    with open(output_path, 'wb') as file:
        file.write(response.content)
    
    print(f"✅ Downloaded {file_data['filename']} to {output_path}")
    return output_path
```

### Authentication Management

```python
# auth_management.py
from convex_manager import ConvexManager
import jwt
import time
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

manager = ConvexManager()

class AuthManager:
    """Manage authentication and users"""
    
    @staticmethod
    def create_user(email: str, password: str, name: str = None):
        """Create a new user account"""
        return manager.mutation("auth:signUp", {
            "email": email,
            "password": password,
            "name": name
        })
    
    @staticmethod
    def list_users(limit: int = 100):
        """List all users"""
        return manager.query("users:list", {"limit": limit})
    
    @staticmethod
    def get_active_sessions():
        """Get all active sessions"""
        return manager.query("authSessions:getActive", {})
    
    @staticmethod
    def revoke_session(session_id: str):
        """Revoke a specific session"""
        return manager.mutation("authSessions:revoke", {
            "sessionId": session_id
        })
    
    @staticmethod
    def generate_custom_jwt(user_id: str, email: str):
        """Generate a custom JWT token"""
        
        # Load private key from auth-setup
        key_path = Path(__file__).parent.parent / 'auth-setup' / 'private_key.pem'
        
        with open(key_path, 'rb') as f:
            private_key = serialization.load_pem_private_key(
                f.read(),
                password=None,
                backend=default_backend()
            )
        
        # Create JWT payload
        payload = {
            'sub': user_id,
            'email': email,
            'iat': int(time.time()),
            'exp': int(time.time()) + 3600  # 1 hour
        }
        
        # Sign token
        token = jwt.encode(
            payload,
            private_key,
            algorithm='RS256'
        )
        
        return token
```

## 🎯 Advanced Usage

### Custom Queries

```python
# custom_queries.py
from convex_manager import ConvexManager

manager = ConvexManager()

# Complex query with filters
def find_doctors_by_specialty(specialty: str, accepting_patients: bool = True):
    """Find doctors by specialty who are accepting patients"""
    
    return manager.query("doctors:search", {
        "filters": {
            "specialty": specialty,
            "acceptingPatients": accepting_patients
        },
        "sort": "rating",
        "order": "desc",
        "limit": 20
    })

# Aggregation query
def get_statistics_by_specialty():
    """Get doctor count by specialty"""
    
    return manager.query("doctors:aggregateBySpecialty", {})

# Time-based query
def get_recent_activity(hours: int = 24):
    """Get activity from last N hours"""
    
    since = int((time.time() - hours * 3600) * 1000)
    
    return manager.query("authLogs:getSince", {
        "since": since,
        "limit": 100
    })
```

### Error Handling

```python
# error_handling.py
from convex_manager import ConvexManager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SafeManager:
    """Manager with comprehensive error handling"""
    
    def __init__(self):
        self.manager = ConvexManager()
        self.retry_count = 3
        self.retry_delay = 1
    
    def safe_query(self, function: str, args: dict = {}):
        """Execute query with retry logic"""
        
        for attempt in range(self.retry_count):
            try:
                return self.manager.query(function, args)
            except Exception as e:
                logger.error(f"Query failed (attempt {attempt + 1}): {e}")
                
                if attempt < self.retry_count - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                else:
                    raise
    
    def safe_mutation(self, function: str, args: dict = {}):
        """Execute mutation with validation"""
        
        # Validate args before sending
        if not self._validate_args(function, args):
            raise ValueError("Invalid arguments")
        
        try:
            result = self.manager.mutation(function, args)
            logger.info(f"Mutation successful: {function}")
            return result
        except Exception as e:
            logger.error(f"Mutation failed: {function} - {e}")
            raise
    
    def _validate_args(self, function: str, args: dict) -> bool:
        """Validate arguments based on function requirements"""
        
        # Add validation logic based on function
        required_fields = {
            "users:create": ["email", "password"],
            "files:storeFile": ["storageId", "folder", "filename"],
            "doctors:create": ["userId", "licenseNumber", "specialty"]
        }
        
        if function in required_fields:
            for field in required_fields[function]:
                if field not in args:
                    logger.error(f"Missing required field: {field}")
                    return False
        
        return True
```

## 📊 Reporting

### Generate Reports

```python
# reporting.py
from convex_manager import ConvexManager
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt

manager = ConvexManager()

def generate_usage_report(days: int = 30):
    """Generate usage report for last N days"""
    
    # Get data
    since = int((time.time() - days * 86400) * 1000)
    
    data = {
        "users": manager.query("users:getCreatedSince", {"since": since}),
        "files": manager.query("files:getUploadedSince", {"since": since}),
        "sessions": manager.query("authSessions:getCreatedSince", {"since": since})
    }
    
    # Create DataFrame
    df = pd.DataFrame({
        "Date": pd.date_range(end=datetime.now(), periods=days),
        "Users": [len([u for u in data["users"] if u["createdAt"] < since + i * 86400000]) 
                  for i in range(1, days + 1)],
        "Files": [len([f for f in data["files"] if f["uploadedAt"] < since + i * 86400000]) 
                  for i in range(1, days + 1)],
        "Sessions": [len([s for s in data["sessions"] if s["createdAt"] < since + i * 86400000]) 
                     for i in range(1, days + 1)]
    })
    
    # Generate charts
    fig, axes = plt.subplots(3, 1, figsize=(10, 12))
    
    # Users growth
    axes[0].plot(df["Date"], df["Users"], 'b-')
    axes[0].set_title("User Growth")
    axes[0].set_ylabel("Total Users")
    
    # Files uploaded
    axes[1].plot(df["Date"], df["Files"], 'g-')
    axes[1].set_title("Files Uploaded")
    axes[1].set_ylabel("Total Files")
    
    # Active sessions
    axes[2].plot(df["Date"], df["Sessions"], 'r-')
    axes[2].set_title("Active Sessions")
    axes[2].set_ylabel("Sessions")
    
    plt.tight_layout()
    plt.savefig(f"usage_report_{datetime.now().strftime('%Y%m%d')}.png")
    
    return df
```

## 🔧 Troubleshooting

### Common Issues

1. **Connection Failed**
   ```python
   # Check if backend is running
   import requests
   try:
       response = requests.get("http://127.0.0.1:3210/version")
       print(f"Backend version: {response.json()}")
   except:
       print("Backend not reachable")
   ```

2. **Admin Key Invalid**
   ```python
   # Verify admin key
   manager = ConvexManager()
   result = manager.query("system:checkAdminKey", {})
   ```

3. **Import Error**
   ```bash
   # Reinstall dependencies
   uv pip install -r requirements.txt --force-reinstall
   ```

## 📚 API Reference

### Manager Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `query()` | Execute read operation | function_name, args |
| `mutation()` | Execute write operation | function_name, args |
| `action()` | Execute side effect | function_name, args |
| `upload_file()` | Upload to storage | upload_url, content, mime_type |

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ADMIN_KEY` | Admin authentication key | Required |
| `CONVEX_URL` | Backend URL | http://127.0.0.1:3210 |

## Next Steps

- Review [NextJS Integration](07_nextjs_integration.md) for frontend
- Check [API Reference](09_api_reference.md) for all endpoints
- See [Deployment Guide](10_deployment_guide.md) for production

---

[← Previous: Scheduled Functions](05_scheduled_functions.md) | [Back to Index](00_index.md) | [Next: NextJS Integration →](07_nextjs_integration.md)