# CLAUDE_annex_03_python.md - Python & FastAPI Development Guide

## 🎯 Purpose
Complete Python integration patterns for working with the self-hosted Convex backend, including FastAPI services, management scripts, and data processing pipelines.

## 🔧 Environment Setup

### Python Environment with UV
```bash
# Install UV (if not installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment
uv venv

# Activate environment
source .venv/bin/activate  # Unix/macOS
# or
.venv\Scripts\activate     # Windows

# Install dependencies
uv pip install -r requirements.txt
```

### Required Dependencies
```txt
# requirements.txt
convex==0.6.0
python-dotenv==1.0.0
httpx==0.25.0
websockets==12.0
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
python-jose[cryptography]==3.3.0
bcrypt==4.1.1
pandas==2.1.3
numpy==1.26.2
asyncio==3.4.3
aiofiles==23.2.1
```

## 📁 Project Structure

```
python-app/
├── .env                    # Environment variables
├── requirements.txt        # Dependencies
├── pyproject.toml         # Project config
├── main.py                # FastAPI app
├── config.py              # Configuration
├── convex_client.py       # Convex client wrapper
├── auth/                  # Authentication
│   ├── __init__.py
│   ├── jwt_handler.py
│   └── middleware.py
├── api/                   # API routes
│   ├── __init__.py
│   ├── users.py
│   ├── files.py
│   └── health.py
├── models/                # Pydantic models
│   ├── __init__.py
│   ├── user.py
│   └── file.py
├── services/              # Business logic
│   ├── __init__.py
│   ├── convex_service.py
│   └── file_service.py
├── utils/                 # Utilities
│   ├── __init__.py
│   └── helpers.py
└── tests/                 # Tests
    ├── __init__.py
    └── test_api.py
```

## 🚀 Core Implementation

### Configuration Management
```python
# config.py
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load parent .env file (CRITICAL!)
parent_env_path = Path(__file__).parent.parent / '.env'
load_dotenv(parent_env_path)

class Settings(BaseSettings):
    # Convex Configuration
    convex_url: str = "http://127.0.0.1:3210"
    convex_admin_key: str
    convex_site_url: str = "http://127.0.0.1:3211"
    
    # JWT Configuration
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 30
    
    # Application
    app_name: str = "Medical Portal API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # CORS
    allowed_origins: list = [
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
```

### Convex Client Wrapper
```python
# convex_client.py
import httpx
import json
import asyncio
import websockets
from typing import Any, Dict, Optional, AsyncIterator
from urllib.parse import urljoin

class ConvexClient:
    """Async Convex client for Python"""
    
    def __init__(self, url: str, admin_key: str):
        self.url = url.rstrip('/')
        self.admin_key = admin_key
        self.headers = {
            "Authorization": f"Convex {admin_key}",
            "Content-Type": "application/json"
        }
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def query(self, function: str, args: Dict[str, Any] = {}) -> Any:
        """Execute a Convex query"""
        endpoint = f"{self.url}/api/query"
        payload = {
            "path": function.replace(":", "."),
            "args": args
        }
        
        response = await self.client.post(
            endpoint,
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        
        result = response.json()
        if result.get("status") == "error":
            raise Exception(f"Query error: {result.get('error')}")
        
        return result.get("value")
    
    async def mutation(self, function: str, args: Dict[str, Any] = {}) -> Any:
        """Execute a Convex mutation"""
        endpoint = f"{self.url}/api/mutation"
        payload = {
            "path": function.replace(":", "."),
            "args": args
        }
        
        response = await self.client.post(
            endpoint,
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        
        result = response.json()
        if result.get("status") == "error":
            raise Exception(f"Mutation error: {result.get('error')}")
        
        return result.get("value")
    
    async def action(self, function: str, args: Dict[str, Any] = {}) -> Any:
        """Execute a Convex action"""
        endpoint = f"{self.url}/api/action"
        payload = {
            "path": function.replace(":", "."),
            "args": args
        }
        
        response = await self.client.post(
            endpoint,
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        
        result = response.json()
        if result.get("status") == "error":
            raise Exception(f"Action error: {result.get('error')}")
        
        return result.get("value")
    
    async def subscribe(self, function: str, args: Dict[str, Any] = {}) -> AsyncIterator[Any]:
        """Subscribe to a Convex query with WebSocket"""
        ws_url = self.url.replace("http://", "ws://").replace("https://", "wss://")
        
        async with websockets.connect(ws_url) as websocket:
            # Send subscription request
            subscribe_msg = {
                "type": "subscribe",
                "query": function.replace(":", "."),
                "args": args,
                "id": "sub_1"
            }
            await websocket.send(json.dumps(subscribe_msg))
            
            # Receive updates
            async for message in websocket:
                data = json.loads(message)
                if data.get("type") == "update":
                    yield data.get("value")
    
    async def close(self):
        """Close the client"""
        await self.client.aclose()
```

