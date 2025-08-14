# Database Schema

## Overview

Complete database schema documentation for the self-hosted Convex backend, including all tables, relationships, indexes, and data types.

## 📊 Schema Overview

```mermaid
erDiagram
    users ||--o{ authSessions : has
    users ||--o{ authAccounts : has
    users ||--o{ authRefreshTokens : through
    users ||--o{ profiles : has
    users ||--o{ doctors : is
    users ||--o{ files : owns
    users ||--o{ messages : sends
    
    authSessions ||--o{ authRefreshTokens : has
    authAccounts ||--o{ authVerifiers : has
    authAccounts ||--o{ authVerificationCodes : has
    
    doctors ||--o{ appointments : manages
    doctors ||--o{ prescriptions : writes
    doctors ||--o{ patientRecords : creates
    
    files ||--o{ fileVersions : has
    files ||--o{ fileTags : has
    files ||--o{ fileShares : has
    
    appointments ||--o{ appointmentReminders : has
    prescriptions ||--o{ medications : contains
```

## 📋 Core Tables

### users

Primary user table containing authentication and basic profile information.

```typescript
// convex/schema.ts
users: defineTable({
  // Identity
  email: v.optional(v.string()),
  name: v.optional(v.string()),
  phone: v.optional(v.string()),
  
  // Verification
  emailVerificationTime: v.optional(v.number()),
  phoneVerificationTime: v.optional(v.number()),
  
  // Auth flags
  isAnonymous: v.optional(v.boolean()),
  
  // Profile
  avatarUrl: v.optional(v.string()),
  bio: v.optional(v.string()),
  dateOfBirth: v.optional(v.string()),
  gender: v.optional(v.string()),
  address: v.optional(v.object({
    street: v.string(),
    city: v.string(),
    state: v.string(),
    zipCode: v.string(),
    country: v.string(),
  })),
  
  // Metadata
  createdAt: v.optional(v.number()),
  updatedAt: v.optional(v.number()),
  lastLoginAt: v.optional(v.number()),
  status: v.optional(v.union(
    v.literal("active"),
    v.literal("suspended"),
    v.literal("deleted")
  )),
})
.index("by_email", ["email"])
.index("by_phone", ["phone"])
.index("by_status", ["status"])
.index("by_created", ["createdAt"]),
```

### doctors

Medical professional profiles linked to user accounts.

```typescript
doctors: defineTable({
  // Relationship
  userId: v.id("users"),
  
  // Professional Info
  licenseNumber: v.string(),
  specialty: v.string(),
  subSpecialties: v.optional(v.array(v.string())),
  yearsOfExperience: v.number(),
  
  // Education
  education: v.string(),
  medicalSchool: v.string(),
  graduationYear: v.number(),
  residency: v.optional(v.string()),
  fellowship: v.optional(v.string()),
  
  // Certifications
  certifications: v.array(v.string()),
  boardCertifications: v.optional(v.array(v.object({
    board: v.string(),
    specialty: v.string(),
    year: v.number(),
    expiry: v.optional(v.number()),
  }))),
  
  // Practice Info
  hospitalAffiliation: v.string(),
  clinicAddress: v.optional(v.object({
    name: v.string(),
    street: v.string(),
    city: v.string(),
    state: v.string(),
    zipCode: v.string(),
  })),
  
  // Availability
  acceptingPatients: v.boolean(),
  consultationFee: v.number(),
  insuranceAccepted: v.optional(v.array(v.string())),
  languages: v.array(v.string()),
  
  // Schedule
  availability: v.object({
    monday: v.optional(v.string()),
    tuesday: v.optional(v.string()),
    wednesday: v.optional(v.string()),
    thursday: v.optional(v.string()),
    friday: v.optional(v.string()),
    saturday: v.optional(v.string()),
    sunday: v.optional(v.string()),
  }),
  
  // Professional Summary
  bio: v.string(),
  specialInterests: v.optional(v.array(v.string())),
  publications: v.optional(v.array(v.string())),
  awards: v.optional(v.array(v.string())),
  
  // Ratings
  rating: v.number(),
  reviewCount: v.number(),
  
  // Metadata
  verifiedAt: v.optional(v.number()),
  profileCompleteness: v.optional(v.number()),
})
.index("by_user", ["userId"])
.index("by_specialty", ["specialty"])
.index("by_accepting", ["acceptingPatients"])
.index("by_rating", ["rating"])
.index("by_hospital", ["hospitalAffiliation"]),
```

