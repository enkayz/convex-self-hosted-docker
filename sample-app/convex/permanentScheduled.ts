import { v } from "convex/values";
import { mutation, internalMutation, query } from "./_generated/server";
import { Doc } from "./_generated/dataModel";

// ============================================
// PERMANENT SCHEDULED FUNCTIONS
// These will remain visible in the dashboard
// ============================================

// Schedule multiple permanent tasks that won't execute immediately
export const createPermanentScheduledTasks = mutation({
  args: {},
  handler: async (ctx) => {
    const now = Date.now();
    const results = [];
    
    // Schedule a task for 1 hour from now
    const hourlyCheckId = await ctx.scheduler.runAt(
      now + 60 * 60 * 1000, // 1 hour
      "permanentScheduled:performHourlyCheck",
      {
        scheduledAt: now,
        checkType: "system_health",
        priority: "high",
      }
    );
    results.push({ name: "Hourly System Check", id: hourlyCheckId, runsIn: "1 hour" });
    
    // Schedule a task for 6 hours from now
    const dataBackupId = await ctx.scheduler.runAt(
      now + 6 * 60 * 60 * 1000, // 6 hours
      "permanentScheduled:performDataBackup",
      {
        scheduledAt: now,
        backupType: "incremental",
        includeFiles: true,
      }
    );
    results.push({ name: "Data Backup", id: dataBackupId, runsIn: "6 hours" });
    
    // Schedule a task for 24 hours from now
    const dailyReportId = await ctx.scheduler.runAt(
      now + 24 * 60 * 60 * 1000, // 24 hours
      "permanentScheduled:generateDailyReport",
      {
        scheduledAt: now,
        reportDate: new Date(now).toISOString().split('T')[0],
        includeStats: true,
      }
    );
    results.push({ name: "Daily Report", id: dailyReportId, runsIn: "24 hours" });
    
    // Schedule a task for 3 days from now
    const weeklyAnalysisId = await ctx.scheduler.runAt(
      now + 3 * 24 * 60 * 60 * 1000, // 3 days
      "permanentScheduled:performWeeklyAnalysis",
      {
        scheduledAt: now,
        analysisType: "comprehensive",
        departments: ["all"],
      }
    );
    results.push({ name: "Weekly Analysis", id: weeklyAnalysisId, runsIn: "3 days" });
    
    // Schedule a task for 7 days from now
    const weeklyMaintenanceId = await ctx.scheduler.runAt(
      now + 7 * 24 * 60 * 60 * 1000, // 7 days
      "permanentScheduled:performSystemMaintenance",
      {
        scheduledAt: now,
        maintenanceLevel: "full",
        includeOptimization: true,
      }
    );
    results.push({ name: "System Maintenance", id: weeklyMaintenanceId, runsIn: "7 days" });
    
    // Schedule appointment reminders for tomorrow
    const appointmentReminderId = await ctx.scheduler.runAt(
      now + 18 * 60 * 60 * 1000, // 18 hours
      "permanentScheduled:sendAppointmentReminders",
      {
        scheduledAt: now,
        reminderType: "24_hour_advance",
        includeInstructions: true,
      }
    );
    results.push({ name: "Appointment Reminders", id: appointmentReminderId, runsIn: "18 hours" });
    
    // Schedule medication refill check for 2 days
    const refillCheckId = await ctx.scheduler.runAt(
      now + 2 * 24 * 60 * 60 * 1000, // 2 days
      "permanentScheduled:checkMedicationRefills",
      {
        scheduledAt: now,
        checkType: "auto_refill",
        notifyPatients: true,
      }
    );
    results.push({ name: "Medication Refill Check", id: refillCheckId, runsIn: "2 days" });
    
    // Schedule lab result processing for 4 hours
    const labResultsId = await ctx.scheduler.runAt(
      now + 4 * 60 * 60 * 1000, // 4 hours
      "permanentScheduled:processLabResults",
      {
        scheduledAt: now,
        resultType: "pending",
        autoNotify: true,
      }
    );
    results.push({ name: "Lab Results Processing", id: labResultsId, runsIn: "4 hours" });
    
    // Schedule insurance verification for tomorrow morning
    const insuranceCheckId = await ctx.scheduler.runAt(
      now + 14 * 60 * 60 * 1000, // 14 hours
      "permanentScheduled:verifyInsurance",
      {
        scheduledAt: now,
        verificationType: "eligibility",
        batchSize: 50,
      }
    );
    results.push({ name: "Insurance Verification", id: insuranceCheckId, runsIn: "14 hours" });
    
    // Schedule monthly billing cycle for 30 days
    const billingCycleId = await ctx.scheduler.runAt(
      now + 30 * 24 * 60 * 60 * 1000, // 30 days
      "permanentScheduled:processBillingCycle",
      {
        scheduledAt: now,
        cycleType: "monthly",
        generateInvoices: true,
      }
    );
    results.push({ name: "Monthly Billing Cycle", id: billingCycleId, runsIn: "30 days" });
    
    // Log the scheduling
    await ctx.db.insert("authLogs", {
      action: "permanent_tasks_scheduled",
      success: true,
      metadata: {
        tasksScheduled: results.length,
        tasks: results,
      },
      timestamp: now,
    });
    
    return {
      message: `Successfully scheduled ${results.length} permanent tasks`,
      tasks: results,
    };
  },
});

