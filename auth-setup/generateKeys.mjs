#!/usr/bin/env node

/**
 * Generate RSA key pair in PKCS8 format for Convex Auth JWT authentication
 * This script generates the JWT_PRIVATE_KEY and JWKS needed for self-hosted Convex Auth
 */

import { exportJWK, exportPKCS8, generateKeyPair } from "jose";

async function generateKeys() {
  console.log("Generating RSA key pair for Convex Auth...\n");
  
  try {
    // Generate RSA-256 key pair
    const keys = await generateKeyPair("RS256", { extractable: true });
    
    // Export private key in PKCS8 format
    const privateKey = await exportPKCS8(keys.privateKey);
    
    // Export public key as JWK
    const publicKey = await exportJWK(keys.publicKey);
    
    // Create JWKS (JSON Web Key Set)
    const jwks = JSON.stringify({ 
      keys: [{ 
        use: "sig", 
        kty: "RSA",
        alg: "RS256",
        ...publicKey 
      }] 
    }, null, 2);
    
    // Format private key for environment variable (replace newlines with spaces)
    const privateKeyForEnv = privateKey.replace(/\n/g, ' ');
    
    console.log("========================================");
    console.log("CONVEX AUTH JWT CONFIGURATION");
    console.log("========================================\n");
    
    console.log("Add these to your .env file:\n");
    console.log("# JWT Private Key (PKCS8 format)");
    console.log(`JWT_PRIVATE_KEY='${privateKeyForEnv}'`);
    console.log("");
    console.log("# JSON Web Key Set (Public Key)");
    console.log(`JWKS='${JSON.stringify(jwks)}'`);
    console.log("");
    
    console.log("========================================");
    console.log("ORIGINAL KEYS (for reference)");
    console.log("========================================\n");
    
    console.log("Private Key (PKCS8):");
    console.log(privateKey);
    console.log("");
    
    console.log("JWKS (formatted):");
    console.log(jwks);
    console.log("");
    
    console.log("✅ Keys generated successfully!");
    console.log("\nNext steps:");
    console.log("1. Copy the JWT_PRIVATE_KEY and JWKS values above");
    console.log("2. Add them to your .env file");
    console.log("3. Restart your Docker containers: docker compose restart");
    console.log("4. Configure your Convex application to use these keys");
    
  } catch (error) {
    console.error("Error generating keys:", error);
    process.exit(1);
  }
}

// Run the generator
generateKeys();