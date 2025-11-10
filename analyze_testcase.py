"""
Analyze and visualize your test_case.csv results
"""

import csv
import os
from collections import defaultdict


def load_transitions(filename):
    """Load state transitions from CSV"""
    transitions = []
    try:
        with open(filename, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                transitions.append({
                    'time': int(row['Time']),
                    'pid': int(row['Pid']),
                    'old_state': row['Old_State'],
                    'new_state': row['New_State']
                })
    except FileNotFoundError:
        return None
    return transitions


def analyze_process_timeline(transitions):
    """Create a timeline for each process"""
    process_states = defaultdict(list)
    
    for trans in transitions:
        pid = trans['pid']
        process_states[pid].append({
            'time': trans['time'],
            'state': trans['new_state']
        })
    
    return process_states


def print_gantt_chart(transitions, max_time=50):
    """Print a simple text-based Gantt chart"""
    if not transitions:
        return
    
    # Find which process was running at each time
    running_process = {}
    current_states = {}
    
    for trans in sorted(transitions, key=lambda x: x['time']):
        current_states[trans['pid']] = trans['new_state']
        
        if trans['new_state'] == 'Running':
            running_process[trans['time']] = trans['pid']
        elif trans['old_state'] == 'Running':
            # Process stopped running
            for t in range(trans['time'], min(trans['time'] + 1, max_time)):
                if t in running_process and running_process[t] == trans['pid']:
                    del running_process[t]
    
    # Fill in running times
    filled_running = {}
    last_running = None
    for t in range(max_time):
        if t in running_process:
            last_running = running_process[t]
            filled_running[t] = last_running
        elif last_running is not None:
            # Check if process is still running
            filled_running[t] = last_running
    
    # Print timeline
    print("\nCPU Timeline (Gantt Chart):")
    print("Time: ", end="")
    for t in range(min(max_time, 40)):
        print(f"{t % 10}", end="")
    print()
    
    print("CPU:  ", end="")
    for t in range(min(max_time, 40)):
        if t in filled_running:
            print(f"P{filled_running[t]}", end="")
        else:
            print("-", end="")
    print()


def print_process_summary(transitions):
    """Print summary for each process"""
    process_times = defaultdict(lambda: {
        'arrival': None,
        'first_run': None,
        'completion': None,
        'wait_count': 0,
        'io_count': 0
    })
    
    for trans in transitions:
        pid = trans['pid']
        time = trans['time']
        
        # Track arrival (New -> Ready)
        if trans['old_state'] == 'New' and trans['new_state'] == 'Ready':
            process_times[pid]['arrival'] = time
        
        # Track first run (Ready -> Running)
        if trans['new_state'] == 'Running' and process_times[pid]['first_run'] is None:
            process_times[pid]['first_run'] = time
        
        # Track I/O
        if trans['new_state'] == 'Waiting':
            process_times[pid]['io_count'] += 1
        
        # Track completion
        if trans['new_state'] == 'Terminated':
            process_times[pid]['completion'] = time
    
    print("\nProcess Summary:")
    print("-" * 70)
    print(f"{'PID':<5} {'Arrival':<10} {'First Run':<12} {'Completion':<12} {'I/O Ops':<10}")
    print("-" * 70)
    
    for pid in sorted(process_times.keys()):
        info = process_times[pid]
        response_time = info['first_run'] - info['arrival'] if info['first_run'] and info['arrival'] is not None else 'N/A'
        turnaround = info['completion'] - info['arrival'] if info['completion'] and info['arrival'] is not None else 'N/A'
        
        print(f"{pid:<5} {info['arrival']:<10} {info['first_run']:<12} {info['completion']:<12} {info['io_count']:<10}")
        
        if isinstance(response_time, int) and isinstance(turnaround, int):
            print(f"      Response Time: {response_time}ms, Turnaround Time: {turnaround}ms")
    print("-" * 70)


def print_state_transitions(transitions, max_display=30):
    """Print state transitions in a readable format"""
    print("\nState Transitions (first 30):")
    print("-" * 70)
    print(f"{'Time':<6} {'PID':<6} {'Old State':<15} {'New State':<15}")
    print("-" * 70)
    
    for i, trans in enumerate(transitions[:max_display]):
        print(f"{trans['time']:<6} {trans['pid']:<6} {trans['old_state']:<15} {trans['new_state']:<15}")
    
    if len(transitions) > max_display:
        print(f"... ({len(transitions) - max_display} more transitions)")
    print("-" * 70)


def compare_schedulers():
    """Compare all scheduler outputs"""
    schedulers = ['fcfs', 'rr', 'priority', 'mlfq']
    
    print("\n" + "="*70)
    print("SCHEDULER COMPARISON FOR test_case.csv")
    print("="*70)
    
    for scheduler in schedulers:
        filename = f"transitions_{scheduler}.csv"
        
        print(f"\n{'='*70}")
        print(f"{scheduler.upper()} Scheduler")
        print(f"{'='*70}")
        
        transitions = load_transitions(filename)
        
        if transitions is None:
            print(f"❌ Output file not found: {filename}")
            print(f"   Run: python scheduler_main.py test_case.csv {scheduler}")
            continue
        
        print(f"✓ Loaded {len(transitions)} state transitions")
        
        # Print state transitions
        print_state_transitions(transitions, max_display=20)
        
        # Print process summary
        print_process_summary(transitions)
        
        # Print Gantt chart
        print_gantt_chart(transitions)


def analyze_input_file():
    """Analyze the input file"""
    print("\n" + "="*70)
    print("INPUT FILE ANALYSIS (test_case.csv)")
    print("="*70)
    
    try:
        with open('test_case.csv', 'r') as f:
            reader = csv.DictReader(f)
            processes = list(reader)
        
        print(f"\nTotal Processes: {len(processes)}")
        print("-" * 70)
        print(f"{'PID':<6} {'Arrival':<10} {'CPU Time':<12} {'I/O Freq':<12} {'I/O Dur':<10}")
        print("-" * 70)
        
        total_cpu = 0
        for p in processes:
            pid = p.get('Pid') or p.get('PID')
            arrival = p.get('Arrival Time') or p.get('Arrival_Time')
            cpu_time = p.get('Total CPU Time') or p.get('Total_CPU_Time')
            io_freq = p.get('I/O Frequency') or p.get('IO_Period') or '0'
            io_dur = p.get('I/O Duration') or p.get('IO_Duration') or '0'
            
            print(f"{pid:<6} {arrival:<10} {cpu_time:<12} {io_freq:<12} {io_dur:<10}")
            total_cpu += int(cpu_time)
        
        print("-" * 70)
        print(f"Total CPU Time Required: {total_cpu}ms")
        
        # Analysis
        print("\nWorkload Characteristics:")
        io_processes = sum(1 for p in processes if int(p.get('I/O Frequency') or p.get('IO_Period') or '0') > 0)
        cpu_processes = len(processes) - io_processes
        
        print(f"  • CPU-bound processes: {cpu_processes}")
        print(f"  • I/O-bound processes: {io_processes}")
        
        if io_processes > 0:
            print(f"  • Mixed workload - schedulers will show different behaviors")
            print(f"  • MLFQ and RR should handle I/O well")
        else:
            print(f"  • Pure CPU workload - expect convoy effect in FCFS")
    
    except FileNotFoundError:
        print("❌ test_case.csv not found!")
    except Exception as e:
        print(f"❌ Error reading file: {e}")


def main():
    """Main analysis function"""
    print("="*70)
    print("Test Case Analysis Tool")
    print("="*70)
    
    # First analyze input
    analyze_input_file()
    
    # Then compare scheduler outputs
    compare_schedulers()
    
    print("\n" + "="*70)
    print("Analysis Complete!")
    print("="*70)
    print("\nTo run simulations:")
    print("  python run_testcase.py")
    print("\nTo run individual scheduler:")
    print("  python scheduler_main.py test_case.csv fcfs")
    print("  python scheduler_main.py test_case.csv rr")
    print("  python scheduler_main.py test_case.csv priority")
    print("  python scheduler_main.py test_case.csv mlfq")


if __name__ == "__main__":
    main()
