import argparse
import sys
from pathlib import Path
from scanner import parse_input, naive_search, ac_search, build_automaton, format_results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--method", choices=("naive", "ac"), required=True)
    parser.add_argument("input")
    parser.add_argument("output")
    args = parser.parse_args()

    try:
        raw = Path(args.input).read_bytes()
    except OSError:
        Path(args.output).write_bytes(b"ERROR 1 bad_header\n")
        return 0

    signatures, data, error = parse_input(raw)
    if error is not None:
        Path(args.output).write_bytes(error.encode("ascii"))
        return 0

    if args.method == "naive":
        results = naive_search(data, signatures)
    else:
        automaton = build_automaton(signatures)
        results = ac_search(data, signatures, automaton)

    Path(args.output).write_bytes(format_results(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
