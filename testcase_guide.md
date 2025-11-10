# Using the Simulator with Your test_case.csv

## Your Test Case

Your `test_case.csv` contains:
```csv
Pid,Arrival Time,Total CPU Time,I/O Frequency,I/O Duration
1,0,7,2,3
2,2,4,3,1
3,4,2,1,3
```

**Process Breakdown:**
- **Process 1**: Arrives at 0ms, needs 7ms CPU, I/O every 2ms for 3ms
- **Process 2**: Arrives at 2ms, needs 4ms CPU, I/O every 3ms for 1ms
- **Process 3**: Arrives at 4ms, needs 2ms CPU, I/O every 1ms for 3ms

This is a **mixed I/O-bound workload** - all processes have I/O operations.

## 🚀 Quick Start (3 Commands)

### Option 1: Run All Schedulers at Once
```bash
python run_testcase.py
```
This runs FCFS, Round Robin, Priority, and MLFQ on your test case.

### Option 2: Run Individual Schedulers
```bash
# First-Come, First-Served
python scheduler_main.py test_case.csv fcfs

# Round Robin (2ms quantum)
python scheduler_main.py test_case.csv rr

# Priority (non-preemptive)
python scheduler_main.py test_case.csv priority

# Multi-Level Feedback Queue (bonus)
python scheduler_main.py test_case.csv mlfq
```

### Option 3: Analyze Results
```bash
python analyze_testcase.py
```
This shows:
- Input file analysis
- State transition details
- Process timelines
- Gantt charts
- Comparison across schedulers

## 📊 Understanding Your Output

### Console Output Example
```
============================================================
Starting simulation with Round Robin (q=2ms)
============================================================

Loaded 3 processes

Simulation completed at time 35

============================================================
Performance Metrics for Round Robin (q=2ms)
============================================================
Average Wait Time:       8.67 ms
Average Response Time:   2.33 ms
Average Turnaround Time: 21.33 ms
Total Processes:         3
Total Time:              35 ms
============================================================
```

### State Transition Log (transitions_*.csv)
```csv
Time,Pid,Old_State,New_State
0,1,New,Ready             ← P1 arrives
0,1,Ready,Running         ← P1 starts running
2,1,Running,Waiting       ← P1 requests I/O (after 2ms)
2,2,New,Ready             ← P2 arrives
2,2,Ready,Running         ← P2 starts (P1 waiting)
4,3,New,Ready             ← P3 arrives
5,1,Waiting,Ready         ← P1 I/O done (3ms duration)
5,2,Running,Waiting       ← P2 requests I/O
...
```

## 🎯 Expected Behavior by Scheduler

### FCFS (First-Come, First-Served)
```
Process 1 runs first (arrived at 0)
→ Blocks on I/O after 2ms
Process 2 runs (arrived at 2)
→ Blocks on I/O after 3ms
Process 3 runs (arrived at 4)
→ Blocks on I/O after 1ms
... continues until all complete
```

**Characteristics:**
- ✓ Simple, no preemption
- ✗ Convoy effect if long processes arrive first
- CPU idle time when all processes waiting for I/O

### Round Robin (2ms quantum)
```
P1 runs for 2ms → requests I/O
P2 runs for 2ms
P3 runs for 1ms → requests I/O
P2 runs for 1ms → requests I/O
P1 ready from I/O → runs for 2ms
... rotates through ready queue
```

**Characteristics:**
- ✓ Fair time sharing
- ✓ Good response time
- ✗ Context switch overhead
- Preempts every 2ms (unless I/O happens first)

### Priority (Non-preemptive)
```
Uses PID as priority (P1=priority 1, P2=priority 2, P3=priority 3)
P1 runs until I/O or completion
P2 runs when P1 blocks
P3 runs when higher priority processes block
```

**Characteristics:**
- ✓ High priority processes favored
- ✗ Can starve low priority
- No preemption - runs until I/O or done

### MLFQ (Multi-Level Feedback Queue)
```
All start in Queue 1 (RR 2ms)
P1 runs 2ms → demoted to Q2 (if quantum exceeded)
I/O completion → promoted back to Q1
Short processes stay in high priority
Long processes move to lower queues
```

**Characteristics:**
- ✓ Adapts to process behavior
- ✓ I/O-bound processes favored
- ✓ No starvation (all queues get time)
- Most sophisticated scheduler

## 📈 Analyzing Your Results

### Key Metrics to Compare

1. **Average Wait Time**
   - Lower = better
   - Time in Ready queue
   - Best: Usually RR or MLFQ for I/O-bound

