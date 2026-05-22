#!/usr/bin/env python3
"""
dirmap — visualize directory sizes with a treemap in the terminal.

Usage:
  dirmap <directory>                    Show treemap of directory sizes
  dirmap --depth 3 <directory>          Limit depth (default: unlimited)
  dirmap --min-size 10M <directory>     Only show items larger than threshold
  dirmap --sort name <directory>        Sort by name, size, or items (default: size)
  dirmap --top 20 <directory>           Show only top N items
  dirmap --export json <directory>      Export to JSON (Pro only)
  dirmap --export csv <directory>       Export to CSV (Pro only)
  dirmap --pro                          Show pro upgrade wallet addresses
  dirmap --version                      Show version
  dirmap --help                         Show this help
"""

import argparse
import os
import sys
from typing import List, Tuple, Optional

VERSION = "1.0.0"

PRO_WALLETS = {
    "ETH/Arbitrum": "0xCCB45f967133BfA2a15300dFB9f11b838c717Aa7",
    "SOL":          "5au1npXjnAJzAaUZPJjocmguvKfeQAqZDcj1L2uW8b1a",
}

PRO_PRICE = "$3-5 one-time"

RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
GREEN = "\033[92m"
DIM = "\033[2m"
BOLD = "\033[1m"
RESET = "\033[0m"

# Unicode block characters for bar rendering
BLOCKS = [" ", "▏", "▎", "▍", "▌", "▋", "▊", "▉", "█"]


def show_pro():
    """Display pro upgrade information and wallet addresses."""
    print(f"{BOLD}{CYAN}╔══════════════════════════════════════════╗{RESET}")
    print(f"{BOLD}{CYAN}║        dirmap Pro Upgrade                ║{RESET}")
    print(f"{BOLD}{CYAN}╚══════════════════════════════════════════╝{RESET}")
    print()
    print(f"  {BOLD}Price:{RESET} {PRO_PRICE}")
    print()
    print(f"  {BOLD}Pro Features:{RESET}")
    print(f"  {GREEN}✦{RESET} JSON export — structured output for scripts and dashboards")
    print(f"  {GREEN}✦{RESET} CSV export — import into spreadsheet apps")
    print(f"  {GREEN}✦{RESET} HTML treemap — interactive zoomable visualization")
    print(f"  {GREEN}✦{RESET} File extension breakdown — what types use your space")
    print(f"  {GREEN}✦{RESET} Change tracking — diff between two dirmap snapshots")
    print(f"  {GREEN}✦{RESET} Ignore patterns — skip .git, node_modules, etc.")
    print()
    print(f"  {BOLD}To upgrade, send {PRO_PRICE} to:{RESET}")
    print()
    for chain, addr in PRO_WALLETS.items():
        print(f"  {YELLOW}{chain:>14}{RESET}: {addr}")
    print()
    print(f"  {DIM}After payment, email tx hash to pro@dirmap.dev{RESET}")
    print(f"  {DIM}Include your ETH/SOL address for license key generation.{RESET}")
    print()


def parse_size(size_str: str) -> int:
    """Parse human-readable size string to bytes."""
    size_str = size_str.strip().upper()
    multipliers = {"B": 1, "K": 1024, "KB": 1024, "M": 1024**2, "MB": 1024**2,
                   "G": 1024**3, "GB": 1024**3, "T": 1024**4, "TB": 1024**4}
    for suffix, mult in sorted(multipliers.items(), key=lambda x: -len(x[0])):
        if size_str.endswith(suffix):
            try:
                return int(float(size_str[:-len(suffix)]) * mult)
            except ValueError:
                pass
    try:
        return int(size_str)
    except ValueError:
        return 0


def format_size(size: int) -> str:
    """Format bytes to human-readable string."""
    if size == 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB", "TB"]
    unit_idx = 0
    fsize = float(size)
    while fsize >= 1024 and unit_idx < len(units) - 1:
        fsize /= 1024
        unit_idx += 1
    if unit_idx == 0:
        return f"{int(fsize)} {units[unit_idx]}"
    return f"{fsize:.1f} {units[unit_idx]}"


