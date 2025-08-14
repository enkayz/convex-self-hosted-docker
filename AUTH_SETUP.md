# Convex Auth Setup for Self-Hosted Instance

This guide covers setting up authentication for your self-hosted Convex backend, including JWT configuration with PKCS8 keys and Python management scripts.

## 📋 Table of Contents

1. [JWT Authentication Setup](#jwt-authentication-setup)
2. [Python Management Scripts](#python-management-scripts)
3. [Integration with Applications](#integration-with-applications)
4. [API Reference](#api-reference)

## 🔐 JWT Authentication Setup

Convex Auth uses RSA key pairs in PKCS8 format for JWT token signing and verification.

### Quick Setup

1. **Navigate to auth setup directory:**
   ```bash
   cd auth-setup
   ```

2. **Run the setup script:**
   ```bash
   ./setup-auth.sh
   ```

3. **Copy generated keys to `.env`:**
   The script will output:
   - `JWT_PRIVATE_KEY` - PKCS8 formatted private key (newlines replaced with spaces)
   - `JWKS` - JSON Web Key Set containing the public key

4. **Add to Docker `.env` file:**
   ```env
   JWT_PRIVATE_KEY='-----BEGIN PRIVATE KEY----- MIIEvQIB... -----END PRIVATE KEY-----'
   JWKS='{"keys":[{"use":"sig","kty":"RSA","alg":"RS256",...}]}'
   ```

5. **Restart containers:**
   ```bash
   docker compose restart
   ```

### Manual Key Generation

If you prefer to generate keys manually:

```javascript
// Install jose library
npm install jose

// Generate keys
import { exportJWK, exportPKCS8, generateKeyPair } from "jose";

const keys = await generateKeyPair("RS256", { extractable: true });
const privateKey = await exportPKCS8(keys.privateKey);
const publicKey = await exportJWK(keys.publicKey);
const jwks = JSON.stringify({ 
  keys: [{ use: "sig", kty: "RSA", alg: "RS256", ...publicKey }] 
});
```

### Configure Your Convex Application

1. **Create `convex/auth.config.ts`:**
   ```typescript
   export default {
     providers: [
       {
         domain: process.env.CONVEX_SITE_URL || "http://localhost:3000",
         applicationID: "convex",
       },
     ],
   };
   ```

2. **Setup `convex/auth.ts`:**
   ```typescript
   import { convexAuth } from "@convex-dev/auth/server";
   
   export const { auth, signIn, signOut, store, isAuthenticated } = convexAuth({
     providers: [],
   });
   ```

3. **Configure HTTP routes in `convex/http.ts`:**
   ```typescript
   import { httpRouter } from "convex/server";
   import { auth } from "./auth";
   
   const http = httpRouter();
   auth.addHttpRoutes(http);
   
   export default http;
   ```

## 🐍 Python Management Scripts

Python scripts for managing your self-hosted Convex instance programmatically.

### Installation

1. **Navigate to Python management directory:**
   ```bash
   cd python-management
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your admin key
   ```

### Basic Usage

```python
from convex_manager import ConvexManager

# Initialize manager
manager = ConvexManager()

# Check health
health = manager.health_check()
print(f"Backend healthy: {health['overall']}")

# Execute queries
result = manager.query("messages:list", {"limit": 10})

# Execute mutations
manager.mutation("messages:create", {
    "text": "Hello from Python!",
    "author": "Python Script"
})

# Execute actions
manager.action("emails:send", {
    "to": "user@example.com",
    "subject": "Test"
})
```

### Available Scripts

#### `convex_manager.py`
Main management class with methods:
- `query()` - Execute query functions
- `mutation()` - Execute mutation functions
- `action()` - Execute action functions
- `health_check()` - Check service health
- `list_snapshots()` - List database snapshots
- `export_snapshot()` - Export database backup
- `import_data()` - Import data in bulk

#### `examples.py`
Example scripts demonstrating:
- Basic CRUD operations
- Health monitoring
- Auth configuration verification
- Backup and restore
- Bulk data import

### Run Examples

```bash
# Run all examples
python examples.py

# Or import in your scripts
from convex_manager import ConvexManager
manager = ConvexManager()
stats = manager.get_stats()
```

## 🔗 Integration with Applications

### For Next.js/React Applications

1. **Install Convex Auth:**
   ```bash
   npm install @convex-dev/auth
   ```

2. **Set environment variables:**
   ```env
   CONVEX_SELF_HOSTED_URL='http://127.0.0.1:3210'
   CONVEX_SELF_HOSTED_ADMIN_KEY='your-admin-key'
   SITE_URL='http://localhost:3000'
   ```

3. **Configure authentication providers:**
   - OAuth (Google, GitHub, etc.)
   - Email/SMS OTP
   - Password-based auth
   - Custom JWT providers

### For Python Applications

```python
import requests
from jose import jwt

# Create JWT token
token = jwt.encode(
    {"sub": "user123", "exp": expiry},
    private_key,
    algorithm="RS256"
)

# Use token in requests
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

response = requests.post(
    "http://127.0.0.1:3210/api/query",
    json={"path": "messages:list", "args": {}},
    headers=headers
)
```

## 📚 API Reference

### HTTP API Endpoints

#### Authentication Endpoints
- `GET /.well-known/openid-configuration` - OpenID configuration
- `GET /.well-known/jwks.json` - Public keys for JWT verification
- `POST /api/auth` - Authentication endpoint

#### Function Endpoints
- `POST /api/query` - Execute query functions
- `POST /api/mutation` - Execute mutation functions
- `POST /api/action` - Execute action functions

#### Management Endpoints
- `GET /api/check_admin_key` - Verify admin key
- `GET /api/streaming_export/list_snapshots` - List snapshots
- `GET /api/streaming_export/export_snapshot/{id}` - Export snapshot
- `POST /api/streaming_import/import_data` - Import data

### Authentication Headers

#### Admin Access
```
Authorization: Convex <admin-key>
```

#### User JWT Token
```
Authorization: Bearer <jwt-token>
```

## 🔒 Security Considerations

1. **Private Key Security:**
   - Never commit private keys to version control
   - Store JWT_PRIVATE_KEY securely
   - Rotate keys periodically

2. **Admin Key Protection:**
   - Keep admin keys confidential
   - Use environment variables
   - Different keys for dev/staging/production

3. **Network Security:**
   - Use HTTPS in production
   - Configure proper CORS policies
   - Implement rate limiting

4. **Token Management:**
   - Set appropriate token expiration
   - Implement token refresh mechanism
   - Validate tokens on every request

## 🐛 Troubleshooting

### Common Issues

1. **"Invalid admin key" error:**
   ```bash
   # Regenerate admin key
   docker compose exec backend ./generate_admin_key.sh
   ```

2. **JWT verification fails:**
   - Ensure JWKS is properly formatted
   - Check algorithm matches (RS256)
   - Verify public/private key pair

3. **Python scripts connection error:**
   - Check Docker containers are running
   - Verify admin key in .env
   - Ensure correct backend URL

### Debug Commands

```bash
# Check auth endpoints
curl http://127.0.0.1:3210/.well-known/jwks.json

# Verify admin key
curl "http://127.0.0.1:3210/api/check_admin_key?adminKey=YOUR_KEY"

# Test Python connection
python -c "from convex_manager import ConvexManager; ConvexManager()"
```

## 📖 Resources

- [Convex Auth Documentation](https://docs.convex.dev/auth)
- [Convex Management API](https://docs.convex.dev/management-api)
- [OpenID Connect Specification](https://openid.net/connect/)
- [JWT.io - JWT Debugger](https://jwt.io/)
- [JOSE Library Documentation](https://github.com/panva/jose)

## 🚀 Next Steps

1. Deploy a Convex application to your self-hosted instance
2. Configure authentication providers (OAuth, email, etc.)
3. Implement user management functions
4. Set up monitoring and logging
5. Configure backup automation using Python scripts