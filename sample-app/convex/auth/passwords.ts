import { v } from "convex/values";
import { mutation } from "../_generated/server";

// Simple password hashing (for demo - use bcrypt in production)
function hashPassword(password: string): string {
  // Simple hash for demo - in production use proper hashing
  let hash = 0;
  for (let i = 0; i < password.length; i++) {
    const char = password.charCodeAt(i);
    hash = ((hash << 5) - hash) + char;
    hash = hash & hash; // Convert to 32-bit integer
  }
  return Math.abs(hash).toString(16);
}

// Generate random token
function generateToken(): string {
  return Math.random().toString(36).substring(2) + Date.now().toString(36);
}

// Register a new user with password
export const register = mutation({
  args: {
    email: v.string(),
    password: v.string(),
    name: v.string(),
  },
  handler: async (ctx, { email, password, name }) => {
    // Check if user exists
    const existing = await ctx.db
      .query("users")
      .filter((q) => q.eq(q.field("email"), email))
      .first();
    
    if (existing) {
      throw new Error("User already exists");
    }
    
    // Create user
    const userId = await ctx.db.insert("users", {
      email,
      name,
      emailVerificationTime: Date.now(),
      isAnonymous: false,
    });
    
    // Create auth account
    const accountId = await ctx.db.insert("authAccounts", {
      userId,
      provider: "password",
      providerAccountId: email,
      emailVerified: Date.now().toString(),
    });
    
    // Store password verifier
    await ctx.db.insert("authVerifiers", {
      accountId,
      identifier: email,
      secret: hashPassword(password),
      algorithm: "sha256",
    });
    
    // Create session
    const sessionId = await ctx.db.insert("authSessions", {
      userId,
      expirationTime: Date.now() + 7 * 24 * 60 * 60 * 1000, // 7 days
    });
    
    // Create refresh token
    const refreshToken = generateToken();
    await ctx.db.insert("authRefreshTokens", {
      sessionId,
      token: refreshToken,
    });
    
    // Log the registration
    await ctx.db.insert("authLogs", {
      action: "register",
      userId,
      success: true,
      metadata: { provider: "password", email },
      timestamp: Date.now(),
    });
    
    return {
      userId,
      sessionId,
      refreshToken,
    };
  },
});

// Sign in with password
export const signInWithPassword = mutation({
  args: {
    email: v.string(),
    password: v.string(),
  },
  handler: async (ctx, { email, password }) => {
    // Find user
    const user = await ctx.db
      .query("users")
      .filter((q) => q.eq(q.field("email"), email))
      .first();
    
    if (!user) {
      await ctx.db.insert("authLogs", {
        action: "signin_failed",
        success: false,
        error: "User not found",
        metadata: { email },
        timestamp: Date.now(),
      });
      throw new Error("Invalid credentials");
    }
    
    // Find auth account
    const account = await ctx.db
      .query("authAccounts")
      .filter((q) => q.eq(q.field("userId"), user._id))
      .first();
    
    if (!account) {
      throw new Error("No auth account found");
    }
    
    // Verify password
    const verifier = await ctx.db
      .query("authVerifiers")
      .filter((q) => q.eq(q.field("identifier"), email))
      .first();
    
    if (!verifier || verifier.secret !== hashPassword(password)) {
      await ctx.db.insert("authLogs", {
        action: "signin_failed",
        userId: user._id,
        success: false,
        error: "Invalid password",
        metadata: { email },
        timestamp: Date.now(),
      });
      throw new Error("Invalid credentials");
    }
    
    // Create new session
    const sessionId = await ctx.db.insert("authSessions", {
      userId: user._id,
      expirationTime: Date.now() + 7 * 24 * 60 * 60 * 1000, // 7 days
    });
    
    // Create refresh token
    const refreshToken = generateToken();
    await ctx.db.insert("authRefreshTokens", {
      sessionId,
      token: refreshToken,
    });
    
    // Log successful signin
    await ctx.db.insert("authLogs", {
      action: "signin",
      userId: user._id,
      success: true,
      metadata: { provider: "password", email },
      timestamp: Date.now(),
    });
    
    return {
      userId: user._id,
      sessionId,
      refreshToken,
      user,
    };
  },
});

// Sign out
export const signOutSession = mutation({
  args: {
    sessionId: v.id("authSessions"),
  },
  handler: async (ctx, { sessionId }) => {
    const session = await ctx.db.get(sessionId);
    
    if (!session) {
      throw new Error("Session not found");
    }
    
    // Delete session
    await ctx.db.delete(sessionId);
    
    // Delete associated refresh tokens
    const refreshTokens = await ctx.db
      .query("authRefreshTokens")
      .filter((q) => q.eq(q.field("sessionId"), sessionId))
      .collect();
    
    for (const token of refreshTokens) {
      await ctx.db.delete(token._id);
    }
    
    // Log signout
    await ctx.db.insert("authLogs", {
      action: "signout",
      userId: session.userId,
      success: true,
      timestamp: Date.now(),
    });
    
    return { success: true };
  },
});

// Generate verification code
export const generateVerificationCode = mutation({
  args: {
    email: v.string(),
    purpose: v.string(),
  },
  handler: async (ctx, { email, purpose }) => {
    // Generate 6-digit code
    const code = Math.floor(100000 + Math.random() * 900000).toString();
    
    // Store verification code
    await ctx.db.insert("authVerificationCodes", {
      identifier: email,
      code,
      purpose,
      expiresAt: Date.now() + 15 * 60 * 1000, // 15 minutes
      attempts: 0,
    });
    
    console.log(`Verification code for ${email}: ${code}`);
    
    return { success: true, code }; // In production, send via email instead
  },
});

// Verify code
export const verifyCode = mutation({
  args: {
    email: v.string(),
    code: v.string(),
    purpose: v.string(),
  },
  handler: async (ctx, { email, code, purpose }) => {
    const verificationCode = await ctx.db
      .query("authVerificationCodes")
      .filter((q) => 
        q.and(
          q.eq(q.field("identifier"), email),
          q.eq(q.field("purpose"), purpose)
        )
      )
      .first();
    
    if (!verificationCode) {
      throw new Error("Verification code not found");
    }
    
    if (verificationCode.expiresAt < Date.now()) {
      await ctx.db.delete(verificationCode._id);
      throw new Error("Verification code expired");
    }
    
    if (verificationCode.code !== code) {
      await ctx.db.patch(verificationCode._id, {
        attempts: verificationCode.attempts + 1,
      });
      
      if (verificationCode.attempts >= 3) {
        await ctx.db.delete(verificationCode._id);
        throw new Error("Too many attempts");
      }
      
      throw new Error("Invalid verification code");
    }
    
    // Code is valid, delete it
    await ctx.db.delete(verificationCode._id);
    
    return { success: true };
  },
});