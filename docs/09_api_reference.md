# API Reference

## Overview

Complete API reference for all Convex functions including queries, mutations, actions, and internal functions.

## 🔌 API Endpoints

### Base URLs

| Environment | URL |
|------------|-----|
| Backend API | http://127.0.0.1:3210 |
| HTTP Actions | http://127.0.0.1:3211 |
| Dashboard | http://localhost:6791 |
| WebSocket | ws://127.0.0.1:3210 |

### Authentication Headers

```http
POST /api/query
Content-Type: application/json
Convex-Client: your-client-id

{
  "path": "function:name",
  "args": {},
  "adminKey": "convex-self-hosted|..."
}
```

## 📖 User Management

### users:create

Create a new user account.

```typescript
// Mutation
users:create

// Arguments
{
  email: string;
  password: string;
  name?: string;
  phone?: string;
}

// Returns
{
  id: Id<"users">;
  email: string;
  name?: string;
  createdAt: number;
}

// Example
const user = await mutation("users:create", {
  email: "john@example.com",
  password: "secure123",
  name: "John Doe"
});
```

### users:get

Get user by ID.

```typescript
// Query
users:get

// Arguments
{
  userId: Id<"users">;
}

// Returns
{
  _id: Id<"users">;
  email?: string;
  name?: string;
  phone?: string;
  emailVerificationTime?: number;
  phoneVerificationTime?: number;
  isAnonymous?: boolean;
  createdAt?: number;
}
```

### users:list

List all users with pagination.

```typescript
// Query
users:list

// Arguments
{
  limit?: number;  // Default: 50
  offset?: number; // Default: 0
  filter?: {
    status?: "active" | "suspended" | "deleted";
    isAnonymous?: boolean;
    verified?: boolean;
  };
  sort?: "createdAt" | "name" | "email";
  order?: "asc" | "desc";
}

// Returns
{
  items: User[];
  total: number;
  hasMore: boolean;
}
```

### users:update

Update user profile.

```typescript
// Mutation
users:update

// Arguments
{
  userId: Id<"users">;
  updates: {
    name?: string;
    phone?: string;
    bio?: string;
    avatarUrl?: string;
    address?: {
      street: string;
      city: string;
      state: string;
      zipCode: string;
      country: string;
    };
  };
}

// Returns
{
  success: boolean;
  user: User;
}
```

### users:delete

Soft delete a user account.

```typescript
// Mutation
users:delete

// Arguments
{
  userId: Id<"users">;
  reason?: string;
}

// Returns
{
  success: boolean;
  deletedAt: number;
}
```

### users:getCurrentUser

Get currently authenticated user.

```typescript
// Query
users:getCurrentUser

// Arguments
{} // No arguments needed

// Returns
User | null
```

## 🔐 Authentication

### auth:signUp

Register a new user account.

```typescript
// Mutation
auth:signUp

// Arguments
{
  email: string;
  password: string;
  name?: string;
  phone?: string;
}

// Returns
{
  userId: Id<"users">;
  sessionId: Id<"authSessions">;
  jwt: string;
  refreshToken: string;
}
```

### auth:signIn

Sign in with credentials.

```typescript
// Mutation
auth:signIn

// Arguments
{
  email: string;
  password: string;
}

// Returns
{
  sessionId: Id<"authSessions">;
  jwt: string;
  refreshToken: string;
  user: User;
}
```

### auth:signOut

Sign out and invalidate session.

```typescript
// Mutation
auth:signOut

// Arguments
{
  sessionId?: Id<"authSessions">; // Current session if not provided
}

// Returns
{
  success: boolean;
}
```

### auth:refreshSession

Refresh authentication tokens.

```typescript
// Mutation
auth:refreshSession

// Arguments
{
  refreshToken: string;
}

// Returns
{
  jwt: string;
  refreshToken: string;
  expiresIn: number;
}
```

### auth:verifyEmail

Verify email with code.

