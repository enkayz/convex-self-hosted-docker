import { cronJobs } from "convex/server";
import { internal } from "./_generated/api";

const crons = cronJobs();

// ============================================
// HIGH FREQUENCY JOBS
// ============================================

// Every minute - System health check
crons.interval(
  "health check",
  { minutes: 1 },
  internal.scheduledJobs.healthCheckJob,
);

// Every 5 minutes - Database statistics
crons.interval(
  "database statistics",
  { minutes: 5 },
  internal.scheduledJobs.databaseStatsJob,
);

// Every 15 minutes - Cache cleanup
crons.interval(
  "cache cleanup",
  { minutes: 15 },
  internal.scheduledJobs.cacheCleanupJob,
);

// ============================================
// MEDIUM FREQUENCY JOBS
// ============================================

// Every 30 minutes - Session cleanup
crons.interval(
  "session cleanup",
  { minutes: 30 },
  internal.scheduledJobs.sessionCleanupJob,
);

// Every 30 minutes - Also clean up verification codes
crons.interval(
  "verification code cleanup",
  { minutes: 30 },
  internal.scheduled.cleanupExpiredVerificationCodes,
);

// Every hour - Backup notification
crons.hourly(
  "backup notification",
  { minuteUTC: 0 },
  internal.scheduledJobs.backupNotificationJob,
);

// ============================================
// LOW FREQUENCY JOBS
// ============================================

// Daily at midnight UTC - Daily report
crons.daily(
  "daily report",
  { hourUTC: 0, minuteUTC: 0 },
  internal.scheduledJobs.dailyReportJob,
);

// Daily at 2 AM UTC - Database optimization (simulated)
crons.daily(
  "database optimization",
  { hourUTC: 2, minuteUTC: 0 },
  internal.scheduledJobs.databaseStatsJob, // Reuse stats job for demo
);

// Daily at 9 AM UTC - Send appointment reminders
crons.daily(
  "appointment reminders",
  { hourUTC: 9, minuteUTC: 0 },
  internal.scheduled.sendAppointmentReminders,
);

// Daily at 11 PM UTC - Generate daily statistics
crons.daily(
  "daily statistics",
  { hourUTC: 23, minuteUTC: 0 },
  internal.scheduled.generateDailyStats,
);

// ============================================
// WEEKLY JOBS
// ============================================

// Weekly on Sunday at 3 AM UTC - Weekly summary
crons.weekly(
  "weekly summary",
  { dayOfWeek: "sunday", hourUTC: 3, minuteUTC: 0 },
  internal.scheduledJobs.weeklySummaryJob,
);

// Weekly on Monday at 1 AM UTC - Weekly cleanup
crons.weekly(
  "weekly cleanup",
  { dayOfWeek: "monday", hourUTC: 1, minuteUTC: 0 },
  internal.scheduledJobs.cacheCleanupJob, // Reuse cache cleanup for demo
);

// ============================================
// MONTHLY JOBS (Using monthly helper)
// ============================================

// Monthly on the 1st at midnight - Monthly report
crons.monthly(
  "monthly report",
  { day: 1, hourUTC: 0, minuteUTC: 0 },
  internal.scheduledJobs.dailyReportJob, // Reuse daily report for demo
);

export default crons;