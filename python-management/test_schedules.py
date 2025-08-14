#!/usr/bin/env python3
"""
Test scheduled functions and cron jobs
"""

import time
from datetime import datetime, timedelta
from pathlib import Path
from convex_manager import ConvexManager
from dotenv import load_dotenv
from tabulate import tabulate

# Load environment variables
parent_env_path = Path(__file__).parent.parent / '.env'
load_dotenv(parent_env_path)

def test_scheduled_functions():
    """Test and trigger scheduled functions"""
    
    print("=" * 60)
    print("TESTING SCHEDULED FUNCTIONS & CRON JOBS")
    print("=" * 60)
    
    # Initialize manager
    manager = ConvexManager()
    print("✅ Connected to Convex backend\n")
    
    # Test all scheduled jobs
    print("🧪 Testing All Scheduled Jobs...")
    print("-" * 40)
    
    try:
        result = manager.mutation("scheduledJobs:testAllScheduledJobs", {})
        if isinstance(result, dict) and 'value' in result:
            result = result['value']
        
        print(f"✅ {result.get('message', 'Jobs tested')}")
        print(f"   Results: {len(result.get('results', []))} jobs triggered\n")
    except Exception as e:
        print(f"❌ Error testing jobs: {e}\n")
    
    # Schedule some one-time tasks
    print("📅 Scheduling One-Time Tasks...")
    print("-" * 40)
    
    # Schedule a reminder
    try:
        reminder = manager.mutation("scheduledJobs:scheduleReminder", {
            "message": "Check system status and review daily reports",
            "delayMs": 5000,  # 5 seconds
        })
        if isinstance(reminder, dict) and 'value' in reminder:
            reminder = reminder['value']
        
        run_time = datetime.fromtimestamp(reminder.get('willRunAt', 0) / 1000)
        print(f"✅ Reminder scheduled")
        print(f"   Message: 'Check system status and review daily reports'")
        print(f"   Will run at: {run_time.strftime('%H:%M:%S')}")
        print(f"   Scheduled ID: {reminder.get('scheduledId', 'N/A')}\n")
    except Exception as e:
        print(f"❌ Failed to schedule reminder: {e}\n")
    
    # Schedule a data export
    try:
        export = manager.mutation("scheduledJobs:scheduleDataExport", {
            "exportType": "users",
            "format": "json",
            "delayMs": 10000,  # 10 seconds
        })
        if isinstance(export, dict) and 'value' in export:
            export = export['value']
        
        run_time = datetime.fromtimestamp(export.get('willRunAt', 0) / 1000)
        print(f"✅ Data export scheduled")
        print(f"   Type: Users data in JSON format")
        print(f"   Will run at: {run_time.strftime('%H:%M:%S')}")
        print(f"   Scheduled ID: {export.get('scheduledId', 'N/A')}\n")
    except Exception as e:
        print(f"❌ Failed to schedule export: {e}\n")
    
    # Schedule an email notification
    try:
        email = manager.mutation("scheduledJobs:scheduleEmailNotification", {
            "subject": "Daily Medical Practice Summary",
            "recipient": "admin@medicalpractice.com",
            "delayMs": 15000,  # 15 seconds
        })
        if isinstance(email, dict) and 'value' in email:
            email = email['value']
        
        run_time = datetime.fromtimestamp(email.get('willRunAt', 0) / 1000)
        print(f"✅ Email notification scheduled")
        print(f"   Subject: 'Daily Medical Practice Summary'")
        print(f"   Recipient: admin@medicalpractice.com")
        print(f"   Will run at: {run_time.strftime('%H:%M:%S')}")
        print(f"   Scheduled ID: {email.get('scheduledId', 'N/A')}\n")
    except Exception as e:
        print(f"❌ Failed to schedule email: {e}\n")
    
    # Get recent scheduled job logs
    print("📊 Recent Scheduled Job Logs...")
    print("-" * 40)
    
    try:
        logs = manager.mutation("scheduledJobs:getScheduledJobLogs", {
            "limit": 10
        })
        if isinstance(logs, dict) and 'value' in logs:
            logs = logs['value']
        
        if logs:
            print(f"Found {len(logs)} recent job completions:\n")
            
            log_data = []
            for log in logs[:5]:
                metadata = log.get('metadata', {})
                if isinstance(metadata, dict):
                    job_name = metadata.get('jobName', 'Unknown')
                    job_type = metadata.get('jobType', 'Unknown')
                    message = metadata.get('message', 'No message')
                    timestamp = datetime.fromtimestamp(log.get('timestamp', 0) / 1000)
                    
                    log_data.append([
                        job_name,
                        job_type,
                        message[:40] + "..." if len(message) > 40 else message,
                        timestamp.strftime('%H:%M:%S')
                    ])
            
            if log_data:
                print(tabulate(log_data, headers=["Job", "Type", "Message", "Time"], tablefmt="simple"))
        else:
            print("No recent job logs found")
    except Exception as e:
        print(f"❌ Error getting logs: {e}")
    
    print(f"\n⏰ CRON JOB SCHEDULE")
    print("-" * 40)
    
    cron_schedule = [
        ["health check", "Every minute", "System health monitoring"],
        ["database statistics", "Every 5 minutes", "Collect DB stats"],
        ["cache cleanup", "Every 15 minutes", "Clear expired cache"],
        ["session cleanup", "Every 30 minutes", "Remove expired sessions"],
        ["verification cleanup", "Every 30 minutes", "Remove expired codes"],
        ["backup notification", "Every hour", "Check backup status"],
        ["daily report", "Daily at midnight", "Generate daily summary"],
        ["database optimization", "Daily at 2 AM", "Optimize DB performance"],
        ["appointment reminders", "Daily at 9 AM", "Send patient reminders"],
        ["daily statistics", "Daily at 11 PM", "Calculate daily metrics"],
        ["weekly summary", "Sunday at 3 AM", "Weekly report generation"],
        ["weekly cleanup", "Monday at 1 AM", "Weekly maintenance"],
        ["monthly report", "1st of month", "Monthly summary"],
    ]
    
    print(tabulate(cron_schedule, headers=["Job Name", "Schedule", "Description"], tablefmt="simple"))
    
    print(f"\n⏳ Waiting for scheduled tasks to execute...")
    print("-" * 40)
    print("Please wait 20 seconds for scheduled tasks to run...\n")
    
    # Wait and show progress
    for i in range(20):
        print(f"  Waiting... {20-i} seconds remaining", end='\r')
        time.sleep(1)
    
    print(" " * 50, end='\r')  # Clear the line
    
    # Check logs again to see executed tasks
    print("📋 Checking Execution Results...")
    print("-" * 40)
    
    try:
        new_logs = manager.mutation("scheduledJobs:getScheduledJobLogs", {
            "limit": 20
        })
        if isinstance(new_logs, dict) and 'value' in new_logs:
            new_logs = new_logs['value']
        
        executed_jobs = []
        for log in new_logs[:10]:
            metadata = log.get('metadata', {})
            if isinstance(metadata, dict):
                job_name = metadata.get('jobName', 'Unknown')
                status = "✅ Completed" if log.get('success') else "❌ Failed"
                timestamp = datetime.fromtimestamp(log.get('timestamp', 0) / 1000)
                
                # Check if this was executed recently (within last minute)
                if (datetime.now() - timestamp).total_seconds() < 60:
                    executed_jobs.append([job_name, status, timestamp.strftime('%H:%M:%S')])
        
        if executed_jobs:
            print(f"\n✅ Recently Executed Jobs:")
            print(tabulate(executed_jobs, headers=["Job", "Status", "Time"], tablefmt="simple"))
        else:
            print("No jobs executed in the last minute")
            
    except Exception as e:
        print(f"❌ Error checking results: {e}")
    
    print(f"\n" + "=" * 60)
    print("✅ SCHEDULED FUNCTIONS TEST COMPLETE")
    print("=" * 60)
    print("\n📍 Dashboard Access:")
    print("  • Cron Jobs: http://localhost:6791/schedules/crons")
    print("  • Scheduled Functions: http://localhost:6791/schedules/functions")
    print("  • Functions: http://localhost:6791/functions")
    print("  • Logs: http://localhost:6791/data?table=authLogs")
    print("\n💡 Notes:")
    print("  • Cron jobs run automatically on their schedules")
    print("  • One-time tasks execute after specified delays")
    print("  • All jobs log to authLogs table for monitoring")
    print("  • Check dashboard for real-time execution status")

if __name__ == "__main__":
    test_scheduled_functions()