## 🔐 Authentication Tables

### authSessions

Active user sessions.

```typescript
authSessions: defineTable({
  userId: v.id("users"),
  sessionToken: v.optional(v.string()),
  expirationTime: v.number(),
  
  // Session info
  ipAddress: v.optional(v.string()),
  userAgent: v.optional(v.string()),
  deviceId: v.optional(v.string()),
  deviceName: v.optional(v.string()),
  
  // Metadata
  createdAt: v.number(),
  lastActivityAt: v.optional(v.number()),
})
.index("by_user", ["userId"])
.index("by_token", ["sessionToken"])
.index("by_expiration", ["expirationTime"]),
```

### authAccounts

External authentication provider accounts.

```typescript
authAccounts: defineTable({
  userId: v.id("users"),
  provider: v.string(),
  providerAccountId: v.string(),
  
  // Provider data
  accessToken: v.optional(v.string()),
  refreshToken: v.optional(v.string()),
  expiresAt: v.optional(v.number()),
  tokenType: v.optional(v.string()),
  scope: v.optional(v.string()),
  
  // Verification
  emailVerified: v.optional(v.boolean()),
  phoneVerified: v.optional(v.boolean()),
  
  // Metadata
  createdAt: v.number(),
  updatedAt: v.number(),
})
.index("by_user", ["userId"])
.index("by_provider", ["provider", "providerAccountId"]),
```

### authRefreshTokens

Refresh tokens for session management.

```typescript
authRefreshTokens: defineTable({
  sessionId: v.id("authSessions"),
  token: v.string(),
  expirationTime: v.number(),
  
  // Usage tracking
  usedAt: v.optional(v.number()),
  revokedAt: v.optional(v.number()),
  
  // Metadata
  createdAt: v.number(),
})
.index("by_session", ["sessionId"])
.index("by_token", ["token"])
.index("by_expiration", ["expirationTime"]),
```

### authVerificationCodes

Email/SMS verification codes.

```typescript
authVerificationCodes: defineTable({
  accountId: v.id("authAccounts"),
  code: v.string(),
  type: v.union(v.literal("email"), v.literal("phone")),
  
  // Target
  emailToVerify: v.optional(v.string()),
  phoneToVerify: v.optional(v.string()),
  
  // Expiration
  expirationTime: v.number(),
  attempts: v.number(),
  
  // Status
  verifiedAt: v.optional(v.number()),
  
  // Metadata
  createdAt: v.number(),
})
.index("by_account", ["accountId"])
.index("by_code", ["code"])
.index("by_expiration", ["expirationTime"]),
```

### authLogs

Audit log for all authentication events.

```typescript
authLogs: defineTable({
  action: v.string(),
  userId: v.optional(v.id("users")),
  sessionId: v.optional(v.id("authSessions")),
  
  // Request info
  ipAddress: v.optional(v.string()),
  userAgent: v.optional(v.string()),
  
  // Result
  success: v.boolean(),
  error: v.optional(v.string()),
  
  // Additional data
  metadata: v.optional(v.any()),
  
  // Timestamp
  timestamp: v.number(),
})
.index("by_user", ["userId"])
.index("by_action", ["action"])
.index("by_timestamp", ["timestamp"])
.index("by_success", ["success"]),
```

## 📁 File Storage Tables

### files

File metadata and storage references.

```typescript
files: defineTable({
  // Storage
  storageId: v.string(),
  folder: v.string(),
  
  // Ownership
  userId: v.id("users"),
  
  // File info
  filename: v.string(),
  originalName: v.string(),
  mimeType: v.string(),
  size: v.number(),
  
  // Metadata
  description: v.optional(v.string()),
  isPublic: v.boolean(),
  metadata: v.optional(v.any()),
  
  // Medical specific
  patientId: v.optional(v.id("users")),
  category: v.optional(v.union(
    v.literal("medical-record"),
    v.literal("lab-result"),
    v.literal("prescription"),
    v.literal("imaging"),
    v.literal("insurance"),
    v.literal("consent-form"),
    v.literal("report"),
    v.literal("certificate"),
    v.literal("other")
  )),
  
  // Timestamps
  uploadedAt: v.number(),
  lastModified: v.number(),
  lastAccessedAt: v.optional(v.number()),
})
.index("by_user", ["userId"])
.index("by_folder", ["folder"])
.index("by_user_folder", ["userId", "folder"])
.index("by_storage", ["storageId"])
.index("by_patient", ["patientId"])
.index("by_category", ["category"]),
```

