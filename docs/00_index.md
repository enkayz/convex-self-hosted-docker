# Convex Self-Hosted Backend Documentation

## 📚 Documentation Index

Welcome to the comprehensive documentation for the self-hosted Convex backend system. This documentation covers everything from initial setup to advanced features and integrations.

## 📖 Table of Contents

1. **[System Architecture](01_architecture.md)** - Overview of the complete system architecture with diagrams
2. **[Docker Setup Guide](02_docker_setup.md)** - Step-by-step Docker installation and configuration
3. **[Authentication System](03_authentication.md)** - Complete auth implementation with JWT and providers
4. **[File Storage System](04_file_storage.md)** - File management with organized folders
5. **[Scheduled Functions](05_scheduled_functions.md)** - Cron jobs and scheduled tasks
6. **[Python Management API](06_python_management.md)** - Python tools for system management
7. **[NextJS Integration](07_nextjs_integration.md)** - Frontend integration guide
8. **[Database Schema](08_database_schema.md)** - Complete schema documentation
9. **[API Reference](09_api_reference.md)** - All functions and endpoints
10. **[Deployment Guide](10_deployment_guide.md)** - Production deployment instructions
11. **[Troubleshooting](11_troubleshooting.md)** - Common issues and solutions

## 🚀 Quick Start

### Prerequisites
- Docker Desktop installed
- Node.js 18+ and npm
- Python 3.10+ with uv package manager
- macOS, Linux, or WSL2 on Windows

### Basic Setup
```bash
# Clone the repository
cd dudoxx-convex-docker/

# Start Docker containers
./start.sh

# Deploy sample application
cd sample-app
npm install
npx convex deploy

# Run Python management tools
cd ../python-management
uv run python examples.py
```

### Access Points
- **Backend API**: http://127.0.0.1:3210
- **Dashboard**: http://localhost:6791
- **HTTP Actions**: http://127.0.0.1:3211

## 🏗️ System Overview

```mermaid
graph TB
    subgraph "Docker Infrastructure"
        Backend[Convex Backend - Port 3210]
        Dashboard[Convex Dashboard - Port 6791]
        Storage[" (SQLite Storage)"]
    end
    
    subgraph "Applications"
        NextJS[NextJS App]
        Python[Python Scripts]
    end
    
    subgraph "Features"
        Auth[Authentication]
        Files[File Storage]
        Cron[Scheduled Jobs]
        API[Management API]
    end
    
    NextJS --> Backend
    Python --> Backend
    Backend --> Storage
    Dashboard --> Backend
    
    Backend --> Auth
    Backend --> Files
    Backend --> Cron
    Backend --> API
```

## 🔑 Key Features

### ✅ Implemented Features

#### 1. **Authentication System**
- JWT-based authentication with PKCS8 keys
- Multiple auth providers (Password, Anonymous, Custom)
- Session management with refresh tokens
- Email/phone verification codes
- Complete audit logging

#### 2. **File Storage**
- Organized folder structure (9 categories)
- Support for MD and PDF files
- Metadata and tagging system
- 424+ files successfully stored
- Real blob storage (not mock)

#### 3. **Scheduled Functions**
- 13 different cron jobs
- Permanent scheduled functions
- One-time delayed tasks
- Complete execution logging
- Dashboard visibility

#### 4. **Medical Practice Features**
- 100 doctor profiles
- Patient records management
- Appointment scheduling
- Lab results processing
- Insurance verification

#### 5. **Python Management**
- Auto-configuration from .env
- Full CRUD operations
- Bulk data seeding
- File upload utilities
- Monitoring tools

## 📊 Current Statistics

| Metric | Count |
|--------|-------|
| Total Users | 101 |
| Doctor Profiles | 100 |
| Files Stored | 424 |
| Total Storage | 547 MB |
| Scheduled Functions | 21 |
| Cron Jobs | 13 |
| Auth Tables | 6 |

## 🛠️ Technology Stack

- **Backend**: Convex (Self-Hosted)
- **Database**: SQLite (default) / PostgreSQL / MySQL
- **Frontend**: Next.js with TypeScript
- **Management**: Python with uv
- **Container**: Docker Compose
- **Authentication**: JWT with PKCS8

## 📂 Project Structure

```
dudoxx-convex-docker/
├── docs/                    # This documentation
├── docker-compose.yml       # Docker configuration
├── .env                    # Environment variables
├── sample-app/             # NextJS application
│   ├── convex/            # Convex functions
│   ├── pages/             # Next.js pages
│   └── package.json       # Dependencies
├── python-management/      # Python tools
│   ├── convex_manager.py  # Management client
│   ├── seed_doctors.py    # Data seeding
│   ├── upload_100_files.py # File uploads
│   └── test_schedules.py  # Schedule testing
└── auth-setup/            # Authentication setup
    ├── generateKeys.mjs   # JWT key generator
    └── setup-auth.sh      # Auth configuration
```

## 🔗 Important URLs

### Dashboard Pages
- **Main Dashboard**: http://localhost:6791
- **Files**: http://localhost:6791/files
- **Functions**: http://localhost:6791/functions
- **Data Tables**: http://localhost:6791/data
- **Scheduled Functions**: http://localhost:6791/schedules/functions
- **Cron Jobs**: http://localhost:6791/schedules/crons

### API Endpoints
- **Backend API**: http://127.0.0.1:3210
- **HTTP Actions**: http://127.0.0.1:3211
- **Admin Check**: http://127.0.0.1:3210/api/check_admin_key

## 📝 Environment Variables

```bash
# Core Configuration
HOSTNAME=127.0.0.1
PORT=3210
SITE_PROXY_PORT=3211
STORAGE=./convex_data
ADMIN_KEY=convex-self-hosted|...

# Authentication
JWT_PRIVATE_KEY=-----BEGIN PRIVATE KEY-----...
JWKS={...}

# Dashboard
DASHBOARD_HOSTNAME=0.0.0.0
DASHBOARD_PORT=6791
```

## 🔐 Security Considerations

1. **Admin Key**: Keep secure, never commit to version control
2. **JWT Keys**: Use PKCS8 format for production
3. **Database**: Regular backups recommended
4. **Network**: Use HTTPS in production
5. **Access Control**: Implement proper authorization

## 📈 Performance

- SQLite handles up to 10,000 concurrent reads
- Supports 1000+ scheduled functions
- File storage tested with 400+ files
- Cron jobs run reliably every minute

## 🆘 Getting Help

1. Check the [Troubleshooting Guide](11_troubleshooting.md)
2. Review the [API Reference](09_api_reference.md)
3. Consult the [Official Convex Docs](https://docs.convex.dev)
4. Join the Convex Discord #self-hosted channel

## 📄 License

This is a demonstration project for educational purposes. Please refer to Convex's official licensing for production use.

---

*Documentation Version: 1.0.0*  
*Last Updated: August 2024*  
*Created with Claude Code*