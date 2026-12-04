"""Parse archived gem5 configurations and the latest complete statistics dump."""

from configparser import ConfigParser
from configparser import Error as ConfigError
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

BEGIN = "---------- Begin Simulation Statistics ----------"
END = "---------- End Simulation Statistics   ----------"


@dataclass(frozen=True)
class Run:
    name: str
    workload: str
    cpu_model: str
    sim_ticks: int
    sim_insts: int
    cpu_cycles: int
    l3_size_bytes: int | None
    l3_assoc: int | None
    l3_organization: str | None
    l3_replacement: str | None
    l3_miss_rate: float | None


def read_stats(path: Path) -> dict[str, str]:
    """Read scalars from the latest complete section, ignoring interrupted dumps."""
    current = None
    latest = None
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            line = line.strip()
            if line == BEGIN:
                current = {}
            elif line == END and current is not None:
                latest, current = current, None
            elif current is not None:
                parts = line.split("#", 1)[0].split()
                if len(parts) >= 2:
                    current[parts[0]] = parts[1]
    if latest is None:
        raise ValueError(f"{path}: no complete statistics dump")
    return latest


def stat(stats, *keys):
    for key in keys:
        if key in stats:
            return stats[key]
    raise ValueError(f"missing statistic {keys[0]}")


def cache_organization(size: int, ways: int, line_size: int) -> str:
    if min(size, ways, line_size) <= 0 or size % (ways * line_size):
        raise ValueError(
            "L3 size, associativity, and cache line size do not form whole sets"
        )
    if ways == 1:
        return "direct-mapped"
    if size == ways * line_size:
        return "fully-associative"
    return "set-associative"


def read_run(directory: Path) -> Run:
    config = ConfigParser(interpolation=None)
    try:
        with (directory / "config.ini").open(encoding="utf-8") as stream:
            config.read_file(stream)
        stats = read_stats(directory / "stats.txt")
        size = ways = organization = replacement = miss_rate = None
        if "system.l3" in config:
            l3 = config["system.l3"]
            size, ways = l3.getint("size"), l3.getint("assoc")
            organization = cache_organization(
                size, ways, config["system"].getint("cache_line_size")
            )
            policy_section = l3.get("replacement_policy")
            replacement = (
                config.get(policy_section, "type", fallback=None)
                if policy_section
                else None
            )
            raw_rate = stats.get(
                "system.l3.overall_miss_rate::total",
                stats.get("system.l3.overallMissRate::total"),
            )
            if raw_rate is not None:
                rate = float(raw_rate)
                if isfinite(rate):
                    if not 0 <= rate <= 1:
                        raise ValueError("L3 miss rate must be between 0 and 1")
                    miss_rate = rate

        return Run(
            name=directory.name,
            workload=config["system.cpu.workload"]["executable"],
            cpu_model=config["system.cpu"]["type"],
            sim_ticks=int(stat(stats, "sim_ticks", "simTicks")),
            sim_insts=int(stat(stats, "sim_insts", "simInsts")),
            cpu_cycles=int(stat(stats, "system.cpu.numCycles")),
            l3_size_bytes=size,
            l3_assoc=ways,
            l3_organization=organization,
            l3_replacement=replacement,
            l3_miss_rate=miss_rate,
        )
    except (ConfigError, KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"{directory}: {exc}") from exc
