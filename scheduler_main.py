"""
Process Scheduling Simulator
Main module containing PCB, Scheduler implementations, and simulation loop
"""

import csv
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional
from collections import deque
import sys


class ProcessState(Enum):
    """Process states following the standard process state diagram"""
    NEW = "New"
    READY = "Ready"
    RUNNING = "Running"
    WAITING = "Waiting"
    TERMINATED = "Terminated"


@dataclass
class PCB:
    """Process Control Block to track process metrics and state"""
    pid: int
    arrival_time: int
    total_cpu_time: int
    io_period: int  # Time before I/O request
    io_duration: int
    priority: int
    
    # State tracking
    state: ProcessState = ProcessState.NEW
    
    # Timing metrics
    remaining_cpu_time: int = 0
    cpu_time_used: int = 0
    wait_time: int = 0
    response_time: int = -1  # -1 means not yet responded
    turnaround_time: int = 0
    
    # I/O tracking
    time_until_io: int = 0
    io_remaining: int = 0
    
    # Round Robin tracking
    time_quantum_used: int = 0
    
    # MLFQ tracking
    queue_level: int = 1
    
    def __post_init__(self):
        self.remaining_cpu_time = self.total_cpu_time
        self.time_until_io = self.io_period
    
    def __repr__(self):
        return f"PCB(pid={self.pid}, state={self.state.value}, remaining={self.remaining_cpu_time})"


class StateTransitionLogger:
    """Logs all state transitions to a CSV file"""
    def __init__(self, filename: str):
        self.filename = filename
        self.transitions = []
    
    def log_transition(self, time: int, pid: int, old_state: ProcessState, new_state: ProcessState):
        """Record a state transition"""
        self.transitions.append({
            'Time': time,
            'Pid': pid,
            'Old_State': old_state.value,
            'New_State': new_state.value
        })
    
    def write_to_file(self):
        """Write all transitions to CSV file"""
        with open(self.filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['Time', 'Pid', 'Old_State', 'New_State'])
            writer.writeheader()
            writer.writerows(self.transitions)


class Scheduler:
    """Base class for scheduling algorithms"""
    def __init__(self, name: str):
        self.name = name
    
    def select_process(self, ready_queue: List[PCB]) -> Optional[PCB]:
        """Select next process to run from ready queue"""
        raise NotImplementedError
    
    def should_preempt(self, current: PCB, ready_queue: List[PCB]) -> bool:
        """Check if current process should be preempted"""
        return False


class FCFSScheduler(Scheduler):
    """First-Come, First-Served Scheduler"""
    def __init__(self):
        super().__init__("FCFS")
    
    def select_process(self, ready_queue: List[PCB]) -> Optional[PCB]:
        if not ready_queue:
            return None
        # Select process that arrived earliest
        return min(ready_queue, key=lambda p: p.arrival_time)


class RoundRobinScheduler(Scheduler):
    """Round Robin Scheduler with configurable time quantum"""
    def __init__(self, time_quantum: int = 2):
        super().__init__(f"Round Robin (q={time_quantum}ms)")
        self.time_quantum = time_quantum
    
    def select_process(self, ready_queue: List[PCB]) -> Optional[PCB]:
        if not ready_queue:
            return None
        # Select first process in queue (FIFO)
        return ready_queue[0]
    
    def should_preempt(self, current: PCB, ready_queue: List[PCB]) -> bool:
        """Preempt if time quantum exceeded"""
        return current.time_quantum_used >= self.time_quantum


class PriorityScheduler(Scheduler):
    """Non-preemptive Priority Scheduler (lower number = higher priority)"""
    def __init__(self):
        super().__init__("Priority (Non-preemptive)")
    
    def select_process(self, ready_queue: List[PCB]) -> Optional[PCB]:
        if not ready_queue:
            return None
        # Select process with highest priority (lowest priority number)
        return min(ready_queue, key=lambda p: (p.priority, p.arrival_time))