```typescript
// Mutation
auth:verifyEmail

// Arguments
{
  code: string;
  email?: string;
}

// Returns
{
  success: boolean;
  verifiedAt: number;
}
```

### auth:sendVerificationCode

Send verification code via email/SMS.

```typescript
// Mutation
auth:sendVerificationCode

// Arguments
{
  type: "email" | "phone";
  target: string; // Email or phone number
}

// Returns
{
  success: boolean;
  expiresIn: number; // Seconds
}
```

## 🏥 Doctor Management

### doctors:create

Create doctor profile.

```typescript
// Mutation
doctors:create

// Arguments
{
  userId: Id<"users">;
  licenseNumber: string;
  specialty: string;
  yearsOfExperience: number;
  education: string;
  certifications: string[];
  languages: string[];
  hospitalAffiliation: string;
  acceptingPatients: boolean;
  consultationFee: number;
  availability: {
    monday?: string;
    tuesday?: string;
    wednesday?: string;
    thursday?: string;
    friday?: string;
    saturday?: string;
    sunday?: string;
  };
  bio: string;
}

// Returns
{
  id: Id<"doctors">;
  userId: Id<"users">;
  // ... all doctor fields
}
```

### doctors:list

List doctors with filters.

```typescript
// Query
doctors:list

// Arguments
{
  limit?: number;
  offset?: number;
  filters?: {
    specialty?: string;
    acceptingPatients?: boolean;
    minRating?: number;
    hospital?: string;
    language?: string;
  };
  sort?: "rating" | "experience" | "fee" | "name";
  order?: "asc" | "desc";
}

// Returns
{
  items: Doctor[];
  total: number;
  hasMore: boolean;
}
```

### doctors:search

Search doctors by query.

```typescript
// Query
doctors:search

// Arguments
{
  query: string;
  limit?: number;
  filters?: {
    specialty?: string;
    location?: string;
    insurance?: string;
  };
}

// Returns
{
  results: Doctor[];
  total: number;
  suggestions: string[];
}
```

### doctors:getByUserId

Get doctor profile by user ID.

```typescript
// Query
doctors:getByUserId

// Arguments
{
  userId: Id<"users">;
}

// Returns
Doctor | null
```

### doctors:updateAvailability

Update doctor availability.

```typescript
// Mutation
doctors:updateAvailability

// Arguments
{
  doctorId: Id<"doctors">;
  availability: {
    monday?: string;
    tuesday?: string;
    wednesday?: string;
    thursday?: string;
    friday?: string;
    saturday?: string;
    sunday?: string;
  };
}

// Returns
{
  success: boolean;
  availability: object;
}
```

## 📁 File Storage

### files:generateUploadUrl

Generate URL for file upload.

```typescript
// Mutation
files:generateUploadUrl

// Arguments
{} // No arguments

// Returns
{
  url: string;
  expires: number;
}
```

### files:storeFile

Store file metadata after upload.

```typescript
// Mutation
files:storeFile

// Arguments
{
  storageId: string;
  folder: string;
  filename: string;
  mimeType: string;
  size: number;
  description?: string;
  tags?: string[];
  patientId?: Id<"users">;
  category?: string;
}

// Returns
{
  id: Id<"files">;
  storageId: string;
  url: string;
}
```

### files:getFile

Get file by ID.

```typescript
// Query
files:getFile

// Arguments
{
  fileId: Id<"files">;
}

// Returns
{
  _id: Id<"files">;
  filename: string;
  url: string;
  size: number;
  mimeType: string;
  // ... other fields
}
```

### files:getFilesByFolder

Get files in a folder.

```typescript
// Query
files:getFilesByFolder

// Arguments
{
  folder: string;
  limit?: number;
  offset?: number;
  sort?: "name" | "date" | "size";
  order?: "asc" | "desc";
}

// Returns
{
  items: File[];
  total: number;
  totalSize: number;
}
```

### files:deleteFile

Delete a file.

