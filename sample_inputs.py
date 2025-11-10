"""
Generate sample input files for testing different scheduling scenarios
"""

import csv


def create_cpu_bound_workload():
    """CPU-bound processes with minimal I/O"""
    processes = [
        # Pid, Arrival_Time, Total_CPU_Time, IO_Period, IO_Duration, Priority
        [1, 0, 20, 0, 0, 3],      # Pure CPU, low priority
        [2, 2, 15, 0, 0, 1],      # Pure CPU, high priority
        [3, 4, 25, 0, 0, 2],      # Pure CPU, medium priority
        [4, 6, 10, 0, 0, 4],      # Pure CPU, lowest priority
        [5, 8, 18, 0, 0, 1],      # Pure CPU, high priority
    ]
    
    with open('input_cpu_bound.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Pid', 'Arrival_Time', 'Total_CPU_Time', 'IO_Period', 'IO_Duration', 'Priority'])
        writer.writerows(processes)
    
    print("Created input_cpu_bound.csv - CPU-intensive workload with no I/O")


def create_io_bound_workload():
    """I/O-bound processes with frequent I/O operations"""
    processes = [
        # Frequent I/O operations
        [1, 0, 20, 3, 5, 2],      # I/O every 3ms for 5ms
        [2, 1, 18, 2, 4, 1],      # I/O every 2ms for 4ms
        [3, 2, 25, 4, 6, 3],      # I/O every 4ms for 6ms
        [4, 3, 15, 3, 3, 2],      # I/O every 3ms for 3ms
        [5, 5, 22, 5, 7, 1],      # I/O every 5ms for 7ms
    ]
    
    with open('input_io_bound.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Pid', 'Arrival_Time', 'Total_CPU_Time', 'IO_Period', 'IO_Duration', 'Priority'])
        writer.writerows(processes)
    
    print("Created input_io_bound.csv - I/O-intensive workload with frequent blocking")


def create_mixed_workload():
    """Mixed workload with both CPU and I/O bound processes"""
    processes = [
        # Mix of CPU-bound and I/O-bound
        [1, 0, 30, 0, 0, 3],       # Pure CPU-bound
        [2, 2, 20, 3, 4, 1],       # I/O-bound
        [3, 4, 25, 0, 0, 2],       # Pure CPU-bound
        [4, 5, 18, 2, 3, 2],       # I/O-bound
        [5, 7, 15, 5, 2, 4],       # Light I/O
        [6, 10, 22, 0, 0, 1],      # Pure CPU-bound
        [7, 12, 16, 4, 5, 3],      # I/O-bound
    ]
    
    with open('input_mixed.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Pid', 'Arrival_Time', 'Total_CPU_Time', 'IO_Period', 'IO_Duration', 'Priority'])
        writer.writerows(processes)
    
    print("Created input_mixed.csv - Mixed workload with CPU and I/O bound processes")


def create_priority_test():
    """Test priority scheduling with clear priority differences"""
    processes = [
        # All arrive at same time, different priorities
        [1, 0, 10, 0, 0, 4],       # Lowest priority
        [2, 0, 10, 0, 0, 1],       # Highest priority
        [3, 0, 10, 0, 0, 3],       # Low priority
        [4, 0, 10, 0, 0, 2],       # High priority
        [5, 5, 8, 0, 0, 1],        # Highest priority, late arrival
    ]
    
    with open('input_priority_test.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Pid', 'Arrival_Time', 'Total_CPU_Time', 'IO_Period', 'IO_Duration', 'Priority'])
        writer.writerows(processes)
    
    print("Created input_priority_test.csv - Priority scheduling test case")


def create_mlfq_showcase():
    """Showcase MLFQ behavior with mixed CPU bursts"""
    processes = [
        # Short CPU bursts (should stay in high priority)
        [1, 0, 8, 0, 0, 1],        # Short burst
        [2, 1, 6, 0, 0, 1],        # Short burst
        
        # Long CPU bursts (should get demoted)
        [3, 2, 30, 0, 0, 1],       # Long burst
        [4, 3, 25, 0, 0, 1],       # Long burst
        
        # I/O bound (should get promoted back)
        [5, 5, 20, 3, 4, 1],       # I/O operations
        [6, 7, 18, 2, 3, 1],       # I/O operations
        
        # Late arriving short burst
        [7, 15, 5, 0, 0, 1],       # Should get high priority
    ]
    
    with open('input_mlfq_showcase.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Pid', 'Arrival_Time', 'Total_CPU_Time', 'IO_Period', 'IO_Duration', 'Priority'])
        writer.writerows(processes)
    
    print("Created input_mlfq_showcase.csv - MLFQ demonstration with varied workload")


def main():
    """Generate all sample input files"""
    print("Generating sample input files...\n")
    
    create_cpu_bound_workload()
    create_io_bound_workload()
    create_mixed_workload()
    create_priority_test()
    create_mlfq_showcase()
    
    print("\nAll sample files created successfully!")
    print("\nFile descriptions:")
    print("  - input_cpu_bound.csv: Pure CPU-intensive processes")
    print("  - input_io_bound.csv: Frequent I/O operations")
    print("  - input_mixed.csv: Mix of CPU and I/O bound processes")
    print("  - input_priority_test.csv: Priority scheduling test")
    print("  - input_mlfq_showcase.csv: MLFQ demonstration")


if __name__ == "__main__":
    main()
