# Wenum

Wenum is a web application fuzzer based on [Wfuzz](https://github.com/xmendez/wfuzz), originally maintained by [WebFuzzForge](https://github.com/WebFuzzForge/wenum).

The project focuses on web application enumeration and directory structure discovery.

## Requirements

- Python 3.10 or newer
- [uv](https://docs.astral.sh/uv/)
- Git

## Installation

Install Wenum as an isolated CLI tool using uv:

```bash
uv tool install git+https://github.com/0x2bad/wenum.git
```

Verify the installation:

```bash
wenum --help
```

### Running without installation

```bash
uvx --from git+https://github.com/0x2bad/wenum.git wenum --help
```

### Updating

```bash
uv tool upgrade wenum
```

### Uninstalling

```bash
uv tool uninstall wenum
```

## Usage

Display the available command-line options:

```bash
wenum --help
```

### Advanced usage

Wenum supports recursive discovery, plugins, automatic response filtering,
custom HTTP headers, file extensions, and structured output.

The original upstream example demonstrates how these features can be combined.

For detailed documentation, plugin descriptions, and additional usage examples,
refer to the [upstream wiki](https://github.com/WebFuzzForge/wenum/wiki).

## Development

Clone the repository and synchronize dependencies:

```bash
git clone https://github.com/0x2bad/wenum.git
cd wenum
uv sync
```

Run Wenum directly from the development environment:

```bash
uv run wenum --help
```

### Testing

Run the cache regression tests:

```bash
uv run python -m unittest discover -s tests -p test_cache.py -v
```

### Building

Build the source distribution and wheel:

```bash
uv build
```

Build artifacts are generated in the `dist/` directory.

## Changes from upstream

This fork introduces the following changes:

- Migration from Poetry to uv and Hatchling.
- Removal of the deprecated `pkg_resources` dependency.
- Replacement of the LinkFinder Git submodule with a pinned Git dependency.
- Request deduplication based on full HTTP request identity.
- Fixed dry-run queue synchronization.
- Improved CLI output displaying request bodies and fuzzing payloads.

## Credits

- [WebFuzzForge/wenum](https://github.com/WebFuzzForge/wenum)
- [xmendez/wfuzz](https://github.com/xmendez/wfuzz)
- [GerbenJavado/LinkFinder](https://github.com/GerbenJavado/LinkFinder)