# gem5 Cache Hierarchy Experiments

A Computer Organization course project exploring classic caches in gem5. Six archived x86 syscall-emulation runs cover adding an L3 cache, comparing cache-write variants, and changing L3 associativity under LFU replacement.

## Quick start

Run from the repository root with Python 3.10 or newer. The results reader uses the standard library and works without a gem5 installation.

```bash
python3 -m gem5_results
python3 -m gem5_results --format csv > cache-results.csv
python3 -m gem5_results "result/quicksort 2way with lfu" "result/quicksort fullway with lfu"
```

Each run directory needs `config.ini` and `stats.txt`. The reader uses the last complete statistics dump and takes L3 geometry and replacement policy from the configuration. The CSV reports miss rates as fractions between 0 and 1. Empty L3 fields indicate an absent cache or unavailable statistic. It reports simulated ticks, rather than wall-clock time spent running gem5.

## Archived results

| Workload | Comparison | Simulated ticks | Configuration evidence |
| --- | --- | ---: | --- |
| Hello | L2 without L3 | 77,407,500 | [Baseline](result/basic_build/) |
| Hello | +16 MiB, 16-way L3 with LRU | 77,682,000 | [L3 run](result/enable_l3/) |
| Multiply | Write-back label, 1 MiB, 4-way L3 with LFU | 1,962,477,230,000 | [Write-back run](result/4way%20writeback%20multiply/) |
| Multiply | Write-through label, 1 MiB, 4-way L3 with LFU | 6,000,778,434,000 | [Write-through run](result/4way%20write%20through/) |
| Quicksort | 1 MiB, 2-way L3 with LFU | 1,110,076,919,000 | [2-way run](result/quicksort%202way%20with%20lfu/) |
| Quicksort | 1 MiB, direct-mapped L3 with LFU | 1,101,449,812,000 | [Direct-mapped run](result/quicksort%20fullway%20with%20lfu/) |

The quicksort folder named `fullway` records `assoc=1`, so the archived run is direct-mapped. The two multiply runs have identical parsed INI configurations. Their labels name the intended C++ variants, but the files do not record which simulator binary produced each run. The observed tick difference is evidence from these runs, with the cause still unverified.

## Repository layout

| Path | Purpose |
| --- | --- |
| [`gem5_results/`](gem5_results/) | Python command-line reader and parser |
| [`result/`](result/) | Original `config.ini`, `config.json`, and `stats.txt` outputs |
| [`legacy/gem5/`](legacy/gem5/) | Original gem5 configuration and source snapshots |
| [`tests/`](tests/) | Parser, CLI, and archived-result regression tests |

## Simulation reproducibility

The archived simulator files are replacement files for a legacy gem5 checkout. The original gem5 revision, simulator executable, exact command lines, and the `multiply` and `quicksort` workload binaries are absent. The documented commands reproduce the **analysis of the archived runs**. Rerunning the historical experiments requires recovering that toolchain and workloads. See the [source archive notes](legacy/gem5/README.md) and [gem5 output documentation](https://www.gem5.org/documentation/learning_gem5/part1/gem5_stats/).

## Development

```bash
python3 -m pip install ruff==0.17.6
ruff check gem5_results tests
ruff format --check gem5_results tests
python3 -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for commit conventions.
