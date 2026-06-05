# modrinth-quickdownload

Downloads mods from Modrinth for a given Minecraft version. No dependencies, just Python.

## Usage

```bash
python modrinth_download.py [options] [mod ...]
```

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--mc-version` | `latest` | Minecraft version to target (e.g. `1.21.1`). `latest` resolves to the current release. |
| `--loader` | `fabric` | Mod loader: `fabric`, `forge`, `neoforge`, or `quilt`. |
| `--file`, `-f` | | Path to a text file with one mod per line. |
| `--out`, `-o` | `./mods` | Folder to save downloaded jars. |

### Input formats

Slugs, project IDs, and full Modrinth URLs all work:

```
https://modrinth.com/mod/sodium
https://modrinth.com/plugin/worldedit
sodium
AANobbMI
```

### Using a file

Put your mod list in `mods.txt`, one per line. Lines starting with `#` are ignored.

```
# Rendering
https://modrinth.com/mod/sodium
https://modrinth.com/mod/iris

# Utilities
https://modrinth.com/mod/fabric-api
https://modrinth.com/mod/cloth-config
```

```bash
python modrinth_download.py --file mods.txt
```

### Examples

```bash
# Latest MC, Fabric (defaults)
python modrinth_download.py --file mods.txt

# Specific MC version
python modrinth_download.py --mc-version 1.21.1 --loader fabric --file mods.txt

# Pass mods directly
python modrinth_download.py sodium lithium iris

# Custom output folder
python modrinth_download.py --out E:\mc\mods https://modrinth.com/mod/sodium lithium
```

## Notes

- Downloads the most recent version matching your MC version and loader.
- Skips files that already exist in the output folder.
- Exits with code `1` if any mod fails.
- No API key needed.
- `mods.txt` and `mods/` are gitignored.
