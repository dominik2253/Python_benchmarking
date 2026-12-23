# Python benchmark

A small tool that measures the **execution time** and **memory allocations** of a Python function.

## Requirements

- Python 3.15
- Standard library only (no installation, no `pip`)

## Usage

Your code goes into a function called `test_code()`. There are two ways to provide it.

**A) Edit `test_code()` in `benchmark.py`**, then run:

```
python benchmark.py
```

**B) Put your code in a separate file** and pass it as an argument:

```
python benchmark.py my_code.py
```

### Options

| Option     | Meaning                                       | Default  |
|------------|-----------------------------------------------|----------|
| `--count`  | Calls of `test_code()` in one measurement     | `100000` |
| `--repeat` | Number of measurements (repetitions)          | `10`     |
| `--warmup` | Number of warmup sequences before measuring   | `2`      |

`--count` and `--repeat` must be at least 1, `--warmup` at least 0.

```
python benchmark.py my_code.py --count 1000 --repeat 5 --warmup 1
```

## Writing your own file

The file must define a callable `test_code()`. Everything inside it is measured.

```python
# my_code.py
def test_code():
    data = list(range(1000))
    return sum(x * x for x in data)
```

See `example_code.py`. If the file is missing or has no `test_code()`, the program exits with an error message.

## What is measured

**Time**
- `test_code()` is first called `--warmup` × `--count` times to warm things up, then `gc.collect()` runs.
- Time is measured with `timeit.repeat`: `--repeat` measurements, each of `--count` calls.
- Reported: best, median and average time of a measurement, plus the median time per call in µs.

**Memory**
- Measured with `tracemalloc`, in **a single call** of `test_code()` after warmup.
- Reported: current increase (memory still allocated after the call) and peak increase (highest point during the call), both in KB.

## Sample output

`python benchmark.py example_code.py --count 1000 --repeat 5` (your numbers will differ):

```
Preparing benchmark...
Measuring time...

=== Performance ===
Calls per measurement: 1,000
Number of measurements: 5
Best time: 0.067587 s
Median time: 0.067864 s
Average time: 0.067895 s
Median per call: 67.864 µs

Measuring memory...

=== Memory ===
Current increase: 0.109 KB
Peak increase: 31.570 KB

=== Summary ===
Time (best / median / average): 0.067587 s / 0.067864 s / 0.067895 s
Memory (current / peak increase): 0.109 KB / 31.570 KB

Benchmark finished.
```

## Running the tests

From the project folder:

```
python -m unittest test_benchmark -v
```

## Notes and limitations

- `tracemalloc` sees only allocations made through Python's memory allocator. Memory allocated directly by C extensions may not be counted.
- Memory is measured from a single call, so the result can vary between runs.
- Everything inside `test_code()` is measured, including loading or creating data. Put only the code you want to measure there.
- Use a smaller `--count` for slow functions, otherwise the run takes very long (total calls ≈ `count × (warmup + repeat)`).