## 🎨 FastAPI Application

### Main Application
```python
# main.py
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from config import settings
from convex_client import ConvexClient
from auth.middleware import JWTMiddleware
from api import users, files, health

# Lifecycle management
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    app.state.convex = ConvexClient(
        settings.convex_url,
        settings.convex_admin_key
    )
    yield
    # Shutdown
    await app.state.convex.close()

# Create app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# JWT Authentication
app.add_middleware(JWTMiddleware)

# Include routers
app.include_router(health.router, prefix="/api/health", tags=["health"])
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(files.router, prefix="/api/files", tags=["files"])

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
```

### User API Routes
```python
# api/users.py
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from pydantic import BaseModel, EmailStr

from convex_client import ConvexClient
from auth.jwt_handler import get_current_user
from models.user import User, UserCreate, UserUpdate

router = APIRouter()

def get_convex(request) -> ConvexClient:
    return request.app.state.convex

@router.post("/register", response_model=User)
async def register_user(
    user_data: UserCreate,
    convex: ConvexClient = Depends(get_convex)
):
    """Register a new user"""
    try:
        # Check if user exists
        existing = await convex.query("users:getByEmail", {
            "email": user_data.email
        })
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create user
        user_id = await convex.mutation("users:create", {
            "email": user_data.email,
            "password": user_data.password,
            "name": user_data.name,
            "role": user_data.role or "user"
        })
        
        # Return created user
        user = await convex.query("users:get", {"id": user_id})
        return User(**user)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get("/me", response_model=User)
async def get_current_user_profile(
    current_user: dict = Depends(get_current_user),
    convex: ConvexClient = Depends(get_convex)
):
    """Get current user profile"""
    user = await convex.query("users:get", {"id": current_user["id"]})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return User(**user)

@router.get("/", response_model=List[User])
async def list_users(
    limit: int = 10,
    offset: int = 0,
    current_user: dict = Depends(get_current_user),
    convex: ConvexClient = Depends(get_convex)
):
    """List all users (admin only)"""
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    users = await convex.query("users:list", {
        "limit": limit,
        "offset": offset
    })
    
    return [User(**user) for user in users]

@router.patch("/{user_id}", response_model=User)
async def update_user(
    user_id: str,
    update_data: UserUpdate,
    current_user: dict = Depends(get_current_user),
    convex: ConvexClient = Depends(get_convex)
):
    """Update user profile"""
    # Check permission
    if current_user["id"] != user_id and current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    # Update user
    await convex.mutation("users:update", {
        "id": user_id,
        **update_data.dict(exclude_unset=True)
    })
    
    # Return updated user
    user = await convex.query("users:get", {"id": user_id})
    return User(**user)
```