class MLFQScheduler(Scheduler):
    """Multi-Level Feedback Queue Scheduler"""
    def __init__(self):
        super().__init__("MLFQ")
        self.q1_quantum = 2  # Queue 1: RR with 2ms
        self.q2_quantum = 6  # Queue 2: RR with 6ms
        # Queue 3: FCFS (no quantum)
    
    def select_process(self, ready_queue: List[PCB]) -> Optional[PCB]:
        if not ready_queue:
            return None
        
        # Select from highest priority queue first
        q1_processes = [p for p in ready_queue if p.queue_level == 1]
        if q1_processes:
            return q1_processes[0]
        
        q2_processes = [p for p in ready_queue if p.queue_level == 2]
        if q2_processes:
            return q2_processes[0]
        
        q3_processes = [p for p in ready_queue if p.queue_level == 3]
        if q3_processes:
            return q3_processes[0]
        
        return None
    
    def should_preempt(self, current: PCB, ready_queue: List[PCB]) -> bool:
        """Preempt based on queue level and time quantum"""
        # Check if higher priority process arrived
        for process in ready_queue:
            if process.queue_level < current.queue_level:
                return True
        
        # Check time quantum for current queue
        if current.queue_level == 1 and current.time_quantum_used >= self.q1_quantum:
            return True
        elif current.queue_level == 2 and current.time_quantum_used >= self.q2_quantum:
            return True
        
        return False
    
    def demote_process(self, process: PCB):
        """Move process to lower priority queue"""
        if process.queue_level < 3:
            process.queue_level += 1
    
    def promote_on_io(self, process: PCB):
        """Reset process to highest priority queue after I/O"""
        process.queue_level = 1


