# Convex Self-Hosted Features Guide

## Overview

This guide explains the implemented features in your self-hosted Convex instance, including authentication, file storage, scheduled functions, and components.

## 🔐 Authentication System

### Auth Tables Explained

Your Convex instance includes 6 authentication-related tables:

1. **authAccounts** - Links users to authentication providers
   - Stores provider type (password, OAuth, etc.)
   - Maps provider accounts to user IDs

2. **authSessions** - Active user sessions
   - Tracks login sessions with expiration times
   - Automatically cleaned up when expired

3. **authRefreshTokens** - Session refresh tokens
   - Allows sessions to be refreshed without re-authentication
   - Linked to sessions for security

4. **authVerificationCodes** - Temporary verification codes
   - Used for email/phone verification
   - Auto-expire after 15 minutes
   - Limited to 3 attempts

5. **authVerifiers** - Password and secret storage
   - Stores hashed passwords
   - Uses secure hashing algorithms

6. **authLogs** - Audit trail
   - Records all authentication events
   - Tracks sign-ins, sign-outs, failures
   - Useful for security monitoring

### Authentication Functions

Located in `convex/auth/passwords.ts`:

- `register` - Create new user with password
- `signInWithPassword` - Authenticate with email/password
- `signOutSession` - End user session
- `generateVerificationCode` - Create email/phone verification code
- `verifyCode` - Validate verification code

### Testing Authentication

```python
# Register a new user
manager.mutation("auth/passwords:register", {
    "email": "user@example.com",
    "password": "SecurePass123",
    "name": "John Doe"
})

# Sign in
manager.mutation("auth/passwords:signInWithPassword", {
    "email": "user@example.com",
    "password": "SecurePass123"
})
```

## 📁 File Storage

### File Management System

The file storage system (`convex/files.ts`) provides:

- **generateUploadUrl** - Create secure upload URLs
- **storeFile** - Store file metadata after upload
- **listFiles** - List user's uploaded files
- **getFileUrl** - Get download URL for a file
- **deleteFile** - Remove file and metadata
- **storeMedicalDocument** - Special function for medical documents

### File Upload Flow

1. Generate upload URL (authenticated)
2. Upload file to storage (client-side)
3. Store file metadata in database
4. Access files via secure URLs

## ⏰ Scheduled Functions

### Available Scheduled Tasks

Located in `convex/scheduled.ts`:

1. **cleanupExpiredSessions** - Remove expired user sessions
2. **cleanupExpiredVerificationCodes** - Delete old verification codes
3. **generateDailyStats** - Create daily usage statistics
4. **sendAppointmentReminders** - Check for upcoming appointments
5. **scheduleTask** - Schedule one-time tasks
6. **executeScheduledTask** - Execute scheduled tasks

### Cron Jobs Configuration

Defined in `convex/crons.ts`:

- Session cleanup: Every hour
- Verification code cleanup: Every 30 minutes
- Daily stats: Midnight UTC
- Appointment reminders: 9 AM UTC

### Scheduling Custom Tasks

```python
# Schedule a task for 5 seconds from now
future_time = int((time.time() + 5) * 1000)
manager.mutation("scheduled:scheduleTask", {
    "taskName": "send_reminder",
    "runAt": future_time,
    "payload": {"message": "Remember to check your appointment"}
})
```

## 🧩 Components

### What are Components?

Components are reusable modules that extend Convex functionality. They're configured in `convex.config.ts`.

### Current Configuration

```typescript
// convex.config.ts
import { defineApp } from "convex/server";

const app = defineApp();

// Components can be added here
// app.use(componentName, { name: "alias" });

export default app;
```

### Available Components

Common Convex components include:
- Rate limiting
- Data aggregation
- Search functionality
- Analytics
- Webhooks

## 🩺 Medical Practice Features

### Doctor Management

The system includes comprehensive doctor profiles with:
- License numbers and NPI
- Specialties and certifications
- Hospital affiliations
- Consultation fees
- Availability status

### Current Statistics

- 100 registered users
- 100 doctor profiles
- 13 medical specialties
- 50% accepting new patients

## 📊 Dashboard Pages

### Key Dashboard Sections

1. **Settings > Components** (`http://localhost:6791/settings/components`)
   - View and manage installed components
   - Configure component settings

2. **Data Tables** (`http://localhost:6791/data`)
   - authAccounts - User authentication methods
   - authSessions - Active sessions
   - authRefreshTokens - Session tokens
   - authVerificationCodes - Pending verifications
   - authVerifiers - Password storage
   - authLogs - Security audit trail
   - files - Uploaded file metadata
   - doctors - Medical professional profiles

3. **Functions** (`http://localhost:6791/functions`)
   - auth:signIn - User authentication
   - auth:signOut - End session
   - auth:store - Auth state management
   - files:* - File operations
   - scheduled:* - Scheduled tasks

4. **Files** (`http://localhost:6791/files`)
   - View uploaded files
   - Manage file storage

5. **Schedules** (`http://localhost:6791/schedules`)
   - View scheduled functions
   - Monitor cron jobs
   - Check execution history

## 🧪 Testing with Python

### Run Complete Test Suite

```bash
cd python-management
uv run python test_auth_and_features.py
```

### Individual Tests

```python
from convex_manager import ConvexManager

manager = ConvexManager()

# Test authentication
result = manager.mutation("auth/passwords:register", {...})

# Test scheduled functions
result = manager.mutation("scheduled:cleanupExpiredSessions", {})

# Check statistics
stats = manager.mutation("scheduled:generateDailyStats", {})
```

## 🔒 Security Best Practices

1. **Password Security**
   - Currently using simple hashing (demo only)
   - Production should use bcrypt or argon2

2. **Session Management**
   - Sessions expire after 7 days
   - Automatic cleanup of expired sessions
   - Refresh tokens for extended access

3. **Verification Codes**
   - 15-minute expiration
   - Limited to 3 attempts
   - 6-digit numeric codes

4. **Audit Logging**
   - All auth events logged
   - Includes timestamps and metadata
   - Useful for security monitoring

## 🚀 Next Steps

1. **Add OAuth Providers**
   - Google, GitHub, etc.
   - Configure in auth.config.js

2. **Implement File Quotas**
   - Limit storage per user
   - Track usage statistics

3. **Enhanced Scheduling**
   - Add more cron jobs
   - Implement retry logic

4. **Install Components**
   - Rate limiting for API protection
   - Search for better queries
   - Analytics for usage tracking

## 📚 Resources

- [Convex Documentation](https://docs.convex.dev)
- [Components Guide](https://docs.convex.dev/components)
- [Auth Documentation](https://docs.convex.dev/auth)
- [File Storage](https://docs.convex.dev/file-storage)
- [Scheduled Functions](https://docs.convex.dev/scheduling)

## Support

For issues or questions:
- Check logs: `docker compose logs -f backend`
- Dashboard: `http://localhost:6791`
- Management API: Use `convex_manager.py`