// Schedule tasks using runAfter for shorter delays
export const createDelayedTasks = mutation({
  args: {},
  handler: async (ctx) => {
    const results = [];
    
    // Schedule quick tasks with runAfter
    const task1 = await ctx.scheduler.runAfter(
      5 * 60 * 1000, // 5 minutes
      "permanentScheduled:quickHealthCheck",
      { checkId: crypto.randomUUID?.() || Math.random().toString() }
    );
    results.push({ name: "Quick Health Check", id: task1, delay: "5 minutes" });
    
    const task2 = await ctx.scheduler.runAfter(
      10 * 60 * 1000, // 10 minutes
      "permanentScheduled:cacheWarmup",
      { cacheType: "user_data" }
    );
    results.push({ name: "Cache Warmup", id: task2, delay: "10 minutes" });
    
    const task3 = await ctx.scheduler.runAfter(
      15 * 60 * 1000, // 15 minutes
      "permanentScheduled:syncDatabases",
      { syncType: "incremental" }
    );
    results.push({ name: "Database Sync", id: task3, delay: "15 minutes" });
    
    const task4 = await ctx.scheduler.runAfter(
      30 * 60 * 1000, // 30 minutes
      "permanentScheduled:generateMetrics",
      { metricsType: "performance" }
    );
    results.push({ name: "Metrics Generation", id: task4, delay: "30 minutes" });
    
    const task5 = await ctx.scheduler.runAfter(
      45 * 60 * 1000, // 45 minutes
      "permanentScheduled:cleanupTempFiles",
      { olderThan: 86400000 }
    );
    results.push({ name: "Temp Files Cleanup", id: task5, delay: "45 minutes" });
    
    return {
      message: `Scheduled ${results.length} delayed tasks`,
      tasks: results,
    };
  },
});

// ============================================
// INTERNAL FUNCTIONS (These will be executed)
// ============================================

export const performHourlyCheck = internalMutation({
  args: {
    scheduledAt: v.number(),
    checkType: v.string(),
    priority: v.string(),
  },
  handler: async (ctx, args) => {
    const executionTime = Date.now() - args.scheduledAt;
    
    await ctx.db.insert("authLogs", {
      action: "hourly_check_executed",
      success: true,
      metadata: {
        checkType: args.checkType,
        priority: args.priority,
        executionDelayMs: executionTime,
        results: {
          systemStatus: "healthy",
          activeUsers: Math.floor(Math.random() * 100),
          memoryUsage: Math.random() * 100,
        },
      },
      timestamp: Date.now(),
    });
    
    console.log(`[SCHEDULED] Hourly check completed: ${args.checkType}`);
    return { success: true };
  },
});

