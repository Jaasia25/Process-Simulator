"""
Run all schedulers on all input files and compare results
"""

import subprocess
import sys
import os
from typing import Dict, List
import csv


class PerformanceMetrics:
    """Store performance metrics for a simulation run"""
    def __init__(self, scheduler: str, input_file: str):
        self.scheduler = scheduler
        self.input_file = input_file
        self.avg_wait_time = 0.0
        self.avg_response_time = 0.0
        self.avg_turnaround_time = 0.0
        self.total_time = 0
    
    def __repr__(self):
        return (f"Metrics(scheduler={self.scheduler}, "
                f"wait={self.avg_wait_time:.2f}, "
                f"response={self.avg_response_time:.2f}, "
                f"turnaround={self.avg_turnaround_time:.2f})")


def parse_output(output: str) -> PerformanceMetrics:
    """Parse simulator output to extract metrics"""
    metrics = PerformanceMetrics("", "")
    
    lines = output.split('\n')
    for line in lines:
        if "Average Wait Time:" in line:
            metrics.avg_wait_time = float(line.split(':')[1].strip().split()[0])
        elif "Average Response Time:" in line:
            metrics.avg_response_time = float(line.split(':')[1].strip().split()[0])
        elif "Average Turnaround Time:" in line:
            metrics.avg_turnaround_time = float(line.split(':')[1].strip().split()[0])
        elif "Total Time:" in line:
            metrics.total_time = int(line.split(':')[1].strip().split()[0])
    
    return metrics


