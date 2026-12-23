'''
Purpose of the program:
    Measures the execution speed and memory allocations of Python code.
 
How to use: 
    Insert the code you want to benchmark into the test_code() function.
 
Configuration:
    MEASUREMENT_COUNT: Number of function calls in one measurement.
    REPEAT_COUNT: Number of measurement repetitions.
    WARMUP_RUNS: Number of warmup sequences before measurements begin.
 
Features: 
    - Warmup runs to reduce the impact of initial performance variations.
    - Multiple function calls per measurement to make performance differences easier to detect.
    - Repeated measurements to collect more data and calculate statistics.
    - Execution time and memory allocation tracking.
 
Python version: 3.15.0.
 
Program structure:
1. Libraries, modules, constants
2. Function to input your code
3. Warming up program
4. Measuring time
    Measuring
    Calculating
    Display
5. Measuring memory
    Measuring
    Display
6. Main
'''
#------------------------------------------------------------------------
import timeit
import tracemalloc      # Track memory allocation made by Python.
import statistics
import gc
 
# Benchmark configuration
MEASUREMENT_COUNT = 100_000
REPEAT_COUNT = 10
WARMUP_RUNS = 2
#------------------------------------------------------------------------
# Function that we measure.
def test_code():
    """Insert the code you want to benchmark here."""
    #pass
    numbers = [1, 2, 3, 4, 5]
 
    total = 0
    [total := total + x for x in numbers]
 
 
    #raise ValueError("Test error")
#------------------------------------------------------------------------
# Warmup
def warmup(warmup_runs, measurement_count):
    """Perform warmup runs before benchmarking."""
    print("Preparing benchmark...")
 
    for _ in range(warmup_runs):
        for _ in range(measurement_count):
            test_code()
 
    gc.collect()    # Removal of unnecessary objects after warming up.
#------------------------------------------------------------------------
# Measuring time
def measuring_time(repeat_count, measurement_count):
    """Measure execution time and calculate statistics."""
    print("Measuring time...")
 
    execution_times = timeit.repeat(
        stmt="test_code()",
        globals=globals(),
        number=measurement_count,
        repeat=repeat_count
    )
 
    best_time, median_time, average_time = time_calculation(execution_times)
 
    time_output(measurement_count, repeat_count, best_time, median_time, average_time)
 
    return best_time, median_time, average_time
 
def time_calculation(execution_times):
    """Calculating time measurement results."""
    best_time = min(execution_times)
    median_time = statistics.median(execution_times)
    average_time = statistics.mean(execution_times)
    return best_time, median_time, average_time
 
def time_output(measurement_count, repeat_count, best_time, median_time, average_time):
    """Display time measurement results."""
    print("\n=== Performance ===")
    print(f"Calls per measurement: {measurement_count:,}")
    print(f"Number of measurements: {repeat_count}")
    print(f"Best time: {best_time:.6f} s")
    print(f"Median time: {median_time:.6f} s")
    print(f"Average time: {average_time:.6f} s")
 
    print(
        f"Median per call: "
        f"{median_time / measurement_count * 1_000_000:.3f} µs"
    )
#------------------------------------------------------------------------
# Measuring memory
def measuring_memory():
    """Measure memory allocations during code execution."""
    print("\nMeasuring memory...")
 
    gc.collect()
    tracemalloc.start()
    try:
        initial_memory, _ = tracemalloc.get_traced_memory()
        tracemalloc.reset_peak()
 
        test_code()
 
        current_memory, peak_memory = (
            tracemalloc.get_traced_memory()
        )
 
        current_increase = max(
            0, current_memory - initial_memory
        )
 
        peak_increase = max(
            0, peak_memory - initial_memory
        )
        memory_output(current_increase, peak_increase)
 
    finally:
        tracemalloc.stop()
 
    return current_increase, peak_increase
 
def memory_output(current_increase, peak_increase):
    """Display memory measurement results."""  
    print("\n=== Memory ===")
 
    print(
        f"Current increase: "
        f"{current_increase / 1024:.3f} KB"
    )
 
    print(
        f"Peak increase: "
        f"{peak_increase / 1024:.3f} KB"
    )
#------------------------------------------------------------------------
# Main
def main():
    warmup(WARMUP_RUNS, MEASUREMENT_COUNT)
    best_time, median_time, average_time = measuring_time(REPEAT_COUNT, MEASUREMENT_COUNT)
    current_increase, peak_increase = measuring_memory()
 
    print("\n=== Summary ===")
    print(
        f"Time (best / median / average): "
        f"{best_time:.6f} s / {median_time:.6f} s / {average_time:.6f} s"
    )
    print(
        f"Memory (current / peak increase): "
        f"{current_increase / 1024:.3f} KB / {peak_increase / 1024:.3f} KB"
    )
    print("\nBenchmark finished.")
#------------------------------------------------------------------------
if __name__ == "__main__":
    """Allow us to add program as module. Otherwise program will launch main."""
    main()