```typescript
// Mutation
files:deleteFile

// Arguments
{
  fileId: Id<"files">;
}

// Returns
{
  success: boolean;
  deletedAt: number;
}
```

### files:shareFile

Share file with another user.

```typescript
// Mutation
files:shareFile

// Arguments
{
  fileId: Id<"files">;
  shareWith: Id<"users"> | string; // User ID or email
  permission: "view" | "edit";
  expiresIn?: number; // Hours
}

// Returns
{
  shareId: Id<"fileShares">;
  shareUrl: string;
  expiresAt?: number;
}
```

## ⏰ Scheduled Functions

### permanentScheduled:createPermanentScheduledTasks

Create long-duration scheduled tasks.

```typescript
// Mutation
permanentScheduled:createPermanentScheduledTasks

// Arguments
{} // No arguments

// Returns
{
  message: string;
  tasks: Array<{
    name: string;
    id: string;
    runsIn: string;
  }>;
}
```

### permanentScheduled:createDelayedTasks

Create short-duration delayed tasks.

```typescript
// Mutation
permanentScheduled:createDelayedTasks

// Arguments
{} // No arguments

// Returns
{
  message: string;
  tasks: Array<{
    name: string;
    id: string;
    delay: string;
  }>;
}
```

### permanentScheduled:getScheduledFunctions

Query scheduled functions.

```typescript
// Query
permanentScheduled:getScheduledFunctions

// Arguments
{
  limit?: number;
  state?: "pending" | "running" | "completed" | "failed";
}

// Returns
{
  total: number;
  functions: Array<{
    id: string;
    functionName: string;
    scheduledTime: number;
    state: string;
    args: any;
  }>;
}
```

### permanentScheduled:cancelScheduledFunction

Cancel a scheduled function.

```typescript
// Mutation
permanentScheduled:cancelScheduledFunction

// Arguments
{
  functionId: string;
}

// Returns
{
  cancelled: boolean;
}
```

## 📊 Analytics & Monitoring

### stats:getDashboardStats

Get dashboard statistics.

```typescript
// Query
stats:getDashboardStats

// Arguments
{} // No arguments

// Returns
{
  userCount: number;
  doctorCount: number;
  fileCount: number;
  appointmentCount: number;
  activeSessionCount: number;
  totalStorage: number;
  todayActivity: {
    newUsers: number;
    logins: number;
    filesUploaded: number;
  };
}
```

### metrics:getRealtimeMetrics

Get real-time metrics.

```typescript
// Query
metrics:getRealtimeMetrics

// Arguments
{
  window: number; // Minutes (e.g., 60 for last hour)
  interval?: number; // Data point interval in minutes
}

// Returns
{
  timestamps: number[];
  activeUsers: number[];
  apiRequests: number[];
  errorRate: number[];
  avgResponseTime: number[];
}
```

### authLogs:getRecent

Get recent authentication logs.

```typescript
// Query
authLogs:getRecent

// Arguments
{
  limit?: number;
  userId?: Id<"users">;
  action?: string;
  success?: boolean;
}

// Returns
Array<{
  _id: Id<"authLogs">;
  action: string;
  userId?: Id<"users">;
  timestamp: number;
  success: boolean;
  error?: string;
  metadata?: any;
}>
```

### authLogs:getByAction

Get logs by action type.

```typescript
// Query
authLogs:getByAction

// Arguments
{
  action: string;
  limit?: number;
  since?: number; // Timestamp
}

// Returns
{
  logs: AuthLog[];
  total: number;
}
```

## 🏥 Medical Operations

### appointments:create

Create an appointment.

```typescript
// Mutation
appointments:create

// Arguments
{
  doctorId: Id<"doctors">;
  patientId: Id<"users">;
  scheduledAt: number;
  duration: number; // minutes
  type: "consultation" | "follow-up" | "procedure" | "emergency" | "telemedicine";
  reason: string;
  symptoms?: string[];
  location?: "clinic" | "hospital" | "online" | "home-visit";
}

// Returns
{
  id: Id<"appointments">;
  confirmationCode: string;
  // ... appointment details
}
```