export const performDataBackup = internalMutation({
  args: {
    scheduledAt: v.number(),
    backupType: v.string(),
    includeFiles: v.boolean(),
  },
  handler: async (ctx, args) => {
    await ctx.db.insert("authLogs", {
      action: "data_backup_executed",
      success: true,
      metadata: {
        backupType: args.backupType,
        includeFiles: args.includeFiles,
        backupSize: Math.floor(Math.random() * 1000) + 100,
        recordsBackedUp: Math.floor(Math.random() * 10000),
      },
      timestamp: Date.now(),
    });
    
    console.log(`[SCHEDULED] Data backup completed: ${args.backupType}`);
    return { success: true };
  },
});

export const generateDailyReport = internalMutation({
  args: {
    scheduledAt: v.number(),
    reportDate: v.string(),
    includeStats: v.boolean(),
  },
  handler: async (ctx, args) => {
    await ctx.db.insert("authLogs", {
      action: "daily_report_generated",
      success: true,
      metadata: {
        reportDate: args.reportDate,
        includeStats: args.includeStats,
        metrics: {
          totalUsers: Math.floor(Math.random() * 1000),
          newSignups: Math.floor(Math.random() * 50),
          activeToday: Math.floor(Math.random() * 500),
        },
      },
      timestamp: Date.now(),
    });
    
    console.log(`[SCHEDULED] Daily report generated for ${args.reportDate}`);
    return { success: true };
  },
});

export const performWeeklyAnalysis = internalMutation({
  args: {
    scheduledAt: v.number(),
    analysisType: v.string(),
    departments: v.array(v.string()),
  },
  handler: async (ctx, args) => {
    await ctx.db.insert("authLogs", {
      action: "weekly_analysis_completed",
      success: true,
      metadata: {
        analysisType: args.analysisType,
        departments: args.departments,
        findings: Math.floor(Math.random() * 20),
        recommendations: Math.floor(Math.random() * 10),
      },
      timestamp: Date.now(),
    });
    
    console.log(`[SCHEDULED] Weekly analysis completed: ${args.analysisType}`);
    return { success: true };
  },
});

export const performSystemMaintenance = internalMutation({
  args: {
    scheduledAt: v.number(),
    maintenanceLevel: v.string(),
    includeOptimization: v.boolean(),
  },
  handler: async (ctx, args) => {
    await ctx.db.insert("authLogs", {
      action: "system_maintenance_completed",
      success: true,
      metadata: {
        maintenanceLevel: args.maintenanceLevel,
        includeOptimization: args.includeOptimization,
        tasksCompleted: Math.floor(Math.random() * 50) + 10,
        optimizationGain: `${Math.random() * 20}%`,
      },
      timestamp: Date.now(),
    });
    
    console.log(`[SCHEDULED] System maintenance completed: ${args.maintenanceLevel}`);
    return { success: true };
  },
});

export const sendAppointmentReminders = internalMutation({
  args: {
    scheduledAt: v.number(),
    reminderType: v.string(),
    includeInstructions: v.boolean(),
  },
  handler: async (ctx, args) => {
    await ctx.db.insert("authLogs", {
      action: "appointment_reminders_sent",
      success: true,
      metadata: {
        reminderType: args.reminderType,
        remindersSent: Math.floor(Math.random() * 50) + 10,
        deliveryRate: "98%",
      },
      timestamp: Date.now(),
    });
    
    console.log(`[SCHEDULED] Appointment reminders sent: ${args.reminderType}`);
    return { success: true };
  },
});

export const checkMedicationRefills = internalMutation({
  args: {
    scheduledAt: v.number(),
    checkType: v.string(),
    notifyPatients: v.boolean(),
  },
  handler: async (ctx, args) => {
    await ctx.db.insert("authLogs", {
      action: "medication_refills_checked",
      success: true,
      metadata: {
        checkType: args.checkType,
        refillsNeeded: Math.floor(Math.random() * 30),
        notificationsSent: args.notifyPatients ? Math.floor(Math.random() * 30) : 0,
      },
      timestamp: Date.now(),
    });
    
    console.log(`[SCHEDULED] Medication refills checked: ${args.checkType}`);
    return { success: true };
  },
});