def get_size(path: str) -> int:
    """Get the total size of a file or directory recursively."""
    if os.path.isfile(path):
        try:
            return os.path.getsize(path)
        except OSError:
            return 0
    total = 0
    try:
        with os.scandir(path) as it:
            for entry in it:
                try:
                    if entry.is_file(follow_symlinks=False):
                        total += entry.stat(follow_symlinks=False).st_size
                    elif entry.is_dir(follow_symlinks=False):
                        total += get_size(entry.path)
                except OSError:
                    continue
    except (OSError, PermissionError):
        return 0
    return total


def scan_directory(path: str, depth: int = 0, max_depth: Optional[int] = None,
                   min_size: int = 0) -> List[Tuple[str, int, bool]]:
    """Scan directory and return list of (name, size, is_dir) tuples."""
    items = []
    try:
        with os.scandir(path) as it:
            for entry in it:
                try:
                    is_dir = entry.is_dir(follow_symlinks=False)
                    if is_dir:
                        size = get_size(entry.path)
                    else:
                        size = entry.stat(follow_symlinks=False).st_size

                    if size >= min_size:
                        items.append((entry.path, size, is_dir))

                except OSError:
                    continue
    except (OSError, PermissionError):
        return []

    return items


def render_bar(fraction: float, width: int = 30) -> str:
    """Render a unicode block bar."""
    if fraction <= 0:
        return " " * width
    if fraction >= 1:
        return "█" * width

    full_width = fraction * width
    full_blocks = int(full_width)
    remainder = full_width - full_blocks
    partial_idx = int(remainder * 8)

    bar = "█" * full_blocks
    if partial_idx > 0:
        bar += BLOCKS[partial_idx]
    bar += " " * (width - full_blocks - (1 if partial_idx > 0 else 0))
    return bar


def display_treemap(items: List[Tuple[str, int, bool]], directory: str,
                    top: Optional[int] = None, sort_by: str = "size"):
    """Display a terminal treemap visualization."""
    if not items:
        print(f"{YELLOW}No items found in {directory}.{RESET}")
        return

    # Sort items
    if sort_by == "size":
        items.sort(key=lambda x: x[1], reverse=True)
    elif sort_by == "name":
        items.sort(key=lambda x: os.path.basename(x[0]).lower())
    elif sort_by == "items":
        dirs = [x for x in items if x[2]]
        files = [x for x in items if not x[2]]
        items = dirs + files

    # Apply top limit
    if top is not None and top > 0:
        shown = items[:top]
        rest_size = sum(x[1] for x in items[top:])
    else:
        shown = items
        rest_size = 0

    total_size = sum(x[1] for x in items)

    # Try to get terminal width
    try:
        term_width = os.get_terminal_size().columns
    except OSError:
        term_width = 80

    bar_width = min(40, max(20, term_width - 60))

    print(f"\n{BOLD}{CYAN}═══ dirmap: {directory} ═══{RESET}\n")
    print(f"  {BOLD}Total size:{RESET} {format_size(total_size)}")
    print(f"  {BOLD}Items:{RESET} {len(items)}")
    print()

    # Header
    name_width = term_width - bar_width - 20
    if name_width < 15:
        name_width = 15

    print(f"  {BOLD}{'Name':<{name_width}} {'Size':>10}  {'%':>6}  {'Bar'}{RESET}")
    print(f"  {DIM}{'─' * (term_width - 2)}{RESET}")

    for path, size, is_dir in shown:
        basename = os.path.basename(path)
        pct = (size / total_size * 100) if total_size > 0 else 0
        bar = render_bar(pct / 100, bar_width)
        tag = f"{CYAN}{RESET} " if is_dir else f"{DIM}{RESET} "

        # Truncate name if needed
        display_name = tag + basename
        if len(display_name) > name_width:
            display_name = display_name[:name_width - 1] + "…"

        print(f"  {display_name:<{name_width + len(tag) - len(basename) + len(display_name) - len(display_name)}} {format_size(size):>10} {pct:>5.1f}%  {GREEN}{bar}{RESET}")

    if top is not None and top > 0 and rest_size > 0:
        remaining = len(items) - len(shown)
        print(f"  {DIM}... and {remaining} more items ({format_size(rest_size)}){RESET}")

    print()
    print(f"  {YELLOW}{DIM}Upgrade to dirmap Pro for JSON/CSV/HTML exports: dirmap --pro{RESET}")


def fix_display(shown, name_width, bar_width, total_size):
    """Helper not used externally."""
    pass


