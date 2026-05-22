# dirmap

**Visualize directory sizes with a treemap in the terminal.** Single-file Python, zero dependencies. Recursively scans directories and renders proportional bar charts so you can quickly spot space hogs.

## Install

```bash
curl -O https://raw.githubusercontent.com/milishiajay/dirmap/main/dirmap.py
chmod +x dirmap.py
sudo mv dirmap.py /usr/local/bin/dirmap
```

Or clone and run directly:

```bash
git clone https://github.com/milishiajay/dirmap.git
cd dirmap
python3 dirmap.py --help
```

## Quick Start

```bash
# Show treemap of current directory
dirmap .

# Show only top 20 largest items
dirmap --top 20 ~/

# Only show items larger than 100MB
dirmap --min-size 100M ~/Downloads

# Sort by name instead of size
dirmap --sort name .
```

## Pro Upgrade — $3-5 one-time

Unlock JSON export, CSV export, HTML interactive treemap, file extension breakdowns, change tracking (diff between snapshots), and ignore patterns (.git, node_modules, etc.).

Send $3-5 to one of these addresses, then email the transaction hash to `pro@dirmap.dev`:

- **ETH / Arbitrum:** `0xCCB45f967133BfA2a15300dFB9f11b838c717Aa7`
- **SOL:** `5au1npXjnAJzAaUZPJjocmguvKfeQAqZDcj1L2uW8b1a`

Include your wallet address for license key generation.

Run `dirmap --pro` anytime to see these addresses.

## Requirements

- Python 3.8+
- No pip dependencies (stdlib only)
