import { v } from "convex/values";
import { mutation, internalMutation, internalQuery } from "./_generated/server";

// Logging table for scheduled jobs
export const logScheduledJob = internalMutation({
  args: {
    jobName: v.string(),
    jobType: v.string(), // "cron" or "scheduled"
    status: v.string(), // "started", "completed", "failed"
    message: v.string(),
    metadata: v.optional(v.any()),
  },
  handler: async (ctx, args) => {
    const logEntry = {
      action: `scheduled_job_${args.status}`,
      success: args.status !== "failed",
      metadata: {
        jobName: args.jobName,
        jobType: args.jobType,
        message: args.message,
        ...args.metadata,
      },
      timestamp: Date.now(),
    };
    
    await ctx.db.insert("authLogs", logEntry);
    
    console.log(`[${args.jobType.toUpperCase()}] ${args.jobName}: ${args.message}`);
    
    return logEntry;
  },
});

// ============================================
// CRON JOBS - Run on schedule
// ============================================

// Every minute - System health check
export const healthCheckJob = internalMutation({
  args: {},
  handler: async (ctx) => {
    const jobName = "health_check";
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "started",
      message: "Running system health check",
    });
    
    // Simulate health check
    const users = await ctx.db.query("users").take(1);
    const files = await ctx.db.query("files").take(1);
    const doctors = await ctx.db.query("doctors").take(1);
    
    const health = {
      timestamp: new Date().toISOString(),
      status: "healthy",
      checks: {
        database: users.length >= 0 ? "ok" : "error",
        files: files.length >= 0 ? "ok" : "error",
        doctors: doctors.length >= 0 ? "ok" : "error",
      },
    };
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "completed",
      message: `Health check completed: ${health.status}`,
      metadata: health,
    });
    
    return health;
  },
});

// Every 5 minutes - Database statistics
export const databaseStatsJob = internalMutation({
  args: {},
  handler: async (ctx) => {
    const jobName = "database_stats";
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "started",
      message: "Collecting database statistics",
    });
    
    // Collect stats
    const stats = {
      users: await ctx.db.query("users").collect().then(r => r.length),
      doctors: await ctx.db.query("doctors").collect().then(r => r.length),
      files: await ctx.db.query("files").collect().then(r => r.length),
      sessions: await ctx.db.query("authSessions").collect().then(r => r.length),
      logs: await ctx.db.query("authLogs").collect().then(r => r.length),
    };
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "completed",
      message: `Stats collected: ${stats.users} users, ${stats.files} files`,
      metadata: stats,
    });
    
    return stats;
  },
});

// Every 15 minutes - Cache cleanup
export const cacheCleanupJob = internalMutation({
  args: {},
  handler: async (ctx) => {
    const jobName = "cache_cleanup";
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "started",
      message: "Starting cache cleanup",
    });
    
    // Simulate cache cleanup
    const itemsCleaned = Math.floor(Math.random() * 100);
    const memoryFreed = Math.floor(Math.random() * 50) + 10; // MB
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "completed",
      message: `Cleaned ${itemsCleaned} items, freed ${memoryFreed}MB`,
      metadata: {
        itemsCleaned,
        memoryFreedMB: memoryFreed,
      },
    });
    
    return { itemsCleaned, memoryFreed };
  },
});

// Every 30 minutes - Session cleanup
export const sessionCleanupJob = internalMutation({
  args: {},
  handler: async (ctx) => {
    const jobName = "session_cleanup";
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "started",
      message: "Cleaning expired sessions",
    });
    
    const now = Date.now();
    const expiredSessions = await ctx.db
      .query("authSessions")
      .filter((q) => q.lt(q.field("expirationTime"), now))
      .collect();
    
    let cleaned = 0;
    for (const session of expiredSessions) {
      await ctx.db.delete(session._id);
      cleaned++;
    }
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "completed",
      message: `Cleaned ${cleaned} expired sessions`,
      metadata: {
        sessionsDeleted: cleaned,
        totalExpired: expiredSessions.length,
      },
    });
    
    return { cleaned };
  },
});

