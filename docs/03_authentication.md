# Authentication System

## Overview

The Convex authentication system provides secure, flexible authentication with JWT-based tokens, multiple auth providers, and complete session management.

## 🔐 Authentication Architecture

```mermaid
graph TB
    subgraph "Auth Providers"
        Password[Password Auth]
        Anonymous[Anonymous Auth]
        Custom[Custom JWT]
        OAuth[OAuth Providers]
    end
    
    subgraph "Auth Flow"
        Login[Login/Signup]
        Verify[Verification]
        Session[Session Creation]
        Token[Token Management]
    end
    
    subgraph "Security"
        JWT[JWT Tokens]
        PKCS8[PKCS8 Keys]
        Refresh[Refresh Tokens]
        Audit[Audit Logging]
    end
    
    Password --> Login
    Anonymous --> Login
    Custom --> Login
    OAuth --> Login
    
    Login --> Verify
    Verify --> Session
    Session --> Token
    
    Token --> JWT
    JWT --> PKCS8
    Token --> Refresh
    Session --> Audit
```

## 🔑 JWT Configuration

### Generate PKCS8 Keys

```bash
cd auth-setup
npm install
node generateKeys.mjs
```

This generates:
- `private_key.pem` - RSA private key in PKCS8 format
- `public_key.pem` - RSA public key
- `jwks.json` - JSON Web Key Set

### Configure Environment

```bash
# In .env file
JWT_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC6f...
-----END PRIVATE KEY-----"

JWKS='{
  "keys": [{
    "kty": "RSA",
    "use": "sig",
    "alg": "RS256",
    "n": "...",
    "e": "AQAB",
    "kid": "..."
  }]
}'
```

## 📋 Database Schema

```mermaid
erDiagram
    users ||--o{ authSessions : has
    users ||--o{ authAccounts : has
    authSessions ||--o{ authRefreshTokens : has
    authAccounts ||--o{ authVerifiers : has
    authAccounts ||--o{ authVerificationCodes : has
    
    users {
        id string PK
        email string UK
        name string
        phone string
        emailVerificationTime number
        phoneVerificationTime number
        isAnonymous boolean
    }
    
    authSessions {
        id string PK
        userId string FK
        expirationTime number
    }
    
    authRefreshTokens {
        id string PK
        sessionId string FK
        expirationTime number
    }
    
    authAccounts {
        id string PK
        userId string FK
        provider string
        providerAccountId string
        emailVerified boolean
        phoneVerified boolean
    }
    
    authVerifiers {
        id string PK
        sessionId string FK
        identifier string
    }
    
    authVerificationCodes {
        id string PK
        accountId string FK
        code string
        expirationTime number
        emailToVerify string
        phoneToVerify string
    }
    
    authLogs {
        id string PK
        action string
        userId string FK
        sessionId string
        ipAddress string
        userAgent string
        success boolean
        error string
        timestamp number
    }
```

## 🔄 Authentication Flow

### 1. Password Authentication

```mermaid
sequenceDiagram
    participant User
    participant Client
    participant Auth
    participant DB
    participant Email
    
    User->>Client: Enter credentials
    Client->>Auth: signIn(email, password)
    Auth->>DB: Verify credentials
    DB-->>Auth: User data
    Auth->>DB: Create session
    Auth->>DB: Generate tokens
    Auth->>Email: Send verification (if needed)
    Auth-->>Client: Session + Tokens
    Client-->>User: Logged in
```

### 2. Anonymous Authentication

```typescript
// sample-app/convex/auth.ts
export const signInAnonymously = authActionFactory(
  signInProvider.anonymous
);

// Client usage
const { signIn } = useAuthActions();
await signIn("anonymous");
```

### 3. Custom JWT Authentication

```typescript
// Generate custom JWT
const jwt = require('jsonwebtoken');
const privateKey = process.env.JWT_PRIVATE_KEY;

const token = jwt.sign(
  { 
    sub: userId,
    email: userEmail,
    iat: Math.floor(Date.now() / 1000),
    exp: Math.floor(Date.now() / 1000) + (60 * 60) // 1 hour
  },
  privateKey,
  { algorithm: 'RS256' }
);

// Use in client
await signIn("custom", { token });
```

## 🛡️ Auth Configuration

### auth.config.js

