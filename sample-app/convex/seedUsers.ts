import { v } from "convex/values";
import { mutation } from "./_generated/server";
import bcrypt from "bcryptjs";

// Create a user directly (for seeding)
export const createUserWithPassword = mutation({
  args: {
    email: v.string(),
    password: v.string(),
    name: v.string(),
    phone: v.optional(v.string()),
    role: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    // Check if user already exists
    const existing = await ctx.db
      .query("users")
      .filter((q) => q.eq(q.field("email"), args.email))
      .first();
    
    if (existing) {
      throw new Error(`User with email ${args.email} already exists`);
    }
    
    // Hash password (simplified for demo)
    // In production, this would be handled by the auth system
    const hashedPassword = args.password; // For demo, storing plain text (NOT for production!)
    
    // Create user (using auth schema)
    const userId = await ctx.db.insert("users", {
      email: args.email,
      name: args.name,
      phone: args.phone,
      emailVerificationTime: Date.now(),
      isAnonymous: false,
    });
    
    // Create profile
    await ctx.db.insert("profiles", {
      userId,
      displayName: args.name,
      createdAt: Date.now(),
      updatedAt: Date.now(),
    });
    
    return userId;
  },
});

// Create bulk users
export const createBulkUsers = mutation({
  args: {
    users: v.array(v.object({
      email: v.string(),
      password: v.string(),
      name: v.string(),
      phone: v.optional(v.string()),
      role: v.optional(v.string()),
    }))
  },
  handler: async (ctx, { users }) => {
    const results = [];
    
    for (const user of users) {
      try {
        // Check if user already exists
        const existing = await ctx.db
          .query("users")
          .filter((q) => q.eq(q.field("email"), user.email))
          .first();
        
        if (existing) {
          results.push({ email: user.email, id: existing._id, status: "exists" });
          continue;
        }
        
        // Create user (using auth schema)
        const userId = await ctx.db.insert("users", {
          email: user.email,
          name: user.name,
          phone: user.phone,
          emailVerificationTime: Date.now(),
          isAnonymous: false,
        });
        
        // Create profile
        await ctx.db.insert("profiles", {
          userId,
          displayName: user.name,
          createdAt: Date.now(),
          updatedAt: Date.now(),
        });
        
        results.push({ email: user.email, id: userId, status: "created" });
      } catch (error) {
        results.push({ email: user.email, error: error.message, status: "failed" });
      }
    }
    
    return results;
  },
});

// Get user statistics
export const getUserStats = mutation({
  args: {},
  handler: async (ctx) => {
    const users = await ctx.db.query("users").collect();
    const doctors = await ctx.db.query("doctors").collect();
    const profiles = await ctx.db.query("profiles").collect();
    
    return {
      totalUsers: users.length,
      totalDoctors: doctors.length,
      totalProfiles: profiles.length,
    };
  },
});