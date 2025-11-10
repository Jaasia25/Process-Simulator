"""
Simple script to run your test_case.csv with all schedulers
"""

import subprocess
import sys
import os


def run_scheduler(scheduler_type):
    """Run the scheduler and capture output"""
    output_file = f"transitions_{scheduler_type}.csv"
    
    print(f"\n{'='*70}")
    print(f"Running {scheduler_type.upper()} Scheduler")
    print(f"{'='*70}")
    
    try:
        result = subprocess.run(
            [sys.executable, "scheduler_main.py", "test_case.csv", scheduler_type, output_file],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        print(result.stdout)
        
        if result.returncode != 0:
            print(f"Error: {result.stderr}")
            return False
        
        return True
    
    except subprocess.TimeoutExpired:
        print(f"⚠️  Timeout - simulation took too long")
        return False
    except Exception as e:
        print(f"⚠️  Error: {e}")
        return False


def main():
    """Run all schedulers on test_case.csv"""
    
    # Check if files exist
    if not os.path.exists('test_case.csv'):
        print("Error: test_case.csv not found!")
        print("\nYour test_case.csv should look like:")
        print("Pid,Arrival Time,Total CPU Time,I/O Frequency,I/O Duration")
        print("1,0,7,2,3")
        print("2,2,4,3,1")
        print("3,4,2,1,3")
        sys.exit(1)
    
    if not os.path.exists('scheduler_main.py'):
        print("Error: scheduler_main.py not found!")
        sys.exit(1)
    
    print("="*70)
    print("Process Scheduling Simulator - Test Case Runner")
    print("="*70)
    print(f"Input file: test_case.csv")
    print()
    
    # Run all schedulers
    schedulers = ['fcfs', 'rr', 'priority', 'mlfq']
    
    results = {}
    for scheduler in schedulers:
        success = run_scheduler(scheduler)
        results[scheduler] = success
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    for scheduler, success in results.items():
        status = "✓ Success" if success else "✗ Failed"
        output_file = f"transitions_{scheduler}.csv"
        print(f"{scheduler.upper():<10} {status:<15} Output: {output_file}")
    
    print("\nAll transition logs have been generated!")
    print("You can examine the CSV files to see state transitions.")


if __name__ == "__main__":
    main()
