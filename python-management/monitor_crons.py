#!/usr/bin/env python3
"""
Monitor cron jobs and scheduled functions
"""

import time
from datetime import datetime
from pathlib import Path
from convex_manager import ConvexManager
from dotenv import load_dotenv
from tabulate import tabulate
from collections import defaultdict

# Load environment variables
parent_env_path = Path(__file__).parent.parent / '.env'
load_dotenv(parent_env_path)

def monitor_crons():
    """Monitor cron job executions"""
    
    print("=" * 60)
    print("CRON JOB MONITORING DASHBOARD")
    print("=" * 60)
    
    # Initialize manager
    manager = ConvexManager()
    print(f"✅ Connected to Convex backend")
    print(f"📅 Current Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Get recent job executions
    print("📊 RECENT JOB EXECUTIONS (Last 50)")
    print("-" * 40)
    
    try:
        # Query auth logs for scheduled jobs
        logs = manager.mutation("scheduledJobs:getScheduledJobLogs", {"limit": 50})
        if isinstance(logs, dict) and 'value' in logs:
            logs = logs['value']
        
        # Group by job name
        job_executions = defaultdict(list)
        
        for log in logs:
            metadata = log.get('metadata', {})
            if isinstance(metadata, dict):
                job_name = metadata.get('jobName', 'Unknown')
                job_type = metadata.get('jobType', 'Unknown')
                message = metadata.get('message', '')
                timestamp = datetime.fromtimestamp(log.get('timestamp', 0) / 1000)
                success = log.get('success', False)
                
                job_executions[job_name].append({
                    'type': job_type,
                    'message': message,
                    'timestamp': timestamp,
                    'success': success
                })
        
        # Display statistics for each job
        print("\n📈 JOB EXECUTION STATISTICS")
        print("-" * 40)
        
        stats_data = []
        for job_name, executions in sorted(job_executions.items()):
            if executions:
                last_run = max(exec['timestamp'] for exec in executions)
                success_count = sum(1 for exec in executions if exec['success'])
                fail_count = len(executions) - success_count
                job_type = executions[0]['type']
                
                stats_data.append([
                    job_name,
                    job_type.upper(),
                    len(executions),
                    success_count,
                    fail_count,
                    last_run.strftime('%H:%M:%S')
                ])
        
        if stats_data:
            print(tabulate(stats_data, 
                         headers=["Job Name", "Type", "Total", "Success", "Failed", "Last Run"],
                         tablefmt="simple"))
        
        # Show execution timeline
        print("\n📅 EXECUTION TIMELINE (Last 20)")
        print("-" * 40)
        
        # Get all executions sorted by time
        all_executions = []
        for job_name, executions in job_executions.items():
            for exec in executions:
                all_executions.append({
                    'job': job_name,
                    'type': exec['type'],
                    'message': exec['message'],
                    'timestamp': exec['timestamp'],
                    'success': exec['success']
                })
        
        # Sort by timestamp descending
        all_executions.sort(key=lambda x: x['timestamp'], reverse=True)
        
        timeline_data = []
        for exec in all_executions[:20]:
            status = "✅" if exec['success'] else "❌"
            timeline_data.append([
                exec['timestamp'].strftime('%H:%M:%S'),
                status,
                exec['job'],
                exec['type'].upper(),
                exec['message'][:40] + "..." if len(exec['message']) > 40 else exec['message']
            ])
        
        if timeline_data:
            print(tabulate(timeline_data,
                         headers=["Time", "✓", "Job", "Type", "Message"],
                         tablefmt="simple"))
        
    except Exception as e:
        print(f"❌ Error fetching logs: {e}")
    
    # Show cron schedule
    print("\n⏰ CONFIGURED CRON SCHEDULE")
    print("-" * 40)
    
    cron_config = [
        ["🟢", "health_check", "*/1 * * * *", "Every minute", "Active"],
        ["🟢", "database_stats", "*/5 * * * *", "Every 5 minutes", "Active"],
        ["🟢", "cache_cleanup", "*/15 * * * *", "Every 15 minutes", "Active"],
        ["🟢", "session_cleanup", "*/30 * * * *", "Every 30 minutes", "Active"],
        ["🟢", "verification_cleanup", "*/30 * * * *", "Every 30 minutes", "Active"],
        ["🟡", "backup_notification", "0 * * * *", "Every hour at :00", "Active"],
        ["🔵", "daily_report", "0 0 * * *", "Daily at midnight", "Active"],
        ["🔵", "database_optimization", "0 2 * * *", "Daily at 2 AM", "Active"],
        ["🔵", "appointment_reminders", "0 9 * * *", "Daily at 9 AM", "Active"],
        ["🔵", "daily_statistics", "0 23 * * *", "Daily at 11 PM", "Active"],
        ["🟣", "weekly_summary", "0 3 * * 0", "Sunday at 3 AM", "Active"],
        ["🟣", "weekly_cleanup", "0 1 * * 1", "Monday at 1 AM", "Active"],
        ["⚪", "monthly_report", "0 0 1 * *", "1st of month", "Active"],
    ]
    
    print(tabulate(cron_config,
                   headers=["", "Job", "Cron", "Schedule", "Status"],
                   tablefmt="simple"))
    
    print("\nLegend: 🟢 High freq | 🟡 Medium freq | 🔵 Daily | 🟣 Weekly | ⚪ Monthly")
    
    # Calculate next runs
    print("\n⏳ NEXT SCHEDULED RUNS")
    print("-" * 40)
    
    now = datetime.now()
    next_runs = [
        ["health_check", "in ~1 minute"],
        ["database_stats", "in ~5 minutes"],
        ["cache_cleanup", "in ~15 minutes"],
        ["session_cleanup", "in ~30 minutes"],
        ["backup_notification", f"at {(now.replace(minute=0, second=0) + timedelta(hours=1)).strftime('%H:%M')}"],
        ["daily_report", "at 00:00 UTC"],
        ["appointment_reminders", "at 09:00 UTC"],
    ]
    
    print(tabulate(next_runs[:7],
                   headers=["Job", "Next Run"],
                   tablefmt="simple"))
    
    print("\n" + "=" * 60)
    print("📍 DASHBOARD LINKS")
    print("=" * 60)
    print("  • Cron Jobs: http://localhost:6791/schedules/crons")
    print("  • Scheduled Functions: http://localhost:6791/schedules/functions")  
    print("  • All Functions: http://localhost:6791/functions")
    print("  • Logs Table: http://localhost:6791/data?table=authLogs")
    print("\n💡 Tips:")
    print("  • Cron jobs run automatically based on their schedules")
    print("  • Health check runs every minute for monitoring")
    print("  • All executions are logged to authLogs table")
    print("  • Use scheduleReminder() to create one-time tasks")

if __name__ == "__main__":
    monitor_crons()