### File Management API
```python
# api/files.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from typing import List
import aiofiles
import hashlib
from datetime import datetime

from convex_client import ConvexClient
from auth.jwt_handler import get_current_user
from models.file import FileModel, FileUploadResponse

router = APIRouter()

ALLOWED_EXTENSIONS = {
    'pdf', 'doc', 'docx', 'txt', 'md',
    'jpg', 'jpeg', 'png', 'gif',
    'csv', 'xlsx', 'json'
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    folder: str = "general",
    current_user: dict = Depends(get_current_user),
    convex: ConvexClient = Depends(get_convex)
):
    """Upload a file to Convex storage"""
    # Validate file extension
    extension = file.filename.split('.')[-1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type .{extension} not allowed"
        )
    
    # Check file size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds 10MB limit"
        )
    
    # Calculate hash
    file_hash = hashlib.sha256(contents).hexdigest()
    
    # Get upload URL from Convex
    upload_url = await convex.mutation("files:generateUploadUrl")
    
    # Upload file
    async with httpx.AsyncClient() as client:
        response = await client.post(
            upload_url,
            files={"file": (file.filename, contents, file.content_type)}
        )
        response.raise_for_status()
        storage_id = response.json()["storageId"]
    
    # Store metadata in Convex
    file_id = await convex.mutation("files:storeFile", {
        "storageId": storage_id,
        "filename": file.filename,
        "folder": folder,
        "mimeType": file.content_type,
        "size": len(contents),
        "hash": file_hash,
        "uploadedBy": current_user["id"]
    })
    
    return FileUploadResponse(
        id=file_id,
        filename=file.filename,
        size=len(contents),
        storageId=storage_id
    )

@router.get("/", response_model=List[FileModel])
async def list_files(
    folder: Optional[str] = None,
    limit: int = 20,
    current_user: dict = Depends(get_current_user),
    convex: ConvexClient = Depends(get_convex)
):
    """List files accessible to user"""
    files = await convex.query("files:list", {
        "userId": current_user["id"],
        "folder": folder,
        "limit": limit
    })
    
    return [FileModel(**file) for file in files]

@router.get("/{file_id}/download")
async def download_file(
    file_id: str,
    current_user: dict = Depends(get_current_user),
    convex: ConvexClient = Depends(get_convex)
):
    """Get download URL for a file"""
    # Check permission
    file_metadata = await convex.query("files:get", {"id": file_id})
    if not file_metadata:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Get download URL
    download_url = await convex.mutation("files:getDownloadUrl", {
        "storageId": file_metadata["storageId"]
    })
    
    return {"url": download_url}

@router.delete("/{file_id}")
async def delete_file(
    file_id: str,
    current_user: dict = Depends(get_current_user),
    convex: ConvexClient = Depends(get_convex)
):
    """Delete a file"""
    # Check ownership
    file_metadata = await convex.query("files:get", {"id": file_id})
    if not file_metadata:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    if (file_metadata["uploadedBy"] != current_user["id"] and 
        current_user.get("role") != "admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    # Delete file
    await convex.mutation("files:delete", {"id": file_id})
    
    return {"message": "File deleted successfully"}
```

## 🔐 Authentication Implementation

### JWT Handler
```python
# auth/jwt_handler.py
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import HTTPException, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from config import settings

security = HTTPBearer()

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.jwt_expiration_minutes
        )
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )
    return encoded_jwt

def verify_token(token: str) -> dict:
    """Verify JWT token"""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> dict:
    """Get current user from JWT token"""
    token = credentials.credentials
    payload = verify_token(token)
    
    if not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )
    
    return {
        "id": payload["sub"],
        "email": payload.get("email"),
        "role": payload.get("role")
    }
```

## 📊 Data Processing Scripts

### Batch Data Import
```python
# scripts/import_data.py
import asyncio
import pandas as pd
from pathlib import Path
from convex_client import ConvexClient
from config import settings

async def import_csv_data(file_path: str, table_name: str):
    """Import CSV data to Convex"""
    client = ConvexClient(settings.convex_url, settings.convex_admin_key)
    
    try:
        # Read CSV
        df = pd.read_csv(file_path)
        
        # Process in batches
        batch_size = 100
        total = len(df)
        
        for i in range(0, total, batch_size):
            batch = df.iloc[i:i+batch_size]
            
            # Convert to dict and import
            for _, row in batch.iterrows():
                data = row.to_dict()
                # Clean NaN values
                data = {k: v for k, v in data.items() if pd.notna(v)}
                
                await client.mutation(f"{table_name}:create", data)
            
            print(f"Imported {min(i+batch_size, total)}/{total} records")
        
        print(f"Successfully imported {total} records to {table_name}")
        
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(import_csv_data("data/users.csv", "users"))
```