### fileVersions

Version history for files.

```typescript
fileVersions: defineTable({
  fileId: v.id("files"),
  storageId: v.string(),
  version: v.number(),
  
  // Change tracking
  uploadedAt: v.number(),
  uploadedBy: v.id("users"),
  changeLog: v.string(),
  
  // Size tracking
  size: v.number(),
  sizeDelta: v.number(),
})
.index("by_file", ["fileId"])
.index("by_version", ["fileId", "version"]),
```

### fileTags

Tagging system for files.

```typescript
fileTags: defineTable({
  fileId: v.id("files"),
  tag: v.string(),
  
  // Metadata
  addedAt: v.number(),
  addedBy: v.id("users"),
})
.index("by_file", ["fileId"])
.index("by_tag", ["tag"])
.index("by_file_tag", ["fileId", "tag"]),
```

## 🏥 Medical Tables

### appointments

Patient appointments with doctors.

```typescript
appointments: defineTable({
  // Participants
  doctorId: v.id("doctors"),
  patientId: v.id("users"),
  
  // Schedule
  scheduledAt: v.number(),
  duration: v.number(), // minutes
  
  // Type
  type: v.union(
    v.literal("consultation"),
    v.literal("follow-up"),
    v.literal("procedure"),
    v.literal("emergency"),
    v.literal("telemedicine")
  ),
  
  // Status
  status: v.union(
    v.literal("scheduled"),
    v.literal("confirmed"),
    v.literal("in-progress"),
    v.literal("completed"),
    v.literal("cancelled"),
    v.literal("no-show")
  ),
  
  // Details
  reason: v.string(),
  notes: v.optional(v.string()),
  symptoms: v.optional(v.array(v.string())),
  
  // Location
  location: v.optional(v.union(
    v.literal("clinic"),
    v.literal("hospital"),
    v.literal("online"),
    v.literal("home-visit")
  )),
  roomNumber: v.optional(v.string()),
  
  // Metadata
  createdAt: v.number(),
  updatedAt: v.number(),
  confirmedAt: v.optional(v.number()),
  completedAt: v.optional(v.number()),
  cancelledAt: v.optional(v.number()),
  cancellationReason: v.optional(v.string()),
})
.index("by_doctor", ["doctorId"])
.index("by_patient", ["patientId"])
.index("by_scheduled", ["scheduledAt"])
.index("by_status", ["status"])
.index("by_doctor_date", ["doctorId", "scheduledAt"]),
```

### prescriptions

Medical prescriptions issued by doctors.

```typescript
prescriptions: defineTable({
  // Participants
  doctorId: v.id("doctors"),
  patientId: v.id("users"),
  appointmentId: v.optional(v.id("appointments")),
  
  // Prescription details
  prescriptionNumber: v.string(),
  dateIssued: v.number(),
  validUntil: v.number(),
  
  // Status
  status: v.union(
    v.literal("active"),
    v.literal("filled"),
    v.literal("partially-filled"),
    v.literal("expired"),
    v.literal("cancelled")
  ),
  
  // Pharmacy
  pharmacyId: v.optional(v.string()),
  pharmacyName: v.optional(v.string()),
  filledAt: v.optional(v.number()),
  
  // Notes
  instructions: v.string(),
  notes: v.optional(v.string()),
  
  // Metadata
  createdAt: v.number(),
  updatedAt: v.number(),
})
.index("by_doctor", ["doctorId"])
.index("by_patient", ["patientId"])
.index("by_appointment", ["appointmentId"])
.index("by_status", ["status"])
.index("by_number", ["prescriptionNumber"]),
```

### medications

Individual medications in prescriptions.

