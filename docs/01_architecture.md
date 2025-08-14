# System Architecture

## Overview

The self-hosted Convex backend is a complete Backend-as-a-Service (BaaS) solution running in Docker containers, providing reactive database, authentication, file storage, and scheduled functions.

## 🏗️ High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        Web[NextJS Application]
        Python[Python Management Scripts]
        API[REST API Clients]
    end
    
    subgraph "Docker Container Layer"
    subgraph "Backend Container"
            Core[Convex Core Engine]
            WS[WebSocket Server]
            HTTP[HTTP API Server]
            Actions[HTTP Actions Server]
        end
        
    subgraph "Dashboard Container"
            UI[Web Dashboard UI]
            Monitor[System Monitor]
        end
    end
    
    subgraph "Data Layer"
        SQLite[" (SQLite Database)"]
        FileStore[" (File Storage)"]
        Logs[" (Audit Logs)"]
    end
    
    Web -->|WebSocket| WS
    Web -->|HTTP| HTTP
    Python -->|Admin API| HTTP
    API -->|REST| Actions
    
    UI -->|Manage| Core
    Monitor -->|Metrics| Core
    
    Core --> SQLite
    Core --> FileStore
    Core --> Logs
    
    style Core fill:#f96,stroke:#333,stroke-width:4px
    style SQLite fill:#9cf,stroke:#333,stroke-width:2px
```

## 🔄 Data Flow Architecture

```mermaid
sequenceDiagram
    participant C as Client (NextJS)
    participant A as Auth System
    participant B as Backend API
    participant D as Database
    participant S as Scheduler
    participant F as File Storage
    
    C->>A: Login Request
    A->>D: Verify Credentials
    D-->>A: User Data
    A-->>C: JWT Token + Session
    
    C->>B: Authenticated Request
    B->>D: Query/Mutation
    D-->>B: Data Response
    B-->>C: Result
    
    C->>F: Upload File
    F->>D: Store Metadata
    F-->>C: Storage URL
    
    S->>B: Cron Trigger
    B->>D: Execute Job
    D-->>S: Log Result