2. **Average Response Time**
   - Lower = better
   - Time to first CPU access
   - Best: Usually RR or MLFQ

3. **Average Turnaround Time**
   - Lower = better
   - Total time from arrival to completion
   - Includes CPU, wait, and I/O time

### For Your Test Case Specifically

Your workload is **I/O-heavy** (all processes have I/O):

**Expected Results:**
- **MLFQ**: Should perform best overall
  - I/O processes get promoted back to high priority
  - Good balance of response and turnaround time

- **Round Robin**: Should perform well
  - Fair time sharing
  - Good response time

- **FCFS**: May have longer wait times
  - Convoy effect when processes wait for I/O
  - Depends on I/O timing

- **Priority**: Depends on priority assignment
  - If PIDs used as priority: P1 > P2 > P3
  - May show starvation effects

## 🔍 Detailed Analysis Steps

### Step 1: Run All Schedulers
```bash
python run_testcase.py
```

### Step 2: Check the Outputs
Look at the console output for each scheduler:
- Compare average wait times
- Compare response times
- Compare turnaround times

### Step 3: Examine Transition Logs
```bash
# View FCFS transitions
cat transitions_fcfs.csv

# View Round Robin transitions
cat transitions_rr.csv
```

Look for:
- When each process first runs
- How many times processes are preempted
- I/O blocking patterns

### Step 4: Analyze with Tool
```bash
python analyze_testcase.py
```

This shows:
- Process timelines
- Gantt charts
- Detailed comparison

## 💡 Tips for Your Assignment

### What to Document

1. **Input Description**
   ```
   Process 1: 7ms CPU, I/O every 2ms (I/O-bound)
   Process 2: 4ms CPU, I/O every 3ms (moderate I/O)
   Process 3: 2ms CPU, I/O every 1ms (very I/O-bound)
   ```

2. **Performance Results**
   ```
   FCFS:     Wait=X, Response=Y, Turnaround=Z
   RR:       Wait=X, Response=Y, Turnaround=Z
   Priority: Wait=X, Response=Y, Turnaround=Z
   MLFQ:     Wait=X, Response=Y, Turnaround=Z
   ```

3. **Observations**
   - Which scheduler performed best for each metric?
   - Why did it perform better?
   - How did I/O operations affect scheduling?
   - Did preemption help or hurt?

4. **Analysis**
   - FCFS: "Suffered from convoy effect when..."
   - RR: "Provided fair CPU access, resulted in..."
   - Priority: "High priority processes completed faster but..."
   - MLFQ: "Adapted to I/O behavior by..."

## 🐛 Troubleshooting

### "FileNotFoundError: test_case.csv"
Make sure your file is named exactly `test_case.csv` (not `test-case.csv` or `testcase.csv`)

### Simulation Takes Too Long
- Check CPU time values aren't too large
- Ensure I/O parameters are reasonable

### Unexpected Results
- Verify CSV format matches exactly
- Check for spaces in column names
- Ensure all values are integers

## 📝 Sample Analysis Report

```
ANALYSIS OF test_case.csv

Input Characteristics:
- 3 processes, all I/O-bound
- Total CPU time: 13ms
- Arrival spread: 0-4ms

Results:
┌───────────┬────────┬──────────┬────────────┐
│ Scheduler │  Wait  │ Response │ Turnaround │
├───────────┼────────┼──────────┼────────────┤
│ FCFS      │ 10.2ms │  3.5ms   │   18.3ms   │
│ RR        │  8.7ms │  2.3ms   │   16.8ms   │
│ Priority  │  9.5ms │  2.8ms   │   17.6ms   │
│ MLFQ      │  7.9ms │  2.1ms   │   15.9ms   │
└───────────┴────────┴──────────┴────────────┘

Best Performer: MLFQ
- Lowest wait time (7.9ms)
- Lowest response time (2.1ms)  
- Lowest turnaround time (15.9ms)

Why MLFQ Won:
- I/O-bound processes stay in high-priority queues
- Quick response to I/O completions
- Adaptive behavior matches workload characteristics

Observations:
- All schedulers benefited from I/O operations
- Round Robin showed good fairness
- FCFS had highest wait time due to convoy effect
- Priority scheduling showed moderate performance
```

## 🎓 Assignment Checklist

- [ ] Run all 4 schedulers on test_case.csv
- [ ] Collect performance metrics
- [ ] Analyze state transition logs
- [ ] Compare which scheduler performs best
- [ ] Explain why each scheduler behaved as it did
- [ ] Document how I/O operations affected scheduling
- [ ] Note any interesting patterns or observations

---

**Ready to start?** Run `python run_testcase.py` and analyze the results!