```typescript
medications: defineTable({
  prescriptionId: v.id("prescriptions"),
  
  // Drug info
  name: v.string(),
  genericName: v.optional(v.string()),
  strength: v.string(),
  form: v.string(), // tablet, capsule, liquid, etc.
  
  // Dosage
  dosage: v.string(),
  frequency: v.string(),
  duration: v.string(),
  quantity: v.number(),
  
  // Instructions
  instructions: v.string(),
  withFood: v.optional(v.boolean()),
  warnings: v.optional(v.array(v.string())),
  
  // Refills
  refills: v.number(),
  refillsRemaining: v.number(),
  
  // Substitution
  allowGeneric: v.boolean(),
})
.index("by_prescription", ["prescriptionId"])
.index("by_name", ["name"]),
```

## 📊 Analytics Tables

### systemStats

System-wide statistics and metrics.

```typescript
systemStats: defineTable({
  // Metrics
  userCount: v.number(),
  doctorCount: v.number(),
  fileCount: v.number(),
  appointmentCount: v.number(),
  sessionCount: v.number(),
  
  // Storage
  totalStorageBytes: v.number(),
  
  // Activity
  dailyActiveUsers: v.number(),
  weeklyActiveUsers: v.number(),
  monthlyActiveUsers: v.number(),
  
  // Timestamp
  timestamp: v.number(),
  date: v.string(), // YYYY-MM-DD
})
.index("by_date", ["date"])
.index("by_timestamp", ["timestamp"]),
```

### userActivity

User activity tracking.

```typescript
userActivity: defineTable({
  userId: v.id("users"),
  action: v.string(),
  
  // Context
  entityType: v.optional(v.string()),
  entityId: v.optional(v.string()),
  
  // Metadata
  metadata: v.optional(v.any()),
  
  // Request info
  ipAddress: v.optional(v.string()),
  userAgent: v.optional(v.string()),
  
  // Timestamp
  timestamp: v.number(),
})
.index("by_user", ["userId"])
.index("by_action", ["action"])
.index("by_timestamp", ["timestamp"])
.index("by_user_time", ["userId", "timestamp"]),
```

## 🔄 Migration Guide

### Schema Updates

```typescript
// migrations/add_new_field.ts
import { internalMutation } from "../_generated/server";

export const addFieldToUsers = internalMutation({
  handler: async (ctx) => {
    const users = await ctx.db.query("users").collect();
    
    for (const user of users) {
      await ctx.db.patch(user._id, {
        newField: "default_value",
      });
    }
    
    return { migrated: users.length };
  },
});
```

### Data Validation

```typescript
// utils/validation.ts
import { ConvexError } from "convex/values";

export function validateEmail(email: string): boolean {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(email)) {
    throw new ConvexError("Invalid email format");
  }
  return true;
}

export function validatePhone(phone: string): boolean {
  const phoneRegex = /^\+?[1-9]\d{1,14}$/;
  if (!phoneRegex.test(phone)) {
    throw new ConvexError("Invalid phone format");
  }
  return true;
}
```

## 📈 Index Optimization

### Query Performance

```typescript
// Optimized queries using indexes

// Fast user lookup by email
const user = await ctx.db
  .query("users")
  .withIndex("by_email", (q) => q.eq("email", email))
  .unique();

// Fast doctor search by specialty
const doctors = await ctx.db
  .query("doctors")
  .withIndex("by_specialty", (q) => q.eq("specialty", specialty))
  .filter((q) => q.eq(q.field("acceptingPatients"), true))
  .take(10);

// Fast file retrieval by folder
const files = await ctx.db
  .query("files")
  .withIndex("by_user_folder", (q) =>
    q.eq("userId", userId).eq("folder", folder)
  )
  .order("desc")
  .take(50);
```

## 🔒 Security Considerations

1. **PII Protection**: Encrypt sensitive fields
2. **Access Control**: Implement row-level security
3. **Audit Logging**: Track all data modifications
4. **Data Retention**: Implement deletion policies
5. **Backup Strategy**: Regular automated backups

## Next Steps

- Review [API Reference](09_api_reference.md) for CRUD operations
- Check [Deployment Guide](10_deployment_guide.md) for production
- See [Troubleshooting](11_troubleshooting.md) for common issues

---

[← Previous: NextJS Integration](07_nextjs_integration.md) | [Back to Index](00_index.md) | [Next: API Reference →](09_api_reference.md)