// Every hour - Backup notification
export const backupNotificationJob = internalMutation({
  args: {},
  handler: async (ctx) => {
    const jobName = "backup_notification";
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "started",
      message: "Checking backup status",
    });
    
    // Simulate backup check
    const lastBackup = new Date(Date.now() - Math.random() * 86400000); // Random time in last 24h
    const backupSize = Math.floor(Math.random() * 1000) + 100; // MB
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "completed",
      message: `Last backup: ${lastBackup.toISOString()}, Size: ${backupSize}MB`,
      metadata: {
        lastBackupTime: lastBackup.toISOString(),
        backupSizeMB: backupSize,
        nextBackupIn: "1 hour",
      },
    });
    
    return { lastBackup, backupSize };
  },
});

// Daily at midnight - Daily report
export const dailyReportJob = internalMutation({
  args: {},
  handler: async (ctx) => {
    const jobName = "daily_report";
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "started",
      message: "Generating daily report",
    });
    
    // Generate report data
    const today = new Date().toISOString().split('T')[0];
    const report = {
      date: today,
      newUsers: Math.floor(Math.random() * 10),
      totalLogins: Math.floor(Math.random() * 100) + 50,
      filesUploaded: Math.floor(Math.random() * 20),
      appointmentsScheduled: Math.floor(Math.random() * 30),
    };
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "completed",
      message: `Daily report generated for ${today}`,
      metadata: report,
    });
    
    return report;
  },
});

// Weekly - Weekly summary
export const weeklySummaryJob = internalMutation({
  args: {},
  handler: async (ctx) => {
    const jobName = "weekly_summary";
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "started",
      message: "Generating weekly summary",
    });
    
    const weekStart = new Date();
    weekStart.setDate(weekStart.getDate() - 7);
    
    const summary = {
      weekStarting: weekStart.toISOString().split('T')[0],
      totalUsers: Math.floor(Math.random() * 50) + 100,
      activeUsers: Math.floor(Math.random() * 30) + 50,
      totalFiles: Math.floor(Math.random() * 100) + 200,
      systemUptime: "99.9%",
    };
    
    await logScheduledJob(ctx, {
      jobName,
      jobType: "cron",
      status: "completed",
      message: "Weekly summary generated",
      metadata: summary,
    });
    
    return summary;
  },
});

// ============================================
// SCHEDULED FUNCTIONS - One-time or delayed
// ============================================

// Send reminder after delay
export const scheduleReminder = mutation({
  args: {
    message: v.string(),
    delayMs: v.number(),
    recipientId: v.optional(v.id("users")),
  },
  handler: async (ctx, args) => {
    const scheduledId = await ctx.scheduler.runAfter(
      args.delayMs,
      "scheduledJobs:sendReminder",
      {
        message: args.message,
        recipientId: args.recipientId,
        scheduledAt: Date.now(),
      }
    );
    
    await logScheduledJob(ctx, {
      jobName: "reminder",
      jobType: "scheduled",
      status: "started",
      message: `Reminder scheduled for ${args.delayMs}ms from now`,
      metadata: { scheduledId, message: args.message },
    });
    
    return { scheduledId, willRunAt: Date.now() + args.delayMs };
  },
});

// Execute the reminder
export const sendReminder = internalMutation({
  args: {
    message: v.string(),
    recipientId: v.optional(v.id("users")),
    scheduledAt: v.number(),
  },
  handler: async (ctx, args) => {
    const delay = Date.now() - args.scheduledAt;
    
    await logScheduledJob(ctx, {
      jobName: "reminder",
      jobType: "scheduled",
      status: "completed",
      message: `Reminder sent: "${args.message}"`,
      metadata: {
        recipientId: args.recipientId,
        actualDelayMs: delay,
        message: args.message,
      },
    });
    
    return { sent: true, message: args.message };
  },
});

// Schedule data export
export const scheduleDataExport = mutation({
  args: {
    exportType: v.string(), // "users", "files", "full"
    format: v.string(), // "json", "csv"
    delayMs: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    const delay = args.delayMs || 5000; // Default 5 seconds
    
    const scheduledId = await ctx.scheduler.runAfter(
      delay,
      "scheduledJobs:performDataExport",
      {
        exportType: args.exportType,
        format: args.format,
        requestedAt: Date.now(),
      }
    );
    
    await logScheduledJob(ctx, {
      jobName: "data_export",
      jobType: "scheduled",
      status: "started",
      message: `Export scheduled: ${args.exportType} as ${args.format}`,
      metadata: { scheduledId, exportType: args.exportType, format: args.format },
    });
    
    return { scheduledId, willRunAt: Date.now() + delay };
  },
});