### Real-time Monitoring
```python
# scripts/monitor_system.py
import asyncio
from datetime import datetime
from convex_client import ConvexClient
from config import settings

async def monitor_system():
    """Monitor system in real-time"""
    client = ConvexClient(settings.convex_url, settings.convex_admin_key)
    
    print("Starting system monitor...")
    print("-" * 50)
    
    try:
        # Subscribe to system stats
        async for update in client.subscribe("system:stats"):
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            print(f"\n[{timestamp}] System Update:")
            print(f"  Active Users: {update.get('activeUsers', 0)}")
            print(f"  Total Files: {update.get('totalFiles', 0)}")
            print(f"  Storage Used: {update.get('storageUsed', 0) / 1024 / 1024:.2f} MB")
            print(f"  API Calls/min: {update.get('apiCallsPerMinute', 0)}")
            
            # Check for alerts
            if update.get('alerts'):
                print("\n  ⚠️ ALERTS:")
                for alert in update['alerts']:
                    print(f"    - {alert}")
    
    except KeyboardInterrupt:
        print("\nMonitoring stopped")
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(monitor_system())
```

### Scheduled Tasks
```python
# scripts/scheduler.py
import asyncio
from datetime import datetime, timedelta
from convex_client import ConvexClient
from config import settings

class TaskScheduler:
    """Python task scheduler for Convex"""
    
    def __init__(self):
        self.client = ConvexClient(settings.convex_url, settings.convex_admin_key)
        self.tasks = []
    
    def schedule_task(self, func, interval_seconds, name):
        """Schedule a recurring task"""
        self.tasks.append({
            "func": func,
            "interval": interval_seconds,
            "name": name,
            "next_run": datetime.now()
        })
    
    async def cleanup_old_sessions(self):
        """Clean up expired sessions"""
        result = await self.client.mutation("auth:cleanupSessions")
        print(f"Cleaned up {result.get('deleted', 0)} expired sessions")
    
    async def generate_daily_report(self):
        """Generate daily statistics report"""
        stats = await self.client.query("reports:dailyStats")
        
        # Process and save report
        report = {
            "date": datetime.now().isoformat(),
            "stats": stats
        }
        
        await self.client.mutation("reports:save", report)
        print(f"Daily report generated: {stats}")
    
    async def backup_database(self):
        """Trigger database backup"""
        result = await self.client.action("system:backup")
        print(f"Backup completed: {result}")
    
    async def run(self):
        """Run the scheduler"""
        # Schedule tasks
        self.schedule_task(
            self.cleanup_old_sessions,
            300,  # Every 5 minutes
            "Session Cleanup"
        )
        
        self.schedule_task(
            self.generate_daily_report,
            86400,  # Daily
            "Daily Report"
        )
        
        self.schedule_task(
            self.backup_database,
            3600,  # Hourly
            "Database Backup"
        )
        
        print("Scheduler started with tasks:")
        for task in self.tasks:
            print(f"  - {task['name']}: Every {task['interval']}s")
        
        # Run tasks
        while True:
            now = datetime.now()
            
            for task in self.tasks:
                if now >= task["next_run"]:
                    try:
                        print(f"\nRunning: {task['name']}")
                        await task["func"]()
                        task["next_run"] = now + timedelta(seconds=task["interval"])
                    except Exception as e:
                        print(f"Error in {task['name']}: {e}")
            
            await asyncio.sleep(1)

if __name__ == "__main__":
    scheduler = TaskScheduler()
    asyncio.run(scheduler.run())
```

## 🧪 Testing

### Unit Tests
```python
# tests/test_api.py
import pytest
from httpx import AsyncClient
from main import app

@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

@pytest.mark.asyncio
async def test_user_registration():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/api/users/register", json={
            "email": "test@example.com",
            "password": "secure123",
            "name": "Test User"
        })
        assert response.status_code == 200
        assert "id" in response.json()

@pytest.mark.asyncio
async def test_file_upload():
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Login first
        login_response = await client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "secure123"
        })
        token = login_response.json()["access_token"]
        
        # Upload file
        files = {"file": ("test.txt", b"Test content", "text/plain")}
        response = await client.post(
            "/api/files/upload",
            files=files,
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        assert "storageId" in response.json()
```

