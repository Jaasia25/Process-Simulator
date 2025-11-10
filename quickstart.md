# Quick Start Guide - Process Scheduling Simulator

Get up and running in 3 simple steps!

## 🚀 Quick Start (3 Steps)

### Step 1: Generate Test Files
```bash
python generate_inputs.py
```
**Output**: Creates 5 test CSV files with different workload characteristics

### Step 2: Run a Single Test
```bash
python scheduler.py input_mixed.csv mlfq
```
**Output**: 
- Console shows performance metrics
- Creates `transitions_mlfq.csv` with state changes

### Step 3: Compare All Algorithms
```bash
python test_and_compare.py
```
**Output**:
- Runs all 4 schedulers on all 5 input files
- Shows comparison tables
- Generates detailed analysis
- Creates `scheduler_comparison.csv`

## 📊 Sample Commands

```bash
# Test FCFS on CPU-bound workload
python scheduler.py input_cpu_bound.csv fcfs

# Test Round Robin on I/O-bound workload
python scheduler.py input_io_bound.csv rr

# Test Priority scheduling
python scheduler.py input_priority_test.csv priority

# Test MLFQ (bonus feature)
python scheduler.py input_mlfq_showcase.csv mlfq
```

## 📝 Create Your Own Input

Create `my_test.csv`:
```csv
Pid,Arrival_Time,Total_CPU_Time,IO_Period,IO_Duration,Priority
1,0,20,5,3,2
2,2,15,0,0,1
3,5,25,10,5,3
```

Run it:
```bash
python scheduler.py my_test.csv rr
```

## 🎯 Understanding Output

### Console Output
```
============================================================
Performance Metrics for Round Robin (q=2ms)
============================================================
Average Wait Time:       15.40 ms  ← Time in ready queue
Average Response Time:   3.20 ms   ← Time to first CPU
Average Turnaround Time: 98.60 ms  ← Total time (arrival→done)
============================================================
```

### State Transition Log (CSV)
```csv
Time,Pid,Old_State,New_State
0,1,New,Ready           ← Process 1 arrived
0,1,Ready,Running       ← Process 1 got CPU
5,1,Running,Waiting     ← Process 1 requested I/O
8,1,Waiting,Ready       ← Process 1 I/O completed
```

## 🔍 What Each Test Shows

| File | Tests | Best For |
|------|-------|----------|
| `input_cpu_bound.csv` | Pure CPU work | Seeing convoy effect in FCFS |
| `input_io_bound.csv` | Frequent I/O | I/O's impact on scheduling |
| `input_mixed.csv` | Realistic mix | Overall algorithm comparison |
| `input_priority_test.csv` | Priority levels | Priority scheduler behavior |
| `input_mlfq_showcase.csv` | MLFQ features | Adaptive queue management |

## 💡 Pro Tips

1. **Start with mixed workload**: Most realistic scenario
   ```bash
   python scheduler.py input_mixed.csv mlfq
   ```

2. **Compare all at once**: See which algorithm wins
   ```bash
   python test_and_compare.py
   ```

3. **Check transition logs**: Understand exact behavior
   ```bash
   cat transitions_mlfq.csv
   ```

4. **Modify test files**: Create edge cases
   - All processes arrive at time 0
   - Long CPU bursts (100+ ms)
   - No I/O operations
   - Extreme priorities

## 🎓 Expected Results

### CPU-Bound Workload
- **FCFS**: Longest wait times (convoy effect)
- **Round Robin**: Better fairness
- **Priority**: Depends on priority distribution
- **MLFQ**: Good balance

### I/O-Bound Workload
- **All algorithms**: Better than CPU-bound
- **MLFQ**: Best response time
- Frequent I/O → natural fairness

### Mixed Workload
- **MLFQ**: Usually wins (adaptive)
- **Round Robin**: Good all-rounder
- **Priority**: Can starve low-priority

## 🐛 Common Issues

**"FileNotFoundError: scheduler.py"**
- Make sure you saved the main simulator code as `scheduler.py`

**"No processes terminated"**
- Check your CSV format
- Ensure Total_CPU_Time > 0

**Very long simulation times**
- Reduce Total_CPU_Time values
- Check for errors in I/O parameters

## 📈 Interpreting Metrics

### Wait Time
```
Low wait = efficient scheduling
High wait = processes waiting too long
```

### Response Time
```
Low response = quick first access to CPU
Critical for interactive systems
```

### Turnaround Time
```
Total completion time
Lower = better throughput
```

## 🎯 Assignment Checklist

- [ ] Generate sample inputs
- [ ] Run FCFS, RR, Priority on 3+ inputs
- [ ] Analyze which performs best for each metric
- [ ] Implement MLFQ (bonus)
- [ ] Document observations
- [ ] Compare results across algorithms

## 🚀 Advanced Usage

### Custom Time Quantum
Modify `scheduler.py` line 98:
```python
'rr': RoundRobinScheduler(time_quantum=5),  # Change from 2 to 5
```

### Add Debug Output
Add after line 283 in `run()`:
```python
if self.system_clock % 10 == 0:  # Every 10ms
    print(f"Time {self.system_clock}: {len(self.ready_queue)} ready, "
          f"{len(self.waiting_queue)} waiting")
```

### Visualize Results
```python
import matplotlib.pyplot as plt
# Add after running simulations
schedulers = ['FCFS', 'RR', 'Priority', 'MLFQ']
wait_times = [15.2, 12.3, 13.8, 10.5]  # From results
plt.bar(schedulers, wait_times)
plt.title('Average Wait Time Comparison')
plt.ylabel('Time (ms)')
plt.show()
```

## 📚 Next Steps

1. Run all tests: `python test_and_compare.py`
2. Read detailed analysis in output
3. Experiment with custom inputs
4. Try different scenarios (all arrive at once, staggered arrivals, etc.)
5. Document your findings

---

**Need Help?** Check the full README.md for detailed explanations!
