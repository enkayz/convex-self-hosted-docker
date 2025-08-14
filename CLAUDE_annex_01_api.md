# CLAUDE_annex_01_api.md - API Development Patterns

## 🎯 Purpose
Detailed API development patterns for Convex backend services. Use these patterns for consistent, performant, and secure API development.

## 📌 Core API Patterns

### Query Functions (Read Operations)
```typescript
// convex/api/users.ts
import { query } from "../_generated/server";
import { v } from "convex/values";

export const getUser = query({
  args: {
    userId: v.id("users"),
  },
  handler: async (ctx, args) => {
    // ALWAYS check permissions
    const requesterId = await getUserId(ctx);
    if (!requesterId) return null;
    
    // Use indexed queries for performance
    const user = await ctx.db.get(args.userId);
    
    // Filter sensitive data
    if (user) {
      const { password, ...safeUser } = user;
      return safeUser;
    }
    
    return null;
  },
});

// List with pagination
export const listUsers = query({
  args: {
    limit: v.optional(v.number()),
    cursor: v.optional(v.string()),
    filter: v.optional(v.object({
      status: v.optional(v.string()),
      role: v.optional(v.string()),
    })),
  },
  handler: async (ctx, args) => {
    const limit = args.limit || 10;
    
    let query = ctx.db.query("users");
    
    // Apply filters
    if (args.filter?.status) {
      query = query.withIndex("by_status", q => 
        q.eq("status", args.filter!.status!)
      );
    }
    
    // Paginate
    const results = await query.paginate({
      cursor: args.cursor,
      numItems: limit,
    });
    
    return results;
  },
});
```

### Mutation Functions (Write Operations)
```typescript
// convex/api/users.ts
import { mutation } from "../_generated/server";
import { ConvexError } from "convex/values";

export const createUser = mutation({
  args: {
    email: v.string(),
    password: v.string(),
    name: v.optional(v.string()),
    metadata: v.optional(v.any()),
  },
  handler: async (ctx, args) => {
    // Input validation
    if (!isValidEmail(args.email)) {
      throw new ConvexError("Invalid email format");
    }
    
    if (args.password.length < 8) {
      throw new ConvexError("Password must be at least 8 characters");
    }
    
    // Check uniqueness
    const existing = await ctx.db
      .query("users")
      .withIndex("by_email", q => q.eq("email", args.email))
      .unique();
    
    if (existing) {
      throw new ConvexError("Email already exists");
    }
    
    // Hash password
    const hashedPassword = await hashPassword(args.password);
    
    // Create user with transaction
    const userId = await ctx.db.insert("users", {
      email: args.email,
      password: hashedPassword,
      name: args.name,
      metadata: args.metadata,
      createdAt: Date.now(),
      updatedAt: Date.now(),
    });
    
    // Create related records
    await ctx.db.insert("profiles", {
      userId,
      bio: "",
      avatar: null,
    });
    
    // Log action
    await ctx.db.insert("authLogs", {
      action: "user:created",
      userId,
      timestamp: Date.now(),
      success: true,
    });
    
    return userId;
  },
});
```

### Action Functions (Side Effects)
```typescript
// convex/api/notifications.ts
import { action } from "../_generated/server";
import { api } from "../_generated/api";

export const sendNotification = action({
  args: {
    userId: v.id("users"),
    type: v.string(),
    data: v.any(),
  },
  handler: async (ctx, args) => {
    // Get user from database
    const user = await ctx.runQuery(api.users.getUser, {
      userId: args.userId,
    });
    
    if (!user) {
      throw new Error("User not found");
    }
    
    // External API call
    const response = await fetch("https://api.sendgrid.com/v3/mail/send", {
      method: "POST",
      headers: {
        "Authorization": `Bearer ${process.env.SENDGRID_API_KEY}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        to: user.email,
        from: "noreply@example.com",
        subject: getSubject(args.type),
        html: renderTemplate(args.type, args.data),
      }),
    });
    
    if (!response.ok) {
      throw new Error("Failed to send notification");
    }
    
    // Log the action
    await ctx.runMutation(api.logs.create, {
      type: "notification:sent",
      userId: args.userId,
      metadata: { type: args.type },
    });
    
    return { success: true };
  },
});
```

## 🔥 Advanced Patterns

### Batch Operations
```typescript
export const batchUpdate = mutation({
  args: {
    updates: v.array(v.object({
      id: v.id("users"),
      data: v.any(),
    })),
  },
  handler: async (ctx, args) => {
    const results = [];
    
    // Use transaction for atomicity
    for (const update of args.updates) {
      try {
        await ctx.db.patch(update.id, {
          ...update.data,
          updatedAt: Date.now(),
        });
        results.push({ id: update.id, success: true });
      } catch (error) {
        results.push({ 
          id: update.id, 
          success: false, 
          error: error.message 
        });
      }
    }
    
    return results;
  },
});
```

### Aggregation Queries
```typescript
export const getStatistics = query({
  handler: async (ctx) => {
    // Parallel queries for performance
    const [userCount, fileCount, sessionCount] = await Promise.all([
      ctx.db.query("users").count(),
      ctx.db.query("files").count(),
      ctx.db.query("authSessions")
        .filter(q => q.gt(q.field("expirationTime"), Date.now()))
        .count(),
    ]);
    
    // Complex aggregation
    const usersByStatus = await ctx.db
      .query("users")
      .collect()
      .then(users => {
        const grouped = {};
        users.forEach(user => {
          grouped[user.status] = (grouped[user.status] || 0) + 1;
        });
        return grouped;
      });
    
    return {
      totals: {
        users: userCount,
        files: fileCount,
        activeSessions: sessionCount,
      },
      breakdown: {
        usersByStatus,
      },
      timestamp: Date.now(),
    };
  },
});
```

### Real-time Subscriptions
```typescript
// Reactive query that updates automatically
export const watchUserActivity = query({
  args: {
    userId: v.id("users"),
  },
  handler: async (ctx, args) => {
    // This automatically becomes reactive
    const activities = await ctx.db
      .query("activities")
      .withIndex("by_user", q => q.eq("userId", args.userId))
      .order("desc")
      .take(50);
    
    return activities;
  },
});
```

## 🔐 Authentication Patterns

### Protected Endpoints
```typescript
// Helper function
async function requireAuth(ctx) {
  const identity = await ctx.auth.getUserIdentity();
  if (!identity) {
    throw new ConvexError("Authentication required");
  }
  
  const user = await ctx.db
    .query("users")
    .withIndex("by_email", q => q.eq("email", identity.email))
    .unique();
  
  if (!user) {
    throw new ConvexError("User not found");
  }
  
  return user;
}