### appointments:list

List appointments.

```typescript
// Query
appointments:list

// Arguments
{
  doctorId?: Id<"doctors">;
  patientId?: Id<"users">;
  status?: "scheduled" | "confirmed" | "completed" | "cancelled";
  from?: number; // Start date timestamp
  to?: number; // End date timestamp
  limit?: number;
}

// Returns
{
  items: Appointment[];
  total: number;
}
```

### prescriptions:create

Create a prescription.

```typescript
// Mutation
prescriptions:create

// Arguments
{
  doctorId: Id<"doctors">;
  patientId: Id<"users">;
  appointmentId?: Id<"appointments">;
  medications: Array<{
    name: string;
    strength: string;
    dosage: string;
    frequency: string;
    duration: string;
    quantity: number;
    instructions: string;
    refills: number;
  }>;
  instructions: string;
  validUntil: number;
}

// Returns
{
  id: Id<"prescriptions">;
  prescriptionNumber: string;
  // ... prescription details
}
```

## 🔧 System Administration

### system:checkAdminKey

Verify admin key validity.

```typescript
// Query
system:checkAdminKey

// Arguments
{} // Admin key passed in request

// Returns
{
  valid: boolean;
  instanceName?: string;
}
```

### system:getVersion

Get system version information.

```typescript
// Query
system:getVersion

// Arguments
{} // No arguments

// Returns
{
  version: string;
  buildDate: string;
  features: string[];
}
```

### system:runMaintenance

Run system maintenance tasks.

```typescript
// Action
system:runMaintenance

// Arguments
{
  tasks: Array<"cleanup" | "optimize" | "backup" | "vacuum">;
  dryRun?: boolean;
}

// Returns
{
  success: boolean;
  tasksCompleted: string[];
  duration: number; // milliseconds
  report: object;
}
```

## 🐍 Python Client Usage

### Basic Example

```python
from convex_manager import ConvexManager

# Initialize client
manager = ConvexManager()

# Query
users = manager.query("users:list", {"limit": 10})

# Mutation
user = manager.mutation("users:create", {
    "email": "test@example.com",
    "password": "secure123",
    "name": "Test User"
})

# Action
result = manager.action("system:runMaintenance", {
    "tasks": ["cleanup"],
    "dryRun": True
})
```

### Error Handling

```python
try:
    result = manager.mutation("users:create", data)
except Exception as e:
    print(f"Error: {e}")
    # Handle error
```

## 🔄 WebSocket Subscriptions

### JavaScript Client

```javascript
import { ConvexReactClient } from "convex/react";

const client = new ConvexReactClient(process.env.NEXT_PUBLIC_CONVEX_URL);

// Subscribe to real-time updates
const unsubscribe = client.onUpdate(
  api.users.list,
  { limit: 10 },
  (data) => {
    console.log("Users updated:", data);
  }
);

// Cleanup
unsubscribe();
```

## 📝 Response Formats

### Success Response

```json
{
  "status": "success",
  "value": {
    // Function return value
  }
}
```

### Error Response

```json
{
  "status": "error",
  "error": {
    "message": "Error description",
    "code": "ERROR_CODE",
    "details": {}
  }
}
```

## 🔒 Rate Limiting

| Endpoint Type | Rate Limit |
|--------------|------------|
| Query | 1000 req/min |
| Mutation | 500 req/min |
| Action | 100 req/min |
| File Upload | 50 req/min |

## Next Steps

- Review [Deployment Guide](10_deployment_guide.md) for production
- Check [Troubleshooting](11_troubleshooting.md) for error handling
- See [Database Schema](08_database_schema.md) for data models

---

[← Previous: Database Schema](08_database_schema.md) | [Back to Index](00_index.md) | [Next: Deployment Guide →](10_deployment_guide.md)