```javascript
// sample-app/convex/auth.config.js
export default {
  providers: [
    // Password provider
    {
      domain: process.env.CONVEX_SITE_URL,
      applicationID: "convex",
      type: "password",
    },
    
    // Anonymous provider
    {
      type: "anonymous",
    },
    
    // Custom JWT provider
    {
      domain: process.env.AUTH0_DOMAIN,
      applicationID: process.env.AUTH0_CLIENT_ID,
      type: "custom",
      JWKS: process.env.JWKS,
    },
  ],
  
  // Session configuration
  sessionConfig: {
    totalDurationMs: 1000 * 60 * 60 * 24 * 30, // 30 days
    inactiveDurationMs: 1000 * 60 * 60 * 24 * 7, // 7 days
  },
  
  // Email configuration
  email: {
    provider: "resend",
    apiKey: process.env.RESEND_API_KEY,
    from: "noreply@example.com",
  },
  
  // Callbacks
  callbacks: {
    async signIn({ user, account, profile }) {
      // Custom logic on sign in
      return true;
    },
    
    async redirect({ url, baseUrl }) {
      return url.startsWith(baseUrl) ? url : baseUrl;
    },
  },
};
```

## 📝 Authentication Functions

### Core Auth Functions

```typescript
// convex/auth.ts

// Sign up with password
export const signUp = mutation({
  args: {
    email: v.string(),
    password: v.string(),
    name: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    // Create user account
    const userId = await createUser(ctx, args);
    
    // Send verification email
    await sendVerificationEmail(ctx, args.email);
    
    // Create session
    return await createSession(ctx, userId);
  },
});

// Sign in
export const signIn = mutation({
  args: {
    email: v.string(),
    password: v.string(),
  },
  handler: async (ctx, args) => {
    // Verify credentials
    const user = await verifyCredentials(ctx, args);
    
    // Create session
    return await createSession(ctx, user._id);
  },
});

// Get current user
export const getCurrentUser = query({
  handler: async (ctx) => {
    const userId = await getUserId(ctx);
    if (!userId) return null;
    
    return await ctx.db.get(userId);
  },
});

// Sign out
export const signOut = mutation({
  handler: async (ctx) => {
    const sessionId = await getSessionId(ctx);
    if (!sessionId) return;
    
    // Delete session and tokens
    await ctx.db.delete(sessionId);
    
    // Log the action
    await logAuthAction(ctx, "signOut", { success: true });
  },
});
```

### Verification Functions

```typescript
// Email verification
export const verifyEmail = mutation({
  args: {
    code: v.string(),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    // Verify code
    const valid = await verifyCode(ctx, userId, args.code);
    if (!valid) throw new Error("Invalid code");
    
    // Update user
    await ctx.db.patch(userId, {
      emailVerificationTime: Date.now(),
    });
    
    return { success: true };
  },
});

// Phone verification
export const verifyPhone = mutation({
  args: {
    code: v.string(),
  },
  handler: async (ctx, args) => {
    const userId = await getUserId(ctx);
    
    // Verify code
    const valid = await verifyCode(ctx, userId, args.code);
    if (!valid) throw new Error("Invalid code");
    
    // Update user
    await ctx.db.patch(userId, {
      phoneVerificationTime: Date.now(),
    });
    
    return { success: true };
  },
});
```

## 🔄 Session Management

### Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: User logs in
    Created --> Active: Verification complete
    Active --> Refreshing: Token expires
    Refreshing --> Active: Token refreshed
    Active --> Expired: Inactive timeout
    Active --> Revoked: User logs out
    Expired --> [*]
    Revoked --> [*]
```

### Session Functions

```typescript
// Create session
async function createSession(ctx, userId) {
  const sessionId = await ctx.db.insert("authSessions", {
    userId,
    expirationTime: Date.now() + SESSION_DURATION,
  });
  
  // Create refresh token
  const refreshToken = await ctx.db.insert("authRefreshTokens", {
    sessionId,
    expirationTime: Date.now() + REFRESH_TOKEN_DURATION,
  });
  
  // Generate JWT
  const jwt = await generateJWT(userId, sessionId);
  
  return { sessionId, jwt, refreshToken };
}

