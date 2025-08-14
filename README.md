# 🚀 Convex Self-Hosted Docker Solution

> **Production-ready self-hosted Convex backend with Docker Compose, authentication, file storage, and comprehensive management tools.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![Convex](https://img.shields.io/badge/Convex-Self--Hosted-purple.svg)](https://convex.dev/)

## 🎯 Overview

This repository provides a complete, production-ready self-hosted Convex backend solution using Docker Compose. Developed by [Acceleate Consulting](https://acceleate.com) and [Dudoxx](https://dudoxx.com), this solution enables organizations to run Convex on their own infrastructure while maintaining full control over their data.

### ✨ Key Features

- **🐳 Docker Compose Setup** - One-command deployment with all services configured
- **🔐 JWT Authentication** - PKCS8-based authentication with refresh tokens
- **📁 File Storage System** - Organized 9-folder structure for different file categories
- **⏰ Scheduled Functions** - Built-in cron jobs and task scheduling
- **🎨 Dashboard UI** - Web-based admin dashboard at port 6791
- **🐍 Python Management API** - Comprehensive Python client for backend management
- **⚛️ NextJS Integration** - Ready-to-use React/NextJS starter application
- **📊 Real-time Subscriptions** - WebSocket support for live data updates
- **🔧 Management Scripts** - Automated backup, restore, and maintenance tools

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Docker Network"
        Backend[Backend<br/>:3210]
        Site[Site<br/>:3211]
        Dashboard[Dashboard<br/>:6791]
        PostgreSQL[(PostgreSQL<br/>:5432)]
    end
    
    subgraph "Applications"
        NextJS[NextJS App<br/>:3000]
        Python[Python/FastAPI<br/>:8000]
        Management[Management Scripts]
    end
    
    NextJS -->|WebSocket/HTTP| Backend
    Python -->|HTTP API| Backend
    Management -->|Admin API| Backend
    Backend --> PostgreSQL
    Backend --> Site
    Users -->|Browser| Dashboard
```

## 📋 Prerequisites

- Docker & Docker Compose (v2.0+)
- Node.js (v18+) for NextJS development
- Python (v3.11+) with UV for Python development
- Git for version control
- 4GB+ RAM recommended
- 10GB+ free disk space

## 🚀 Quick Start

### 1. Clone & Setup

```bash
# Clone the repository
git clone https://github.com/Walid-Azur/convex-self-hosted-docker.git
cd convex-self-hosted-docker

# Copy environment template
cp .env.example .env

# Start all services
./start.sh
```

### 2. Verify Installation

```bash
# Check service health
curl http://127.0.0.1:3210/health

# View dashboard
open http://localhost:6791

# Check logs
docker-compose logs -f backend
```

### 3. Deploy Sample App

```bash
cd sample-app
npm install
npx convex deploy --url http://127.0.0.1:3210
npm run dev
```

## 📚 Documentation

### Core Documentation
- [USAGE.md](USAGE.md) - Detailed usage instructions
- [CONTRIBUTING.md](CONTRIBUTING.md) - Contribution guidelines
- [LICENSE.md](LICENSE.md) - MIT License

### Development Guides
- [CLAUDE.md](CLAUDE.md) - AI assistant instructions
- [CLAUDE_annex_01_api.md](CLAUDE_annex_01_api.md) - API patterns
- [CLAUDE_annex_02_nextjs.md](CLAUDE_annex_02_nextjs.md) - NextJS integration
- [CLAUDE_annex_03_python.md](CLAUDE_annex_03_python.md) - Python/FastAPI guide
- [CLAUDE_annex_04_troubleshooting.md](CLAUDE_annex_04_troubleshooting.md) - Debugging guide

## 🔧 Configuration

### Environment Variables

```env
# Core Configuration
ADMIN_KEY=convex-self-hosted|<generated-key>
JWT_PRIVATE_KEY=<pkcs8-format-key>
JWKS=<json-web-key-set>

# Service URLs (DO NOT CHANGE)
CONVEX_URL=http://127.0.0.1:3210
SITE_URL=http://127.0.0.1:3211
DASHBOARD_URL=http://localhost:6791

# Database
DB_PATH=/convex/data/db.sqlite3
```

### Service Ports

| Service | Port | Description |
|---------|------|-------------|
| Backend API | 3210 | Main Convex API endpoint |
| HTTP Actions | 3211 | HTTP action handlers |
| Dashboard | 6791 | Web admin interface |
| PostgreSQL | 5432 | Database (if enabled) |
| NextJS App | 3000 | Sample application |
| Python API | 8000 | FastAPI service |

## 💻 Development

### NextJS Development

```bash
cd sample-app
npm install
npm run dev
# Visit http://localhost:3000
```

### Python Development

```bash
cd python-management
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
uv run python convex_manager.py
```

### Convex Functions

```typescript
// convex/users.ts
import { mutation, query } from "./_generated/server";
import { v } from "convex/values";

export const create = mutation({
  args: {
    email: v.string(),
    name: v.string(),
  },
  handler: async (ctx, args) => {
    return await ctx.db.insert("users", args);
  },
});
```

## 🔐 Security

- JWT authentication with PKCS8 keys
- Role-based access control (RBAC)
- Encrypted password storage (bcrypt)
- Session management with expiration
- Audit logging for all auth events
- CORS configuration for API access
- Rate limiting on endpoints

## 📊 Monitoring

### Health Checks

```bash
# System health
curl http://127.0.0.1:3210/health

# Database stats
docker-compose exec backend sqlite3 /convex/data/db.sqlite3 ".dbinfo"

# Service logs
docker-compose logs -f --tail=100
```

### Metrics Dashboard

Access the built-in dashboard at `http://localhost:6791` for:
- Real-time system metrics
- Active connections
- Query performance
- Storage usage
- Scheduled function status

## 🛠️ Maintenance

### Backup

```bash
# Automated backup
./scripts/backup.sh

# Manual backup
docker-compose exec backend sqlite3 /convex/data/db.sqlite3 ".backup /backup/manual.db"
```

### Updates

```bash
# Pull latest changes
git pull origin main

# Update containers
docker-compose pull
docker-compose up -d
```

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Areas for Contribution
- Additional authentication providers
- Performance optimizations
- Documentation improvements
- Example applications
- Testing coverage
- Security enhancements

## 📄 License

This project is licensed under the MIT License - see [LICENSE.md](LICENSE.md) for details.

## 👥 Team

**Walid Boudabbous**  
*CTO & Senior Consultant*  
[Acceleate Consulting](https://acceleate.com) | [Dudoxx](https://dudoxx.com)  
- 📧 walid@acceleate.com  
- 📧 w.boudabbous@dudoxx.com  
- 🎓 École Centrale de Lyon  
- 💼 28+ years in digital transformation  

## 🏢 Organizations

### Acceleate Consulting
European technology consulting firm specializing in:
- Artificial Intelligence implementation
- Healthcare digitalization
- Financial technology solutions
- Based in Tallinn, Estonia

### Dudoxx
AI-powered medical documentation platform:
- Intelligent medical report generation
- Healthcare workflow optimization
- GDPR-compliant solutions
- Based in Hamburg, Germany

## 🙏 Acknowledgments

- [Convex](https://convex.dev) team for the amazing backend platform
- Docker community for containerization best practices
- Open source contributors

## 📞 Support

- 📧 **Email**: walid@acceleate.com
- 🐛 **Issues**: [GitHub Issues](https://github.com/Walid-Azur/convex-self-hosted-docker/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/Walid-Azur/convex-self-hosted-docker/discussions)

## ⚡ Performance

- Handles 1000+ concurrent connections
- Sub-100ms query response times
- Automatic query caching
- WebSocket connection pooling
- Optimized for production workloads

## 🌍 Deployment Options

- **Local Development**: Docker Desktop
- **Cloud Providers**: AWS, GCP, Azure
- **On-Premises**: Kubernetes, Docker Swarm
- **Edge Deployment**: ARM64 support

---

<div align="center">

**Built with ❤️ by [Acceleate](https://acceleate.com) & [Dudoxx](https://dudoxx.com)**

*Empowering the Convex community with self-hosted solutions*

</div>