def run_simulation(input_file: str, scheduler: str) -> PerformanceMetrics:
    """Run a single simulation and return metrics"""
    output_file = f"transitions_{scheduler}_{os.path.basename(input_file)}"
    
    try:
        result = subprocess.run(
            [sys.executable, "scheduler.py", input_file, scheduler, output_file],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        metrics = parse_output(result.stdout)
        metrics.scheduler = scheduler
        metrics.input_file = input_file
        
        return metrics
    
    except subprocess.TimeoutExpired:
        print(f"  ⚠️  Timeout running {scheduler} on {input_file}")
        return None
    except Exception as e:
        print(f"  ⚠️  Error running {scheduler} on {input_file}: {e}")
        return None


def run_all_tests() -> Dict[str, List[PerformanceMetrics]]:
    """Run all schedulers on all input files"""
    schedulers = ['fcfs', 'rr', 'priority', 'mlfq']
    input_files = [
        'input_cpu_bound.csv',
        'input_io_bound.csv',
        'input_mixed.csv',
        'input_priority_test.csv',
        'input_mlfq_showcase.csv'
    ]
    
    results = {f: [] for f in input_files}
    
    print("="*80)
    print("Running Comprehensive Scheduler Tests")
    print("="*80)
    print()
    
    for input_file in input_files:
        if not os.path.exists(input_file):
            print(f"⚠️  Skipping {input_file} (file not found)")
            continue
        
        print(f"Testing with {input_file}...")
        
        for scheduler in schedulers:
            print(f"  Running {scheduler.upper()}...", end=" ")
            metrics = run_simulation(input_file, scheduler)
            
            if metrics:
                results[input_file].append(metrics)
                print(f"✓ (Wait: {metrics.avg_wait_time:.2f}ms, "
                      f"Response: {metrics.avg_response_time:.2f}ms, "
                      f"Turnaround: {metrics.avg_turnaround_time:.2f}ms)")
            else:
                print("✗ Failed")
        
        print()
    
    return results


def print_comparison_table(results: Dict[str, List[PerformanceMetrics]]):
    """Print a comparison table of all results"""
    print("\n" + "="*80)
    print("PERFORMANCE COMPARISON SUMMARY")
    print("="*80)
    
    for input_file, metrics_list in results.items():
        if not metrics_list:
            continue
        
        print(f"\n{input_file}")
        print("-" * 80)
        print(f"{'Scheduler':<12} {'Wait Time':>12} {'Response':>12} {'Turnaround':>12} {'Total Time':>12}")
        print("-" * 80)
        
        for metrics in metrics_list:
            print(f"{metrics.scheduler.upper():<12} "
                  f"{metrics.avg_wait_time:>11.2f}ms "
                  f"{metrics.avg_response_time:>11.2f}ms "
                  f"{metrics.avg_turnaround_time:>11.2f}ms "
                  f"{metrics.total_time:>11}ms")
        
        # Highlight best performers
        if metrics_list:
            best_wait = min(metrics_list, key=lambda m: m.avg_wait_time)
            best_response = min(metrics_list, key=lambda m: m.avg_response_time)
            best_turnaround = min(metrics_list, key=lambda m: m.avg_turnaround_time)
            
            print("-" * 80)
            print(f"Best Wait Time:       {best_wait.scheduler.upper()} ({best_wait.avg_wait_time:.2f}ms)")
            print(f"Best Response Time:   {best_response.scheduler.upper()} ({best_response.avg_response_time:.2f}ms)")
            print(f"Best Turnaround Time: {best_turnaround.scheduler.upper()} ({best_turnaround.avg_turnaround_time:.2f}ms)")


def generate_analysis_report(results: Dict[str, List[PerformanceMetrics]]):
    """Generate detailed analysis of results"""
    print("\n" + "="*80)
    print("DETAILED ANALYSIS AND OBSERVATIONS")
    print("="*80)
    
    # Analyze CPU-bound workload
    print("\n1. CPU-BOUND WORKLOAD (input_cpu_bound.csv)")
    print("-" * 80)
    cpu_metrics = results.get('input_cpu_bound.csv', [])
    if cpu_metrics:
        print("Characteristics: Pure CPU processes with no I/O operations")
        print("\nObservations:")
        print("• FCFS: Simple and predictable, but suffers from convoy effect")
        print("  Long processes block shorter ones, increasing average wait time")
        print("• Round Robin: Better fairness, all processes get CPU time regularly")
        print("  Overhead from context switching every 2ms quantum")
        print("• Priority: Non-preemptive allows high-priority jobs to complete first")
        print("  Can lead to starvation of low-priority processes")
        print("• MLFQ: Adapts to process behavior, demotes CPU-intensive processes")
        print("  Provides good interactive response for mixed workloads")
        
        fcfs = next((m for m in cpu_metrics if m.scheduler == 'fcfs'), None)
        rr = next((m for m in cpu_metrics if m.scheduler == 'rr'), None)
        priority = next((m for m in cpu_metrics if m.scheduler == 'priority'), None)
        
        if fcfs and rr:
            print(f"\n• Wait time: Round Robin reduced wait by "
                  f"{((fcfs.avg_wait_time - rr.avg_wait_time) / fcfs.avg_wait_time * 100):.1f}% vs FCFS")
        if priority:
            print(f"• Priority scheduling gave {priority.avg_response_time:.2f}ms response time")
    
    # Analyze I/O-bound workload
    print("\n\n2. I/O-BOUND WORKLOAD (input_io_bound.csv)")
    print("-" * 80)
    io_metrics = results.get('input_io_bound.csv', [])
    if io_metrics:
        print("Characteristics: Frequent I/O operations causing process blocking")
        print("\nObservations:")
        print("• Frequent I/O creates natural preemption points")
        print("• CPU utilization naturally distributed across processes")
        print("• Response times generally better than CPU-bound due to shorter bursts")
        print("• MLFQ particularly effective: I/O-bound processes stay in high priority")
        print("• Round Robin shows less advantage since processes block frequently anyway")
        
        best_response = min(io_metrics, key=lambda m: m.avg_response_time)
        print(f"\n• Best response time: {best_response.scheduler.upper()} "
              f"({best_response.avg_response_time:.2f}ms)")
        print("• I/O operations reduce convoy effect seen in pure CPU workloads")
    
    # Analyze mixed workload
    print("\n\n3. MIXED WORKLOAD (input_mixed.csv)")
    print("-" * 80)
    mixed_metrics = results.get('input_mixed.csv', [])
    if mixed_metrics:
        print("Characteristics: Combination of CPU-bound and I/O-bound processes")
        print("\nObservations:")
        print("• Most realistic scenario for general-purpose systems")
        print("• Round Robin provides fairness but may slow CPU-bound processes")
        print("• MLFQ excels here: I/O-bound stay in high queues, CPU-bound demoted")
        print("• Priority scheduling can starve CPU-bound low-priority processes")
        print("• Balance between throughput and response time is critical")
        
        mlfq = next((m for m in mixed_metrics if m.scheduler == 'mlfq'), None)
        if mlfq:
            print(f"\n• MLFQ achieved {mlfq.avg_response_time:.2f}ms average response time")
            print("  by keeping interactive (I/O-bound) processes in high-priority queues")
    
    # Analyze priority test
    print("\n\n4. PRIORITY SCHEDULING TEST (input_priority_test.csv)")
    print("-" * 80)
    priority_metrics = results.get('input_priority_test.csv', [])
    if priority_metrics:
        print("Characteristics: Processes with explicit priority assignments")
        print("\nObservations:")
        print("• Priority scheduler clearly favors high-priority processes")
        print("• Non-preemptive nature can cause priority inversion")
        print("• FCFS ignores priority, treats all equally (longest wait time)")
        print("• Round Robin provides fairness regardless of priority")
        
        priority = next((m for m in priority_metrics if m.scheduler == 'priority'), None)
        fcfs = next((m for m in priority_metrics if m.scheduler == 'fcfs'), None)
        if priority and fcfs:
            print(f"\n• Priority scheduling reduced response time by "
                  f"{((fcfs.avg_response_time - priority.avg_response_time) / fcfs.avg_response_time * 100):.1f}% vs FCFS")
    
    # Analyze MLFQ showcase
    print("\n\n5. MLFQ SHOWCASE (input_mlfq_showcase.csv)")
    print("-" * 80)
    mlfq_metrics = results.get('input_mlfq_showcase.csv', [])
    if mlfq_metrics:
        print("Characteristics: Designed to demonstrate MLFQ's adaptive behavior")
        print("\nObservations:")
        print("• Short CPU bursts stay in high-priority Queue 1 (2ms quantum)")
        print("• Long CPU bursts get demoted to Queue 2 (6ms), then Queue 3 (FCFS)")
        print("• I/O-bound processes promoted back to Queue 1 after blocking")
        print("• Provides excellent response time for interactive processes")
        print("• Prevents starvation: lower queues eventually get CPU time")
        
        mlfq = next((m for m in mlfq_metrics if m.scheduler == 'mlfq'), None)
        rr = next((m for m in mlfq_metrics if m.scheduler == 'rr'), None)
        if mlfq and rr:
            print(f"\n• MLFQ response time: {mlfq.avg_response_time:.2f}ms")
            print(f"• Round Robin response time: {rr.avg_response_time:.2f}ms")
            if mlfq.avg_response_time < rr.avg_response_time:
                print("• MLFQ's adaptive queues provided better interactivity")
    
    # General conclusions
    print("\n\n6. GENERAL CONCLUSIONS")
    print("-" * 80)
    print("• FCFS: Simple but suffers from convoy effect; best for batch systems")
    print("• Round Robin: Good fairness; ideal for time-sharing systems")
    print("• Priority: Effective when priority is important; risk of starvation")
    print("• MLFQ: Most adaptive; excellent for mixed workloads with varied behavior")
    print("\nRecommendations by use case:")
    print("  - Batch processing: FCFS (simplicity) or Priority (importance-based)")
    print("  - Interactive systems: Round Robin or MLFQ")
    print("  - Mixed workloads: MLFQ (adapts to process behavior)")
    print("  - Real-time systems: Priority (with preemption modifications)")


def export_to_csv(results: Dict[str, List[PerformanceMetrics]]):
    """Export comparison results to CSV"""
    filename = "scheduler_comparison.csv"
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'Input_File', 'Scheduler', 'Avg_Wait_Time', 
            'Avg_Response_Time', 'Avg_Turnaround_Time', 'Total_Time'
        ])
        
        for input_file, metrics_list in results.items():
            for metrics in metrics_list:
                writer.writerow([
                    input_file,
                    metrics.scheduler.upper(),
                    f"{metrics.avg_wait_time:.2f}",
                    f"{metrics.avg_response_time:.2f}",
                    f"{metrics.avg_turnaround_time:.2f}",
                    metrics.total_time
                ])
    
    print(f"\n✓ Comparison results exported to {filename}")


def main():
    """Main test and comparison routine"""
    # Check if scheduler.py exists
    if not os.path.exists('scheduler.py'):
        print("Error: scheduler.py not found in current directory")
        sys.exit(1)
    
    # Run all tests
    results = run_all_tests()
    
    # Print comparison table
    print_comparison_table(results)
    
    # Generate detailed analysis
    generate_analysis_report(results)
    
    # Export to CSV
    export_to_csv(results)
    
    print("\n" + "="*80)
    print("Testing and analysis complete!")
    print("="*80)


if __name__ == "__main__":
    main()