// Refresh session
export const refreshSession = mutation({
  args: {
    refreshToken: v.string(),
  },
  handler: async (ctx, args) => {
    // Verify refresh token
    const token = await verifyRefreshToken(ctx, args.refreshToken);
    if (!token) throw new Error("Invalid refresh token");
    
    // Generate new tokens
    const jwt = await generateJWT(token.userId, token.sessionId);
    const newRefreshToken = await createRefreshToken(ctx, token.sessionId);
    
    // Delete old refresh token
    await ctx.db.delete(token._id);
    
    return { jwt, refreshToken: newRefreshToken };
  },
});
```

## 🔒 Security Features

### 1. Password Security
```typescript
// Password hashing with bcrypt
import bcrypt from 'bcryptjs';

async function hashPassword(password: string): Promise<string> {
  return await bcrypt.hash(password, 10);
}

async function verifyPassword(password: string, hash: string): Promise<boolean> {
  return await bcrypt.compare(password, hash);
}
```

### 2. Rate Limiting
```typescript
// Rate limit auth attempts
const rateLimiter = new Map();

function checkRateLimit(identifier: string): boolean {
  const attempts = rateLimiter.get(identifier) || 0;
  if (attempts >= 5) return false;
  
  rateLimiter.set(identifier, attempts + 1);
  setTimeout(() => rateLimiter.delete(identifier), 60000); // Reset after 1 minute
  
  return true;
}
```

### 3. Audit Logging
```typescript
// Log all auth actions
async function logAuthAction(ctx, action, details) {
  await ctx.db.insert("authLogs", {
    action,
    userId: details.userId,
    sessionId: details.sessionId,
    ipAddress: details.ipAddress,
    userAgent: details.userAgent,
    success: details.success,
    error: details.error,
    timestamp: Date.now(),
  });
}
```

## 🐍 Python Integration

### Using Auth with Python

```python
# python-management/auth_example.py
from convex_manager import ConvexManager
import jwt
import time
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

manager = ConvexManager()

# Generate custom JWT
def generate_custom_jwt(user_id, email):
    # Load private key
    with open('auth-setup/private_key.pem', 'rb') as f:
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

# Create user with Python
def create_user(email, password, name=None):
    result = manager.mutation("auth:signUp", {
        "email": email,
        "password": password,
        "name": name
    })
    return result

# Sign in user
def sign_in(email, password):
    result = manager.mutation("auth:signIn", {
        "email": email,
        "password": password
    })
    return result

# Get current sessions
def get_active_sessions():
    result = manager.query("auth:getActiveSessions", {})
    return result
```

## 🎯 Best Practices

### 1. Secure Configuration
- Always use HTTPS in production
- Store JWT keys securely
- Rotate keys regularly
- Use strong passwords

### 2. Session Management
- Set appropriate expiration times
- Implement refresh token rotation
- Clear sessions on logout
- Monitor for suspicious activity

### 3. Error Handling
- Don't leak user existence
- Use generic error messages
- Log security events
- Implement account lockout

### 4. Data Protection
- Hash passwords with bcrypt
- Encrypt sensitive data
- Use secure random generators
- Implement CSRF protection

## 🔧 Troubleshooting

### Common Issues

1. **JWT Verification Failed**
   ```bash
   # Regenerate keys
   cd auth-setup
   node generateKeys.mjs
   # Update .env with new keys
   ```

2. **Session Expired**
   ```typescript
   // Implement auto-refresh
   if (isTokenExpired(jwt)) {
     const newTokens = await refreshSession(refreshToken);
     saveTokens(newTokens);
   }
   ```

3. **Rate Limit Exceeded**
   ```typescript
   // Wait before retry
   setTimeout(() => {
     signIn(email, password);
   }, 60000);
   ```

## 📊 Monitoring Auth

### Dashboard Views
- Active Sessions: http://localhost:6791/data?table=authSessions
- User Accounts: http://localhost:6791/data?table=users
- Auth Logs: http://localhost:6791/data?table=authLogs
- Failed Attempts: http://localhost:6791/data?table=authLogs&filter=success:false

### Metrics to Track
- Login success rate
- Average session duration
- Failed login attempts
- Verification completion rate
- Token refresh frequency

## Next Steps

- Configure [File Storage](04_file_storage.md) with auth
- Set up [Scheduled Functions](05_scheduled_functions.md) for session cleanup
- Review [API Reference](09_api_reference.md) for auth endpoints

---

[← Previous: Docker Setup](02_docker_setup.md) | [Back to Index](00_index.md) | [Next: File Storage →](04_file_storage.md)