## 🚀 Deployment

### Docker Deployment
```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install UV
RUN pip install uv

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN uv venv && uv pip install -r requirements.txt

# Copy application
COPY . .

# Run application
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Production Configuration
```python
# gunicorn.conf.py
bind = "0.0.0.0:8000"
workers = 4
worker_class = "uvicorn.workers.UvicornWorker"
reload = False
accesslog = "-"
errorlog = "-"
loglevel = "info"
```

## 📝 Best Practices

### Error Handling
```python
from typing import Optional

class ConvexError(Exception):
    """Custom exception for Convex errors"""
    def __init__(self, message: str, code: Optional[str] = None):
        self.message = message
        self.code = code
        super().__init__(self.message)

async def safe_convex_call(client, method, *args, **kwargs):
    """Wrapper for safe Convex calls"""
    try:
        return await getattr(client, method)(*args, **kwargs)
    except Exception as e:
        # Log error
        print(f"Convex error: {e}")
        
        # Raise custom error
        raise ConvexError(
            message="Database operation failed",
            code="CONVEX_ERROR"
        )
```

### Connection Pooling
```python
import asyncio
from contextlib import asynccontextmanager

class ConvexPool:
    """Connection pool for Convex clients"""
    
    def __init__(self, url: str, admin_key: str, pool_size: int = 5):
        self.url = url
        self.admin_key = admin_key
        self.pool = asyncio.Queue(maxsize=pool_size)
        
        # Initialize pool
        for _ in range(pool_size):
            client = ConvexClient(url, admin_key)
            self.pool.put_nowait(client)
    
    @asynccontextmanager
    async def acquire(self):
        """Acquire a client from pool"""
        client = await self.pool.get()
        try:
            yield client
        finally:
            await self.pool.put(client)
```

## ⚠️ Common Issues & Solutions

### Issue: Connection Timeout
```python
# Solution: Increase timeout and implement retry
import backoff

@backoff.on_exception(
    backoff.expo,
    httpx.TimeoutException,
    max_tries=3
)
async def robust_query(client, function, args):
    return await client.query(function, args)
```

### Issue: Memory Leak with WebSockets
```python
# Solution: Properly close connections
async def subscribe_with_timeout(client, function, args, timeout=300):
    """Subscribe with automatic timeout"""
    try:
        async with asyncio.timeout(timeout):
            async for update in client.subscribe(function, args):
                yield update
    except asyncio.TimeoutError:
        print("Subscription timed out, reconnecting...")
        # Implement reconnection logic
```

### Issue: Large File Uploads
```python
# Solution: Stream upload with progress
async def stream_upload(file_path: Path, client: ConvexClient):
    """Stream large file upload"""
    chunk_size = 1024 * 1024  # 1MB chunks
    
    async with aiofiles.open(file_path, 'rb') as f:
        total_size = (await f.stat()).st_size
        uploaded = 0
        
        while chunk := await f.read(chunk_size):
            # Upload chunk
            await client.mutation("files:uploadChunk", {
                "data": chunk.hex(),
                "offset": uploaded,
                "total": total_size
            })
            
            uploaded += len(chunk)
            progress = (uploaded / total_size) * 100
            print(f"Upload progress: {progress:.1f}%")
```

## 🎯 Quick Reference

### Essential Commands
```bash
# Start FastAPI server
uv run uvicorn main:app --reload

# Run tests
uv run pytest tests/

# Format code
uv run black .

# Type checking
uv run mypy .

# Generate requirements
uv pip freeze > requirements.txt
```

### Common Patterns
```python
# Async context manager for Convex
async with ConvexClient(url, key) as client:
    result = await client.query("function", args)

# Batch operations
async def batch_operation(items):
    tasks = [process_item(item) for item in items]
    return await asyncio.gather(*tasks)

# Rate limiting
from asyncio import Semaphore

rate_limit = Semaphore(10)  # Max 10 concurrent requests

async def limited_request():
    async with rate_limit:
        return await make_request()
```

---

**Remember**: Always use `uv venv` for environment management and load the parent `.env` file for configuration. The Convex backend at `127.0.0.1:3210` is your single source of truth for data.