// Use in mutations
export const protectedMutation = mutation({
  handler: async (ctx, args) => {
    const user = await requireAuth(ctx);
    
    // Your protected logic here
  },
});
```

### Role-Based Access Control
```typescript
export const adminOnly = mutation({
  handler: async (ctx, args) => {
    const user = await requireAuth(ctx);
    
    if (user.role !== "admin") {
      throw new ConvexError("Admin access required");
    }
    
    // Admin-only logic
  },
});
```

## 📊 Performance Optimization

### Caching Patterns
```typescript
// In-memory cache for frequently accessed data
const cache = new Map();

export const getCachedData = query({
  handler: async (ctx, args) => {
    const cacheKey = `data:${args.id}`;
    
    // Check cache
    if (cache.has(cacheKey)) {
      const cached = cache.get(cacheKey);
      if (cached.expires > Date.now()) {
        return cached.data;
      }
    }
    
    // Fetch from database
    const data = await ctx.db.get(args.id);
    
    // Cache for 5 minutes
    cache.set(cacheKey, {
      data,
      expires: Date.now() + 5 * 60 * 1000,
    });
    
    return data;
  },
});
```

### Query Optimization
```typescript
// Use indexes effectively
export const searchUsers = query({
  args: {
    searchTerm: v.string(),
  },
  handler: async (ctx, args) => {
    // Don't do this - full table scan
    // const users = await ctx.db
    //   .query("users")
    //   .filter(q => q.contains(q.field("name"), args.searchTerm))
    //   .collect();
    
    // Do this - use index then filter
    const users = await ctx.db
      .query("users")
      .withIndex("by_name")  // Assuming you have this index
      .filter(q => 
        q.gte(q.field("name"), args.searchTerm) &&
        q.lt(q.field("name"), args.searchTerm + "\uffff")
      )
      .take(20);
    
    return users;
  },
});
```

## 🔄 WebSocket Patterns

### Real-time Updates
```typescript
// Client automatically subscribes to changes
export const liveData = query({
  handler: async (ctx) => {
    // Any query here becomes reactive
    const data = await ctx.db.query("liveTable").collect();
    return data;
  },
});

// Trigger updates
export const updateLiveData = mutation({
  handler: async (ctx, args) => {
    await ctx.db.insert("liveTable", args.data);
    // All subscribed clients automatically receive update
  },
});
```

## 🧪 Testing Patterns

### Test Utilities
```typescript
// convex/testUtils.ts
export async function createTestUser(ctx, overrides = {}) {
  return await ctx.db.insert("users", {
    email: `test${Date.now()}@example.com`,
    password: "hashedpassword",
    name: "Test User",
    ...overrides,
  });
}

export async function cleanupTestData(ctx, prefix = "test") {
  const users = await ctx.db
    .query("users")
    .filter(q => q.startsWith(q.field("email"), prefix))
    .collect();
  
  for (const user of users) {
    await ctx.db.delete(user._id);
  }
}
```

## 🚀 Deployment Patterns

### Environment-Specific Config
```typescript
const isDevelopment = process.env.NODE_ENV === "development";

export const config = {
  maxUploadSize: isDevelopment ? 100 * 1024 * 1024 : 10 * 1024 * 1024,
  rateLimit: isDevelopment ? 1000 : 100,
  cacheTimeout: isDevelopment ? 1000 : 60000,
};
```

## 📝 Error Handling

### Consistent Error Format
```typescript
class APIError extends Error {
  constructor(message, code, statusCode = 400) {
    super(message);
    this.code = code;
    this.statusCode = statusCode;
  }
}

// Usage
throw new APIError("Invalid input", "VALIDATION_ERROR", 400);
throw new APIError("Not found", "NOT_FOUND", 404);
throw new APIError("Unauthorized", "UNAUTHORIZED", 401);
```

## 🎯 Quick Reference

### Common Patterns Checklist
- [ ] Always validate inputs with Convex validators
- [ ] Use indexes for queries
- [ ] Implement proper error handling
- [ ] Add authentication checks
- [ ] Log important actions
- [ ] Use transactions for multi-table operations
- [ ] Implement rate limiting
- [ ] Cache frequently accessed data
- [ ] Paginate large result sets
- [ ] Filter sensitive data from responses

### Performance Tips
1. Use `withIndex()` for queries
2. Limit result sets with `take()`
3. Use `Promise.all()` for parallel operations
4. Cache computed values
5. Batch database operations
6. Use pagination for large datasets
7. Optimize WebSocket subscriptions

---

**Remember**: These patterns are optimized for the self-hosted Convex instance. Always test performance with realistic data volumes.