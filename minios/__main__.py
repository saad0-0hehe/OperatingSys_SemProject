"""
MiniOS entry point.

Supports:
    python3 -m minios                   -- interactive REPL
    python3 -m minios --script file.txt -- non-interactive script mode
    python3 -m minios --seed N          -- set random seed for workloads
    python3 -m minios probe             -- run Linux kernel probe directly
"""
import argparse
import sys
from minios.shell import Shell


def main() -> None:
    # Lecture 1: Operating system entry point, bootstrapping, and execution modes.
    parser = argparse.ArgumentParser(prog="minios", description="MiniOS CLI OS simulator")
    parser.add_argument("--script", metavar="FILE", help="run commands from FILE non-interactively")
    parser.add_argument("--seed", type=int, default=None, help="random seed for workload generation")
    # 'probe' sub-command: python3 -m minios probe
    parser.add_argument("subcommand", nargs="?", choices=["probe"], help="optional sub-command")
    args = parser.parse_args()

    shell = Shell(seed=args.seed)

    if args.subcommand == "probe":
        # Run probe directly without entering the REPL
        shell.dispatch("probe")
        return

    if args.script:
        try:
            with open(args.script, "r") as fh:
                for line in fh:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        shell.dispatch(line)
        except FileNotFoundError:
            print(f"ERR 1: script file not found: {args.script}")
            sys.exit(1)
    else:
        shell.run()


if __name__ == "__main__":
    main()