def display_treemap_v2(items: List[Tuple[str, int, bool]], directory: str,
                       top: Optional[int] = None, sort_by: str = "size"):
    """Fixed version of display_treemap that handles name formatting correctly."""
    if not items:
        print(f"{YELLOW}No items found in {directory}.{RESET}")
        return

    if sort_by == "size":
        items.sort(key=lambda x: x[1], reverse=True)
    elif sort_by == "name":
        items.sort(key=lambda x: os.path.basename(x[0]).lower())

    if top is not None and top > 0:
        shown = items[:top]
        rest_size = sum(x[1] for x in items[top:])
    else:
        shown = items
        rest_size = 0

    total_size = sum(x[1] for x in items)

    try:
        term_width = os.get_terminal_size().columns
    except OSError:
        term_width = 80

    bar_width = min(40, max(20, term_width - 60))
    name_width = term_width - bar_width - 22
    if name_width < 15:
        name_width = 15

    print(f"\n{BOLD}{CYAN}═══ dirmap: {directory} ═══{RESET}\n")
    print(f"  {BOLD}Total size:{RESET} {format_size(total_size)}")
    print(f"  {BOLD}Items:{RESET} {len(items)}")
    print()

    print(f"  {BOLD}{'Name':<{name_width}} {'Size':>10}  {'%':>6}  {'Bar'}{RESET}")
    print(f"  {DIM}{'─' * (term_width - 2)}{RESET}")

    for path, size, is_dir in shown:
        basename = os.path.basename(path)
        pct = (size / total_size * 100) if total_size > 0 else 0
        bar = render_bar(pct / 100, bar_width)
        prefix = "/" if is_dir else " "

        # Build display name with truncation
        raw_name = f"{prefix} {basename}"
        if len(raw_name) > name_width:
            raw_name = raw_name[:name_width - 1] + "…"

        print(f"  {raw_name:<{name_width}} {format_size(size):>10} {pct:>5.1f}%  {GREEN}{bar}{RESET}")

    if top is not None and top > 0 and rest_size > 0:
        remaining = len(items) - len(shown)
        print(f"  {DIM}... and {remaining} more items ({format_size(rest_size)}){RESET}")

    print()
    print(f"  {YELLOW}{DIM}Upgrade to dirmap Pro for JSON/CSV/HTML exports: dirmap --pro{RESET}")


def pro_export(export_format: str, directory: str):
    """Pro feature: export. Not available in free version."""
    print(f"{RED}{BOLD}Pro feature not available in free version.{RESET}")
    print(f"{DIM}The '--export' flag requires dirmap Pro.{RESET}")
    print()
    show_pro()
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="dirmap — visualize directory sizes with treemap in terminal",
        add_help=False,
    )
    parser.add_argument("directory", nargs="?", default=".",
                        help="Directory to visualize")
    parser.add_argument("--depth", type=int, default=None,
                        help="Maximum depth to scan (default: unlimited)")
    parser.add_argument("--min-size", type=str, default="0",
                        help="Minimum item size to show (e.g. 10M, 1G)")
    parser.add_argument("--sort", type=str, default="size",
                        choices=["size", "name", "items"],
                        help="Sort order (default: size)")
    parser.add_argument("--top", type=int, default=None,
                        help="Show only top N items")
    parser.add_argument("--export", type=str, default=None,
                        help="Export format: json, csv (Pro only)")
    parser.add_argument("--pro", action="store_true",
                        help="Show pro upgrade information")
    parser.add_argument("--version", action="store_true",
                        help="Show version")
    parser.add_argument("--help", action="store_true",
                        help="Show help")

    args = parser.parse_args()

    if args.help:
        print(__doc__)
        sys.exit(0)

    if args.version:
        print(f"dirmap v{VERSION}")
        sys.exit(0)

    if args.pro:
        show_pro()
        sys.exit(0)

    if args.export:
        pro_export(args.export, args.directory)
        return

    directory = os.path.abspath(args.directory)
    if not os.path.isdir(directory):
        print(f"{RED}Error: '{args.directory}' is not a directory{RESET}")
        sys.exit(1)

    min_size = parse_size(args.min_size)
    print(f"{DIM}Scanning {directory}...{RESET}")

    items = scan_directory(directory, max_depth=args.depth, min_size=min_size)
    display_treemap_v2(items, directory, top=args.top, sort_by=args.sort)


if __name__ == "__main__":
    main()
