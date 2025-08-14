#!/usr/bin/env python3
"""
Create permanent scheduled functions that will be visible in the dashboard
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

def create_permanent_schedules():
    """Create permanent scheduled functions"""
    
    print("=" * 70)
    print("CREATING PERMANENT SCHEDULED FUNCTIONS")
    print("=" * 70)
    
    # Initialize manager
    manager = ConvexManager()
    print("✅ Connected to Convex backend\n")
    
    # Create permanent scheduled tasks (long duration)
    print("📅 Creating Long-Duration Scheduled Tasks...")
    print("-" * 50)
    
    try:
        result = manager.mutation("permanentScheduled:createPermanentScheduledTasks", {})
        if isinstance(result, dict) and 'value' in result:
            result = result['value']
        
        print(f"✅ {result.get('message', 'Tasks scheduled')}\n")
        
        if result.get('tasks'):
            task_data = []
            for task in result['tasks']:
                task_data.append([
                    task['name'],
                    task['id'][:20] + "...",
                    task['runsIn']
                ])
            
            print("Long-Duration Tasks:")
            print(tabulate(task_data, headers=["Task Name", "ID", "Runs In"], tablefmt="simple"))
            print()
    
    except Exception as e:
        print(f"❌ Error creating permanent tasks: {e}\n")
    
    # Create delayed tasks (shorter duration)
    print("⏱️ Creating Short-Duration Delayed Tasks...")
    print("-" * 50)
    
    try:
        result = manager.mutation("permanentScheduled:createDelayedTasks", {})
        if isinstance(result, dict) and 'value' in result:
            result = result['value']
        
        print(f"✅ {result.get('message', 'Tasks scheduled')}\n")
        
        if result.get('tasks'):
            task_data = []
            for task in result['tasks']:
                task_data.append([
                    task['name'],
                    task['id'][:20] + "...",
                    task['delay']
                ])
            
            print("Short-Duration Tasks:")
            print(tabulate(task_data, headers=["Task Name", "ID", "Delay"], tablefmt="simple"))
            print()
    
    except Exception as e:
        print(f"❌ Error creating delayed tasks: {e}\n")
    
    # Query scheduled functions from system table
    print("🔍 Querying Scheduled Functions from System Table...")
    print("-" * 50)
    
    try:
        scheduled = manager.query("permanentScheduled:getScheduledFunctions", {"limit": 20})
        if isinstance(scheduled, dict) and 'value' in scheduled:
            scheduled = scheduled['value']
        
        if scheduled and scheduled.get('functions'):
            print(f"Found {scheduled.get('total', 0)} scheduled functions:\n")
            
            func_data = []
            for func in scheduled['functions'][:15]:
                scheduled_time = datetime.fromtimestamp(func['scheduledTime'] / 1000)
                time_until = scheduled_time - datetime.now()
                
                # Format time until execution
                if time_until.total_seconds() > 0:
                    hours = int(time_until.total_seconds() // 3600)
                    minutes = int((time_until.total_seconds() % 3600) // 60)
                    time_str = f"{hours}h {minutes}m"
                else:
                    time_str = "Executing..."
                
                func_data.append([
                    func['functionName'].split(':')[-1] if ':' in func['functionName'] else func['functionName'],
                    func['state'],
                    scheduled_time.strftime('%Y-%m-%d %H:%M'),
                    time_str
                ])
            
            print(tabulate(func_data, 
                         headers=["Function", "State", "Scheduled For", "Time Until"],
                         tablefmt="simple"))
        else:
            print("No scheduled functions found in system table")
    
    except Exception as e:
        print(f"❌ Error querying scheduled functions: {e}")
    
    print(f"\n" + "=" * 70)
    print("📊 SCHEDULED FUNCTIONS SUMMARY")
    print("=" * 70)
    
    summary_data = [
        ["Hourly System Check", "Every hour", "System health monitoring"],
        ["Data Backup", "Every 6 hours", "Incremental backup"],
        ["Daily Report", "Every 24 hours", "Generate daily summary"],
        ["Weekly Analysis", "Every 3 days", "Comprehensive analysis"],
        ["System Maintenance", "Weekly", "Full system maintenance"],
        ["Appointment Reminders", "18 hours ahead", "Patient notifications"],
        ["Medication Refills", "Every 2 days", "Auto-refill checks"],
        ["Lab Results", "Every 4 hours", "Process pending results"],
        ["Insurance Verification", "14 hours ahead", "Eligibility checks"],
        ["Billing Cycle", "Monthly", "Process invoices"],
        ["Quick Health Check", "5 minutes", "Quick system check"],
        ["Cache Warmup", "10 minutes", "Refresh cache"],
        ["Database Sync", "15 minutes", "Incremental sync"],
        ["Metrics Generation", "30 minutes", "Performance metrics"],
        ["Temp Files Cleanup", "45 minutes", "Remove old files"],
    ]
    
    print("\nAll Scheduled Functions:")
    print(tabulate(summary_data, 
                   headers=["Function", "Schedule", "Description"],
                   tablefmt="simple"))
    
    print(f"\n" + "=" * 70)
    print("✅ PERMANENT SCHEDULED FUNCTIONS CREATED")
    print("=" * 70)
    
    print("\n📍 View in Dashboard:")
    print("  • Scheduled Functions: http://localhost:6791/schedules/functions")
    print("  • Cron Jobs: http://localhost:6791/schedules/crons")
    print("  • System Table: http://localhost:6791/data?table=_scheduled_functions")
    print("  • Logs: http://localhost:6791/data?table=authLogs")
    
    print("\n💡 Notes:")
    print("  • Functions scheduled with runAt() for specific timestamps")
    print("  • Functions scheduled with runAfter() for delays")
    print("  • All functions persist in _scheduled_functions system table")
    print("  • Functions remain visible until they execute")
    print("  • Completed functions stay in history for 7 days")
    
    print("\n🔄 To reschedule functions:")
    print("  python create_permanent_schedules.py")

if __name__ == "__main__":
    create_permanent_schedules()