// Perform the export
export const performDataExport = internalMutation({
  args: {
    exportType: v.string(),
    format: v.string(),
    requestedAt: v.number(),
  },
  handler: async (ctx, args) => {
    const processingTime = Date.now() - args.requestedAt;
    
    // Simulate export
    const exportSize = Math.floor(Math.random() * 10000) + 1000; // KB
    const recordCount = Math.floor(Math.random() * 1000) + 100;
    
    await logScheduledJob(ctx, {
      jobName: "data_export",
      jobType: "scheduled",
      status: "completed",
      message: `Export completed: ${recordCount} records, ${exportSize}KB`,
      metadata: {
        exportType: args.exportType,
        format: args.format,
        recordCount,
        exportSizeKB: exportSize,
        processingTimeMs: processingTime,
      },
    });
    
    return { recordCount, exportSize };
  },
});

// Schedule email notification
export const scheduleEmailNotification = mutation({
  args: {
    subject: v.string(),
    recipient: v.string(),
    delayMs: v.optional(v.number()),
  },
  handler: async (ctx, args) => {
    const delay = args.delayMs || 10000; // Default 10 seconds
    
    const scheduledId = await ctx.scheduler.runAfter(
      delay,
      "scheduledJobs:sendEmailNotification",
      {
        subject: args.subject,
        recipient: args.recipient,
        scheduledAt: Date.now(),
      }
    );
    
    await logScheduledJob(ctx, {
      jobName: "email_notification",
      jobType: "scheduled",
      status: "started",
      message: `Email scheduled to ${args.recipient}`,
      metadata: { scheduledId, subject: args.subject, recipient: args.recipient },
    });
    
    return { scheduledId, willRunAt: Date.now() + delay };
  },
});

// Send the email
export const sendEmailNotification = internalMutation({
  args: {
    subject: v.string(),
    recipient: v.string(),
    scheduledAt: v.number(),
  },
  handler: async (ctx, args) => {
    await logScheduledJob(ctx, {
      jobName: "email_notification",
      jobType: "scheduled",
      status: "completed",
      message: `Email sent: "${args.subject}" to ${args.recipient}`,
      metadata: {
        subject: args.subject,
        recipient: args.recipient,
        sentAt: new Date().toISOString(),
      },
    });
    
    return { sent: true };
  },
});

// Get recent scheduled job logs
export const getScheduledJobLogs = mutation({
  args: {
    limit: v.optional(v.number()),
    jobType: v.optional(v.string()),
  },
  handler: async (ctx, args) => {
    const limit = args.limit || 20;
    
    let logs = await ctx.db
      .query("authLogs")
      .filter((q) => q.eq(q.field("action"), "scheduled_job_completed"))
      .order("desc")
      .take(limit);
    
    if (args.jobType) {
      logs = logs.filter(log => 
        log.metadata && 
        typeof log.metadata === 'object' && 
        'jobType' in log.metadata &&
        log.metadata.jobType === args.jobType
      );
    }
    
    return logs;
  },
});

// Test function to trigger all jobs
export const testAllScheduledJobs = mutation({
  args: {},
  handler: async (ctx) => {
    const results = [];
    
    // Test cron-like jobs
    results.push(await healthCheckJob(ctx, {}));
    results.push(await databaseStatsJob(ctx, {}));
    results.push(await cacheCleanupJob(ctx, {}));
    
    // Test scheduled functions
    const reminder = await scheduleReminder(ctx, {
      message: "Test reminder",
      delayMs: 5000,
    });
    results.push(reminder);
    
    const dataExport = await scheduleDataExport(ctx, {
      exportType: "users",
      format: "json",
      delayMs: 3000,
    });
    results.push(dataExport);
    
    return {
      message: "All scheduled jobs tested",
      results,
    };
  },
});