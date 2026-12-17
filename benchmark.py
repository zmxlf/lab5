import argparse
import csv
import subprocess
import sys
import time
from pathlib import Path
from scanner import parse_input, naive_search, ac_search, build_automaton


def median_run(function, repeats):
    values = []
    for _ in range(repeats):
        start = time.perf_counter()
        function()
        values.append(time.perf_counter() - start)
    values.sort()
    return values[len(values) // 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=960952)
    parser.add_argument("--size", type=int, default=200000)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", default="benchmark.csv")
    parser.add_argument("--counts", default="50,100,200,400,800")
    args = parser.parse_args()
    counts = [int(x) for x in args.counts.split(",") if x]
    rows = []

    for k in counts:
        generated = subprocess.run(
            [sys.executable, "gen.py", str(k), str(args.seed), "--size", str(args.size)],
            check=True, stdout=subprocess.PIPE
        ).stdout
        signatures, data, error = parse_input(generated)
        if error:
            raise RuntimeError(error)

        build_time = median_run(lambda: build_automaton(signatures), args.repeats)
        automaton = build_automaton(signatures)
        naive_time = median_run(lambda: naive_search(data, signatures), args.repeats)
        ac_time = median_run(lambda: ac_search(data, signatures, automaton), args.repeats)
        rows.append((k, len(data), sum(map(len, signatures)), args.repeats,
                     naive_time, build_time, ac_time))
        print(f"K={k:5d} | naive {naive_time:.6f} s | AC build {build_time:.6f} s | AC search {ac_time:.6f} s")

    with open(args.output, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["signatures", "data_bytes", "total_pattern_bytes", "repeats", "naive_search_seconds", "ac_build_seconds", "ac_search_seconds"])
        writer.writerows(rows)
    print(f"Таблица сохранена: {Path(args.output).resolve()}")


if __name__ == "__main__":
    main()
