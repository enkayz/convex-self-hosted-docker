import { v } from "convex/values";
import { mutation, query } from "./_generated/server";
import { cronJobs } from "convex/server";

// Clean up expired sessions (runs every hour)
export const cleanupExpiredSessions = mutation({
  args: {},
  handler: async (ctx) => {
    const now = Date.now();
    
    // Find expired sessions
    const expiredSessions = await ctx.db
      .query("authSessions")
      .filter((q) => q.lt(q.field("expirationTime"), now))
      .collect();
    
    let deletedCount = 0;
    
    for (const session of expiredSessions) {
      // Delete refresh tokens
      const refreshTokens = await ctx.db
        .query("authRefreshTokens")
        .withIndex("by_sessionId", (q) => q.eq("sessionId", session._id))
        .collect();
      
      for (const token of refreshTokens) {
        await ctx.db.delete(token._id);
      }
      
      // Delete session
      await ctx.db.delete(session._id);
      deletedCount++;
    }
    
    // Log cleanup
    await ctx.db.insert("authLogs", {
      action: "session_cleanup",
      success: true,
      metadata: { deletedCount },
      timestamp: now,
    });
    
    return { deletedCount };
  },
});

// Clean up expired verification codes (runs every 30 minutes)
export const cleanupExpiredVerificationCodes = mutation({
  args: {},
  handler: async (ctx) => {
    const now = Date.now();
    
    // Find expired codes
    const expiredCodes = await ctx.db
      .query("authVerificationCodes")
      .filter((q) => q.lt(q.field("expiresAt"), now))
      .collect();
    
    let deletedCount = 0;
    
    for (const code of expiredCodes) {
      await ctx.db.delete(code._id);
      deletedCount++;
    }
    
    return { deletedCount };
  },
});

// Send appointment reminders (runs every day at 9 AM)
export const sendAppointmentReminders = mutation({
  args: {},
  handler: async (ctx) => {
    // This would check for appointments tomorrow and send reminders
    const tomorrow = Date.now() + 24 * 60 * 60 * 1000;
    const dayAfterTomorrow = tomorrow + 24 * 60 * 60 * 1000;
    
    // Log the reminder check
    await ctx.db.insert("authLogs", {
      action: "appointment_reminders_check",
      success: true,
      metadata: {
        checkTime: Date.now(),
        windowStart: tomorrow,
        windowEnd: dayAfterTomorrow,
      },
      timestamp: Date.now(),
    });
    
    console.log("Checking for appointments to remind...");
    
    return { checked: true };
  },
});

// Generate daily statistics (runs every day at midnight)
export const generateDailyStats = mutation({
  args: {},
  handler: async (ctx) => {
    const now = Date.now();
    const dayStart = new Date().setHours(0, 0, 0, 0);
    const dayEnd = new Date().setHours(23, 59, 59, 999);
    
    // Count new users today
    const users = await ctx.db.query("users").collect();
    const profiles = await ctx.db.query("profiles").collect();
    const doctors = await ctx.db.query("doctors").collect();
    
    // Count auth events today
    const authLogs = await ctx.db
      .query("authLogs")
      .filter((q) => 
        q.and(
          q.gte(q.field("timestamp"), dayStart),
          q.lte(q.field("timestamp"), dayEnd)
        )
      )
      .collect();
    
    const stats = {
      date: new Date().toISOString().split('T')[0],
      totalUsers: users.length,
      totalDoctors: doctors.length,
      totalProfiles: profiles.length,
      authEvents: {
        total: authLogs.length,
        signins: authLogs.filter(l => l.action === "signin").length,
        signouts: authLogs.filter(l => l.action === "signout").length,
        registrations: authLogs.filter(l => l.action === "register").length,
        failures: authLogs.filter(l => !l.success).length,
      },
    };
    
    // Log the stats generation
    await ctx.db.insert("authLogs", {
      action: "daily_stats_generated",
      success: true,
      metadata: stats,
      timestamp: now,
    });
    
    console.log("Daily stats generated:", stats);
    
    return stats;
  },
});

// Schedule a one-time task
export const scheduleTask = mutation({
  args: {
    taskName: v.string(),
    runAt: v.number(), // timestamp when to run
    payload: v.optional(v.any()),
  },
  handler: async (ctx, { taskName, runAt, payload }) => {
    // Calculate delay
    const delay = runAt - Date.now();
    
    if (delay < 0) {
      throw new Error("Cannot schedule task in the past");
    }
    
    // Schedule the task
    const scheduledId = await ctx.scheduler.runAfter(delay, "scheduled:executeScheduledTask", {
      taskName,
      payload,
    });
    
    // Log the scheduling
    await ctx.db.insert("authLogs", {
      action: "task_scheduled",
      success: true,
      metadata: {
        taskName,
        runAt,
        scheduledId,
        payload,
      },
      timestamp: Date.now(),
    });
    
    return { scheduledId };
  },
});

// Execute a scheduled task
export const executeScheduledTask = mutation({
  args: {
    taskName: v.string(),
    payload: v.optional(v.any()),
  },
  handler: async (ctx, { taskName, payload }) => {
    console.log(`Executing scheduled task: ${taskName}`, payload);
    
    // Handle different task types
    switch (taskName) {
      case "send_reminder":
        console.log("Sending reminder:", payload);
        break;
      
      case "generate_report":
        console.log("Generating report:", payload);
        break;
      
      case "cleanup_temp_files":
        console.log("Cleaning up temporary files");
        break;
      
      default:
        console.log(`Unknown task: ${taskName}`);
    }
    
    // Log the execution
    await ctx.db.insert("authLogs", {
      action: "scheduled_task_executed",
      success: true,
      metadata: {
        taskName,
        payload,
      },
      timestamp: Date.now(),
    });
    
    return { executed: true };
  },
});

// Cron jobs would be configured in a crons.ts file
// For now, these functions can be called manually or via scheduleTask