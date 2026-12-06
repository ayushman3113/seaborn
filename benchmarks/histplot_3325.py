"""Run each method in a fresh process for comparable Linux peak RSS readings."""
import argparse
import cProfile
import platform
import resource
from statistics import median
from time import perf_counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def run(method, size, profile=False):
    values = np.random.default_rng(3325).integers(0, 10, size=size)
    edges = np.arange(11) - 0.5
    expected = np.histogram(values, bins=edges)[0]
    times = []
    profiler = cProfile.Profile()
    for i in range(5):
        fig, ax = plt.subplots()
        try:
            if profile and i == 0:
                profiler.enable()
            start = perf_counter()
            if method == "seaborn":
                sns.histplot(x=values, bins=edges, ax=ax)
            else:
                ax.hist(values, bins=edges)
            elapsed = perf_counter() - start
            profiler.disable()
            np.testing.assert_array_equal([p.get_height() for p in ax.patches], expected)
            if i:
                times.append(elapsed)
        finally:
            plt.close(fig)
    print(platform.platform(), platform.python_version(), "seaborn", sns.__version__,
          "numpy", np.__version__, "pandas", pd.__version__, "matplotlib", matplotlib.__version__)
    print(f"{method} n={size} median={median(times):.4f}s "
          f"peak_process_rss={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB")
    if profile:
        import pstats
        pstats.Stats(profiler).sort_stats("cumulative").print_stats(35)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("method", choices=["seaborn", "matplotlib"])
    parser.add_argument("size", type=int)
    parser.add_argument("--profile", action="store_true")
    args = parser.parse_args()
    run(args.method, args.size, args.profile)