```

## 🗄️ Database Architecture

```mermaid
erDiagram
    users ||--o{ authSessions : has
    users ||--o{ authAccounts : has
    users ||--o{ profiles : has
    users ||--o{ doctors : is
    users ||--o{ files : owns
    users ||--o{ messages : sends
    
    authSessions ||--o{ authRefreshTokens : has
    authAccounts ||--o{ authVerifiers : has
    
    doctors ||--o{ files : manages
    
    users {
        id string PK
        email string
        name string
        phone string
        emailVerificationTime number
        isAnonymous boolean
    }
    
    doctors {
        id string PK
        userId string FK
        licenseNumber string
        specialty string
        yearsOfExperience number
        hospitalAffiliation string
    }
    
    files {
        id string PK
        userId string FK
        storageId string
        folder string
        filename string
        mimeType string
        size number
    }
    
    authSessions {
        id string PK
        userId string FK
        expirationTime number
    }
    
    authLogs {
        id string PK
        action string
        userId string FK
        success boolean
        timestamp number
    }
```

## 🔐 Authentication Flow

```mermaid
stateDiagram-v2
    [*] --> Anonymous
    Anonymous --> Registration : Sign Up
    Registration --> EmailVerification : Send Code
    EmailVerification --> Authenticated : Verify
    Anonymous --> Login : Sign In
    Login --> Authenticated : Valid Credentials
    Authenticated --> SessionActive : Create Session
    SessionActive --> RefreshToken : Token Expires
    RefreshToken --> SessionActive : Refresh Success
    SessionActive --> [*] : Logout
```

## 📁 File Storage Architecture

```mermaid
graph LR
    subgraph "File Upload Process"
        Client[Client]
        GenerateURL[Generate Upload URL]
        Upload[Upload to Storage]
        StoreMeta[Store Metadata]
        Complete[Complete]
    end
    
    Client --> GenerateURL
    GenerateURL --> Upload
    Upload --> StoreMeta
    StoreMeta --> Complete
    
    subgraph "Storage Structure"
        Root[File Storage]
        Root --> Medical[medical-records/]
        Root --> Lab[lab-results/]
        Root --> Prescriptions[prescriptions/]
        Root --> Imaging[imaging/]
        Root --> Insurance[insurance/]
        Root --> Consent[consent-forms/]
        Root --> Reports[reports/]
        Root --> Admin[admin-documents/]
        Root --> Certs[certificates/]
    end
```

## ⏰ Scheduled Functions Architecture

```mermaid
graph TB
    subgraph "Cron Jobs"
        Minute[Every Minute - Health Check]
        Five[Every 5 Min - DB Stats]
        Fifteen[Every 15 Min - Cache Cleanup]
        Thirty[Every 30 Min - Session Cleanup]
        Hourly[Every Hour - Backup Check]
        Daily[Daily Jobs - Reports & Maintenance]
    end
    
    subgraph "Scheduled Functions"
        RunAt[scheduler.runAt - Specific Time]
        RunAfter[scheduler.runAfter - After Delay]
    end
    
    subgraph "Execution"
        Queue[Job Queue]
        Executor[Function Executor]
        Logger[Audit Logger]
    end
    
    Minute --> Queue
    Five --> Queue
    Fifteen --> Queue
    Thirty --> Queue
    Hourly --> Queue
    Daily --> Queue
    
    RunAt --> Queue
    RunAfter --> Queue
    
    Queue --> Executor
    Executor --> Logger
    Logger --> |Store| authLogs[" (authLogs)"]
```

## 🔌 API Layer Architecture

```mermaid
graph TB
    subgraph "API Endpoints"
        Query[Query API - Read Operations]
        Mutation[Mutation API - Write Operations]
        Action[Action API - Side Effects]
        Internal[Internal API - System Functions]
    end
    
    subgraph "Function Types"
        Public[Public Functions]
        Auth[Authenticated Functions]
        Admin[Admin Functions]
        System[System Functions]
    end
    
    Query --> Public
    Query --> Auth
    Mutation --> Auth
    Mutation --> Admin
    Action --> Auth
    Internal --> System
    
    subgraph "Security"
        JWT[JWT Validation]
        RBAC[Role-Based Access]
        Audit[Audit Logging]
    end
    
    Auth --> JWT
    Admin --> RBAC
    System --> Audit
```

## 🐳 Docker Container Architecture

```mermaid
graph LR
    subgraph "Docker Network"
    subgraph "Backend Container"
            BE[Convex Backend - :3210]
            HA[HTTP Actions - :3211]
        end
        
        subgraph "Dashboard Container"
            DA[Dashboard - :6791]
        end
        
        subgraph "Volumes"
            Data[convex_data]
            Logs[logs]
        end
    end
    
    BE --> Data
    BE --> Logs
    DA --> BE
    
    subgraph "Host Network"
        Host[Host Machine]
    end
    
    Host -->|3210| BE
    Host -->|3211| HA
    Host -->|6791| DA
```

## 📊 Component Dependencies

```mermaid
graph TD
    subgraph "Core Components"
        Auth[Authentication]
        DB[Database]
        Storage[File Storage]
        Scheduler[Scheduler]
    end
    
    subgraph "Features"
        Users[User Management]
        Doctors[Doctor Profiles]
        Files[File Management]
        Reports[Reporting]
        Billing[Billing System]
    end
    
    subgraph "Infrastructure"
        Docker[Docker]
        Network[Network]
        Volumes[Volumes]
    end
    
    Users --> Auth
    Users --> DB
    Doctors --> Users
    Doctors --> DB
    Files --> Storage
    Files --> Auth
    Reports --> Scheduler
    Reports --> DB
    Billing --> Scheduler
    Billing --> DB
    
    Auth --> Docker
    DB --> Volumes
    Storage --> Volumes
    Scheduler --> Docker
```

## 🔄 Request Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant Load Balancer
    participant Convex Backend
    participant Auth Middleware
    participant Function Handler
    participant Database
    participant Response
    
    Client->>Load Balancer: HTTP Request
    Load Balancer->>Convex Backend: Route Request
    Convex Backend->>Auth Middleware: Validate Token
    Auth Middleware->>Function Handler: Execute Function
    Function Handler->>Database: Query/Mutation
    Database-->>Function Handler: Result
    Function Handler-->>Response: Format Response
    Response-->>Client: JSON Response
```

## 🚀 Deployment Architecture

```mermaid
graph TB
    subgraph "Development"
        DevDocker[Docker Desktop]
        DevDB[SQLite]
        DevFiles[Local Storage]
    end
    
    subgraph "Production"
        ProdDocker[Docker Swarm/K8s]
        ProdDB[PostgreSQL/MySQL]
        ProdFiles[S3/Cloud Storage]
        ProdLB[Load Balancer]
        ProdCache[Redis Cache]
    end
    
    subgraph "Monitoring"
        Logs[Log Aggregation]
        Metrics[Metrics Collection]
        Alerts[Alert System]
    end
    
    DevDocker -->|Deploy| ProdDocker
    DevDB -->|Migrate| ProdDB
    DevFiles -->|Sync| ProdFiles
    
    ProdDocker --> Logs
    ProdDocker --> Metrics
    Metrics --> Alerts
```

## 📈 Performance Characteristics

| Component | Capacity | Latency | Throughput |
|-----------|----------|---------|------------|
| WebSocket Connections | 10,000 concurrent | <100ms | 1000 msg/sec |
| Database Queries | 10,000 concurrent reads | <10ms | 5000 qps |
| File Storage | Unlimited | <500ms | 100 MB/s |
| Scheduled Functions | 1000 pending | N/A | 100/min |
| API Requests | 5000 concurrent | <50ms | 2000 rps |

## 🔒 Security Architecture

```mermaid
graph TB
    subgraph "Security Layers"
        Network[Network Security - HTTPS/TLS]
        Auth[Authentication - JWT/PKCS8]
        Author[Authorization - RBAC]
        Audit[Audit - Logging]
        Data[Data Security - Encryption]
    end
    
    Request[Incoming Request]
    Request --> Network
    Network --> Auth
    Auth --> Author
    Author --> Data
    Data --> Audit
    
    Audit --> Logs[" (Security Logs)"]
```

## 🔄 Backup and Recovery

```mermaid
graph LR
    subgraph "Backup Strategy"
        Live[Live System]
        Snapshot[Snapshots - Every Hour]
        Daily[Daily Backup - Midnight]
        Weekly[Weekly Backup - Sunday]
        Offsite[Offsite Storage - Cloud]
    end
    
    Live --> Snapshot
    Snapshot --> Daily
    Daily --> Weekly
    Weekly --> Offsite
    
    subgraph "Recovery"
        Restore[Restore Process]
        Verify[Verification]
        Switch[Switchover]
    end
    
    Offsite --> Restore
    Restore --> Verify
    Verify --> Switch
```

## Key Architectural Decisions

1. **SQLite Default**: Simple, fast, sufficient for most use cases
2. **Docker Compose**: Easy local development and deployment
3. **JWT Authentication**: Stateless, scalable authentication
4. **File Storage Integration**: Direct blob storage with metadata
5. **Scheduled Functions**: Built-in scheduling without external dependencies
6. **Reactive Database**: Real-time updates via WebSocket
7. **TypeScript Functions**: Type-safe backend development

## Next Steps

- Review the [Docker Setup Guide](02_docker_setup.md) for installation
- Explore the [Database Schema](08_database_schema.md) for data models
- Check the [API Reference](09_api_reference.md) for available functions

---

[← Back to Index](00_index.md) | [Next: Docker Setup →](02_docker_setup.md)