class ProcessSchedulerSimulator:
    """Main simulator managing PCBs, queues, and scheduling"""
    def __init__(self, scheduler: Scheduler, output_file: str = "transitions.csv"):
        self.scheduler = scheduler
        self.logger = StateTransitionLogger(output_file)
        
        self.system_clock = 0
        self.processes: List[PCB] = []
        self.ready_queue: List[PCB] = []
        self.waiting_queue: List[PCB] = []
        self.current_process: Optional[PCB] = None
        self.terminated_processes: List[PCB] = []
    
    def load_processes(self, filename: str):
        """Load processes from CSV file"""
        with open(filename, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Handle different column name formats
                pid = int(row.get('Pid') or row.get('PID'))
                
                # Arrival time variations
                arrival_time = int(row.get('Arrival_Time') or 
                                 row.get('Arrival Time') or 
                                 row.get('ArrivalTime'))
                
                # Total CPU time variations
                total_cpu_time = int(row.get('Total_CPU_Time') or 
                                   row.get('Total CPU Time') or 
                                   row.get('TotalCPUTime'))
                
                # I/O Period variations (frequency)
                io_period = int(row.get('IO_Period') or 
                              row.get('I/O_Period') or 
                              row.get('I/O Period') or 
                              row.get('I/O Frequency') or 
                              row.get('IO_Frequency') or '0')
                
                # I/O Duration variations
                io_duration = int(row.get('IO_Duration') or 
                                row.get('I/O_Duration') or 
                                row.get('I/O Duration') or '0')
                
                # Priority (optional, default to pid if not present)
                priority = int(row.get('Priority') or pid)
                
                pcb = PCB(
                    pid=pid,
                    arrival_time=arrival_time,
                    total_cpu_time=total_cpu_time,
                    io_period=io_period,
                    io_duration=io_duration,
                    priority=priority
                )
                self.processes.append(pcb)
        
        print(f"Loaded {len(self.processes)} processes")
    
    def change_state(self, process: PCB, new_state: ProcessState):
        """Change process state and log transition"""
        if process.state != new_state:
            self.logger.log_transition(self.system_clock, process.pid, process.state, new_state)
            process.state = new_state
    
    def check_new_arrivals(self):
        """Move newly arrived processes from NEW to READY"""
        for process in self.processes:
            if process.state == ProcessState.NEW and process.arrival_time <= self.system_clock:
                self.change_state(process, ProcessState.READY)
                self.ready_queue.append(process)
    
    def check_io_completion(self):
        """Check if any waiting processes have completed I/O"""
        completed_io = []
        for process in self.waiting_queue:
            process.io_remaining -= 1
            if process.io_remaining <= 0:
                completed_io.append(process)
        
        for process in completed_io:
            self.waiting_queue.remove(process)
            self.change_state(process, ProcessState.READY)
            
            # MLFQ: promote to highest priority queue after I/O
            if isinstance(self.scheduler, MLFQScheduler):
                self.scheduler.promote_on_io(process)
            
            self.ready_queue.append(process)
    
    def update_wait_times(self):
        """Update wait time for all processes in ready queue"""
        for process in self.ready_queue:
            process.wait_time += 1
    
    def run_current_process(self):
        """Execute current process for 1 time unit"""
        if not self.current_process:
            return
        
        process = self.current_process
        
        # Update metrics
        process.remaining_cpu_time -= 1
        process.cpu_time_used += 1
        process.time_quantum_used += 1
        
        # Update time until next I/O
        if process.io_period > 0:
            process.time_until_io -= 1
        
        # Check for I/O request
        if process.io_period > 0 and process.time_until_io == 0 and process.remaining_cpu_time > 0:
            # Process requests I/O
            self.change_state(process, ProcessState.WAITING)
            process.io_remaining = process.io_duration
            process.time_until_io = process.io_period  # Reset for next I/O
            process.time_quantum_used = 0
            self.waiting_queue.append(process)
            self.current_process = None
            return
        
        # Check for process completion
        if process.remaining_cpu_time == 0:
            self.change_state(process, ProcessState.TERMINATED)
            process.turnaround_time = self.system_clock - process.arrival_time
            self.terminated_processes.append(process)
            self.current_process = None
            return
        
        # Check for preemption
        if self.scheduler.should_preempt(process, self.ready_queue):
            self.change_state(process, ProcessState.READY)
            
            # MLFQ: demote process if quantum exceeded
            if isinstance(self.scheduler, MLFQScheduler):
                self.scheduler.demote_process(process)
            
            process.time_quantum_used = 0
            self.ready_queue.append(process)
            self.current_process = None
    
    def dispatch_process(self):
        """Select and dispatch next process from ready queue"""
        if self.current_process is None and self.ready_queue:
            next_process = self.scheduler.select_process(self.ready_queue)
            if next_process:
                self.ready_queue.remove(next_process)
                self.change_state(next_process, ProcessState.RUNNING)
                self.current_process = next_process
                
                # Record response time on first dispatch
                if next_process.response_time == -1:
                    next_process.response_time = self.system_clock - next_process.arrival_time
                
                # Reset quantum counter
                next_process.time_quantum_used = 0
    
    def all_processes_terminated(self) -> bool:
        """Check if simulation is complete"""
        return len(self.terminated_processes) == len(self.processes)
    
    def run(self):
        """Main simulation loop"""
        print(f"\n{'='*60}")
        print(f"Starting simulation with {self.scheduler.name}")
        print(f"{'='*60}\n")
        
        while not self.all_processes_terminated():
            # 1. Check for new arrivals (NEW -> READY)
            self.check_new_arrivals()
            
            # 2. Check for I/O completion (WAITING -> READY)
            self.check_io_completion()
            
            # 3. Update wait times for ready processes
            self.update_wait_times()
            
            # 4. Run current process
            self.run_current_process()
            
            # 5. Dispatch next process if CPU is idle
            self.dispatch_process()
            
            # Advance system clock
            self.system_clock += 1
            
            # Safety check to prevent infinite loops
            if self.system_clock > 100000:
                print("WARNING: Simulation exceeded 100,000 time units. Stopping.")
                break
        
        print(f"\nSimulation completed at time {self.system_clock}")
        
        # Write transitions to file
        self.logger.write_to_file()
        print(f"State transitions written to {self.logger.filename}")
        
        # Print performance metrics
        self.print_metrics()
    
    def print_metrics(self):
        """Calculate and print average performance metrics"""
        if not self.terminated_processes:
            print("No processes terminated")
            return
        
        avg_wait = sum(p.wait_time for p in self.terminated_processes) / len(self.terminated_processes)
        avg_response = sum(p.response_time for p in self.terminated_processes) / len(self.terminated_processes)
        avg_turnaround = sum(p.turnaround_time for p in self.terminated_processes) / len(self.terminated_processes)
        
        print(f"\n{'='*60}")
        print(f"Performance Metrics for {self.scheduler.name}")
        print(f"{'='*60}")
        print(f"Average Wait Time:       {avg_wait:.2f} ms")
        print(f"Average Response Time:   {avg_response:.2f} ms")
        print(f"Average Turnaround Time: {avg_turnaround:.2f} ms")
        print(f"Total Processes:         {len(self.terminated_processes)}")
        print(f"Total Time:              {self.system_clock} ms")
        print(f"{'='*60}\n")


def main():
    """Main entry point"""
    if len(sys.argv) < 3:
        print("Usage: python scheduler_main.py <input_file> <scheduler_type> [output_file]")
        print("Scheduler types: fcfs, rr, priority, mlfq")
        sys.exit(1)
    
    input_file = sys.argv[1]
    scheduler_type = sys.argv[2].lower()
    output_file = sys.argv[3] if len(sys.argv) > 3 else f"transitions_{scheduler_type}.csv"
    
    # Create scheduler based on type
    schedulers = {
        'fcfs': FCFSScheduler(),
        'rr': RoundRobinScheduler(time_quantum=2),
        'priority': PriorityScheduler(),
        'mlfq': MLFQScheduler()
    }
    
    if scheduler_type not in schedulers:
        print(f"Unknown scheduler type: {scheduler_type}")
        print(f"Available types: {', '.join(schedulers.keys())}")
        sys.exit(1)
    
    scheduler = schedulers[scheduler_type]
    
    # Create and run simulator
    simulator = ProcessSchedulerSimulator(scheduler, output_file)
    simulator.load_processes(input_file)
    simulator.run()


if __name__ == "__main__":
    main()
