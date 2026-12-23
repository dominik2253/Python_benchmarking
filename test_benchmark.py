import os
import tempfile
import tracemalloc
import unittest
from unittest import mock
 
import benchmark
 
 
class TestTimeCalculation(unittest.TestCase):
    def test_statistics(self):
        best, median, average = benchmark.time_calculation([3.0, 1.0, 2.0, 6.0])
        self.assertEqual(best, 1.0)
        self.assertEqual(median, 2.5)
        self.assertEqual(average, 3.0)
 
    def test_single_value(self):
        self.assertEqual(benchmark.time_calculation([0.5]), (0.5, 0.5, 0.5))
 
 
class TestWarmup(unittest.TestCase):
    def test_call_count(self):
        with mock.patch.object(benchmark, "test_code") as fn:
            benchmark.warmup(3, 4)
        self.assertEqual(fn.call_count, 12)
 
 
class TestMeasuringTime(unittest.TestCase):
    def test_returns_stats_and_prints(self):
        with mock.patch.object(benchmark.timeit, "repeat", return_value=[0.2, 0.1, 0.3]) as rep:
            with mock.patch("builtins.print") as pr:
                result = benchmark.measuring_time(3, 1000)
        self.assertEqual(rep.call_args.kwargs["number"], 1000)
        self.assertEqual(rep.call_args.kwargs["repeat"], 3)
        self.assertEqual(result[0], 0.1)
        self.assertEqual(result[1], 0.2)
        self.assertAlmostEqual(result[2], 0.2)
        printed = " ".join(str(c.args[0]) for c in pr.call_args_list)
        self.assertIn("Best time", printed)
        self.assertIn("Median per call", printed)
 
    def test_real_run(self):
        with mock.patch("builtins.print"):
            best, median, average = benchmark.measuring_time(2, 10)
        self.assertTrue(0 < best <= median)
        self.assertGreater(average, 0)
 
 
class TestMeasuringMemory(unittest.TestCase):
    def test_allocation_detected(self):
        keep = []
        with mock.patch.object(benchmark, "test_code", lambda: keep.append(bytearray(100_000))):
            with mock.patch("builtins.print"):
                current, peak = benchmark.measuring_memory()
        self.assertGreaterEqual(current, 100_000)
        self.assertGreaterEqual(peak, current)
 
    def test_freed_memory_shows_in_peak_only(self):
        with mock.patch.object(benchmark, "test_code", lambda: bytearray(100_000)):
            with mock.patch("builtins.print"):
                current, peak = benchmark.measuring_memory()
        self.assertLess(current, 10_000)
        self.assertGreaterEqual(peak, 100_000)
 
    def test_never_negative(self):
        with mock.patch.object(benchmark, "test_code", lambda: None):
            with mock.patch("builtins.print"):
                current, peak = benchmark.measuring_memory()
        self.assertGreaterEqual(current, 0)
        self.assertGreaterEqual(peak, 0)
 
    def test_tracemalloc_stopped_on_error(self):
        def boom():
            raise ValueError("boom")
        with mock.patch.object(benchmark, "test_code", boom):
            with mock.patch("builtins.print"):
                with self.assertRaises(ValueError):
                    benchmark.measuring_memory()
        self.assertFalse(tracemalloc.is_tracing())
 
 
class TestOutputAndMain(unittest.TestCase):
    def test_memory_output_kb(self):
        with mock.patch("builtins.print") as pr:
            benchmark.memory_output(2048, 4096)
        printed = " ".join(str(c.args[0]) for c in pr.call_args_list)
        self.assertIn("2.000 KB", printed)
        self.assertIn("4.000 KB", printed)
 
    def test_main_prints_summary(self):
        with mock.patch.object(benchmark, "warmup"), \
             mock.patch.object(benchmark, "measuring_time", return_value=(0.1, 0.2, 0.3)), \
             mock.patch.object(benchmark, "measuring_memory", return_value=(1024, 2048)), \
             mock.patch("builtins.print") as pr:
            benchmark.main([])
        printed = "\n".join(str(c.args[0]) for c in pr.call_args_list)
        self.assertIn("=== Summary ===", printed)
        self.assertIn("0.100000 s / 0.200000 s / 0.300000 s", printed)
        self.assertIn("1.000 KB / 2.000 KB", printed)
        self.assertIn("Benchmark finished.", printed)
 
    def test_main_uses_cli_options(self):
        with mock.patch.object(benchmark, "warmup") as w, \
             mock.patch.object(benchmark, "measuring_time", return_value=(0.1, 0.2, 0.3)) as mt, \
             mock.patch.object(benchmark, "measuring_memory", return_value=(0, 0)), \
             mock.patch("builtins.print"):
            benchmark.main(["--count", "7", "--repeat", "3", "--warmup", "1"])
        w.assert_called_once_with(1, 7)
        mt.assert_called_once_with(3, 7)
 
    def test_main_defaults(self):
        args = benchmark.parse_args([])
        self.assertEqual((args.count, args.repeat, args.warmup),
                         (benchmark.MEASUREMENT_COUNT, benchmark.REPEAT_COUNT, benchmark.WARMUP_RUNS))
        self.assertIsNone(args.file)
 
    def test_invalid_options(self):
        with mock.patch("sys.stderr"), self.assertRaises(SystemExit):
            benchmark.parse_args(["--count", "0"])
 
    def test_test_code_runs(self):
        self.assertIsNone(benchmark.test_code())
 
 
class TestLoadUserFile(unittest.TestCase):
    def setUp(self):
        self._orig = benchmark.test_code
        self.addCleanup(lambda: setattr(benchmark, "test_code", self._orig))
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
 
    def write(self, code):
        path = os.path.join(self.tmp.name, "user.py")
        with open(path, "w") as f:
            f.write(code)
        return path
 
    def test_loads_test_code(self):
        path = self.write("def test_code():\n    return 42\n")
        benchmark.load_user_file(path)
        self.assertEqual(benchmark.test_code(), 42)
 
    def test_missing_test_code(self):
        with self.assertRaises(SystemExit):
            benchmark.load_user_file(self.write("y = 1\n"))
 
    def test_missing_file(self):
        with self.assertRaises(SystemExit):
            benchmark.load_user_file("/nonexistent/file.py")
 
 
if __name__ == "__main__":
    unittest.main()
 