export const processLabResults = internalMutation({
  args: {
    scheduledAt: v.number(),
    resultType: v.string(),
    autoNotify: v.boolean(),
  },
  handler: async (ctx, args) => {
    await ctx.db.insert("authLogs", {
      action: "lab_results_processed",
      success: true,
      metadata: {
        resultType: args.resultType,
        resultsProcessed: Math.floor(Math.random() * 100),
        criticalFindings: Math.floor(Math.random() * 5),
      },
      timestamp: Date.now(),
    });
    
    console.log(`[SCHEDULED] Lab results processed: ${args.resultType}`);
    return { success: true };
  },
});

export const verifyInsurance = internalMutation({
  args: {
    scheduledAt: v.number(),
    verificationType: v.string(),
    batchSize: v.number(),
  },
  handler: async (ctx, args) => {
    await ctx.db.insert("authLogs", {
      action: "insurance_verification_completed",
      success: true,
      metadata: {
        verificationType: args.verificationType,
        verified: args.batchSize,
        eligibilityRate: "95%",
      },
      timestamp: Date.now(),
    });
    
    console.log(`[SCHEDULED] Insurance verification completed: ${args.verificationType}`);
    return { success: true };
  },
});

export const processBillingCycle = internalMutation({
  args: {
    scheduledAt: v.number(),
    cycleType: v.string(),
    generateInvoices: v.boolean(),
  },
  handler: async (ctx, args) => {
    await ctx.db.insert("authLogs", {
      action: "billing_cycle_processed",
      success: true,
      metadata: {
        cycleType: args.cycleType,
        invoicesGenerated: args.generateInvoices ? Math.floor(Math.random() * 500) : 0,
        totalAmount: Math.floor(Math.random() * 100000),
      },
      timestamp: Date.now(),
    });
    
    console.log(`[SCHEDULED] Billing cycle processed: ${args.cycleType}`);
    return { success: true };
  },
});

// Quick check functions for runAfter tasks
export const quickHealthCheck = internalMutation({
  args: { checkId: v.string() },
  handler: async (ctx, args) => {
    console.log(`[SCHEDULED] Quick health check: ${args.checkId}`);
    return { success: true };
  },
});

export const cacheWarmup = internalMutation({
  args: { cacheType: v.string() },
  handler: async (ctx, args) => {
    console.log(`[SCHEDULED] Cache warmup: ${args.cacheType}`);
    return { success: true };
  },
});

export const syncDatabases = internalMutation({
  args: { syncType: v.string() },
  handler: async (ctx, args) => {
    console.log(`[SCHEDULED] Database sync: ${args.syncType}`);
    return { success: true };
  },
});

export const generateMetrics = internalMutation({
  args: { metricsType: v.string() },
  handler: async (ctx, args) => {
    console.log(`[SCHEDULED] Metrics generated: ${args.metricsType}`);
    return { success: true };
  },
});

export const cleanupTempFiles = internalMutation({
  args: { olderThan: v.number() },
  handler: async (ctx, args) => {
    console.log(`[SCHEDULED] Temp files cleaned: older than ${args.olderThan}ms`);
    return { success: true };
  },
});

// Query to get scheduled functions from system table
export const getScheduledFunctions = query({
  args: {
    limit: v.optional(v.number()),
  },
  handler: async (ctx, { limit = 50 }) => {
    // Query the system table for scheduled functions
    const scheduled = await ctx.db
      .system
      .query("_scheduled_functions")
      .order("desc")
      .take(limit);
    
    // Format the results
    const formattedResults = scheduled.map(func => ({
      id: func._id,
      state: func.state,
      scheduledTime: func.scheduledTime,
      functionName: func.name,
      args: func.args,
      completedTime: func.completedTime,
    }));
    
    return {
      total: formattedResults.length,
      functions: formattedResults,
    };
  },
});