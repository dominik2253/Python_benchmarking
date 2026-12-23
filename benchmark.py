'''
Purpose of the program:
    Measures the execution speed and memory allocations of Python code.
 
How to use:
    A) Edit test_code() in this file, then run:   python benchmark.py
    B) Put your code in a separate file and run:  python benchmark.py my_code.py
 
    Your file must define:
        test_code()   Required. Everything inside is measured (time and memory).
 
Options:
    --count N    Number of function calls in one measurement (default 100000).
    --repeat N   Number of measurement repetitions (default 10).
    --warmup N   Number of warmup sequences before measurements (default 2).
 
Features:
    - Warmup runs to reduce the impact of initial performance variations.
    - Multiple function calls per measurement to make performance differences easier to detect.
    - Repeated measurements to collect more data and calculate statistics.
    - Execution time and memory allocation tracking (memory: single call after warmup).
 
Python version: 3.15.0.
 
Program structure:
1. Libraries, modules, constants
2. Function to input your code
3. Loading code from a file
4. Warming up program
5. Measuring time
6. Measuring memory
7. Main
'''
#------------------------------------------------------------------------
import timeit
import tracemalloc      # Track memory allocation made by Python.
import statistics
import gc
import argparse
import importlib.util
import os
 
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
# Loading code from another file
def load_user_file(path):
    """Load test_code from a Python file."""
    global test_code
 
    if not os.path.isfile(path):
        raise SystemExit(f"Error: file not found: {path}")
 
    spec = importlib.util.spec_from_file_location("user_benchmark_code", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
 
    if not callable(getattr(module, "test_code", None)):
        raise SystemExit(f"Error: {path} must define a test_code() function.")
 
    test_code = module.test_code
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
def parse_args(argv=None):
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Measure execution time and memory allocations of test_code()."
    )
    parser.add_argument("file", nargs="?",
                        help="Python file defining test_code().")
    parser.add_argument("--count", type=int, default=MEASUREMENT_COUNT,
                        help="Calls per measurement (default: %(default)s).")
    parser.add_argument("--repeat", type=int, default=REPEAT_COUNT,
                        help="Number of measurements (default: %(default)s).")
    parser.add_argument("--warmup", type=int, default=WARMUP_RUNS,
                        help="Warmup sequences (default: %(default)s).")
    args = parser.parse_args(argv)
    if args.count < 1 or args.repeat < 1 or args.warmup < 0:
        parser.error("--count and --repeat must be >= 1, --warmup must be >= 0.")
    return args
 
def main(argv=None):
    args = parse_args(argv)
    if args.file:
        load_user_file(args.file)
 
    warmup(args.warmup, args.count)
    best_time, median_time, average_time = measuring_time(args.repeat, args.count)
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
 