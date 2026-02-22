# FileVault OCR Hunter

A macOS CLI tool that scans recovered files for FileVault 2 recovery keys. Built for the scenario where you've used data recovery software (like Data Rescue) on an encrypted drive and need to find your recovery key among thousands of recovered files.

## How It Works

The tool has two scanning modes that work together:

**OCR Scanning** — Uses Apple's Vision framework to read text from every recovered image file, then searches for the FileVault 2 recovery key pattern (`XXXX-XXXX-XXXX-XXXX-XXXX-XXXX`). This catches the case where you took a screenshot of your recovery key.

**File Scanning** — Searches non-image files (text files, plists, keychains) for recovery key patterns, and flags files with suggestive names like "recovery", "filevault", or "screenshot".

### Key Features

- **Apple Vision OCR** with optional Tesseract fallback
- **Parallel processing** via multiprocessing for scanning thousands of files
- **Magic byte detection** identifies images even when file extensions are wrong or missing (common with data recovery)
- **Relaxed pattern matching** handles OCR errors (misread characters, missing hyphens)
- **Resume support** via SQLite progress tracking — interrupt and continue without re-scanning
- **Plist and keychain detection** for CoreStorage metadata that may reference encryption keys

## Requirements

- macOS (required for Apple Vision framework)
- Python 3.10+

## Installation

```bash
git clone https://github.com/yourusername/file-vault-ocr-hunter.git
cd file-vault-ocr-hunter
pip install -e .
```

This installs the required dependencies automatically:
- `pyobjc-framework-Vision` and `pyobjc-framework-Quartz` (Apple Vision OCR)
- `Pillow` (image handling)
- `tqdm` (progress bars)

### Optional: Tesseract Fallback

If you want Tesseract as a fallback OCR engine:

```bash
brew install tesseract
pip install -e ".[tesseract]"
```

## Usage

### Basic Scan

Scan a directory of recovered files with both OCR and file scanning:

```bash
fv-hunter /path/to/recovered/files
```

### Recommended: Relaxed Matching

OCR can misread characters (0/O, 1/I, 5/S, etc.) or miss hyphens. Use `--relaxed` to catch near-matches:

```bash
fv-hunter /path/to/recovered/files --relaxed
```

### Dry Run

See what files would be scanned without actually running OCR:

```bash
fv-hunter /path/to/recovered/files --dry-run
```

### OCR Only or File Scan Only

```bash
# Only scan images with OCR (skip plist/text/keychain scanning)
fv-hunter /path/to/recovered/files --mode ocr

# Only scan non-image files (skip OCR)
fv-hunter /path/to/recovered/files --mode files
```

### Control Parallelism

By default, the tool uses half your CPU cores. Adjust with `-w`:

```bash
fv-hunter /path/to/recovered/files -w 4
```

### Resume an Interrupted Scan

If scanning thousands of files and the process is interrupted, resume where you left off:

```bash
fv-hunter /path/to/recovered/files --resume
```

### Custom Output Location

```bash
fv-hunter /path/to/recovered/files -o /path/to/results.json
```

### Verbose Output

```bash
# Show keyword hits
fv-hunter /path/to/recovered/files -v

# Show errors for unreadable files
fv-hunter /path/to/recovered/files -vv
```

## All Options

```
usage: fv-hunter [-h] [--output OUTPUT] [--mode {ocr,files,both}]
                 [--workers WORKERS] [--resume] [--verbose]
                 [--ocr-engine {vision,tesseract,auto}] [--relaxed]
                 [--dry-run] [--extensions EXTENSIONS]
                 scan_dir

positional arguments:
  scan_dir              Path to the directory containing recovered files

options:
  -h, --help            show this help message and exit
  --output, -o          Output JSON file path (default: results/scan_results.json)
  --mode                Scan mode: ocr, files, or both (default: both)
  --workers, -w         Number of parallel workers (default: CPU count / 2)
  --resume              Resume from a previous interrupted scan
  --verbose, -v         Increase verbosity (repeatable: -v, -vv, -vvv)
  --ocr-engine          OCR engine: vision, tesseract, or auto (default: auto)
  --relaxed             Use relaxed pattern matching (tolerates OCR errors)
  --dry-run             Discover files only, do not perform OCR
  --extensions          Comma-separated image extensions to scan (e.g., jpg,png,tiff)
```

## Output

The tool produces:

1. **Real-time console output** — Matches are printed immediately as they're found
2. **JSON results file** — Full details including OCR text, matched patterns, confidence levels, and file scan findings

### Example Console Output

```
Scanning: /Volumes/Recovery/DataRescue
Mode: both
OCR engine: vision
Workers: 8
Relaxed matching: True

Discovering image files...
Found 4,283 image files.
Using OCR engine: vision

============================================================
*** RECOVERY KEY FOUND ***
  File: /Volumes/Recovery/DataRescue/Found Files/Screenshots/IMG_0042.png
  Keys: ['AB12-CD34-EF56-GH78-IJ90-KL12']
  Confidence: 0.98
============================================================

OCR scanning: 100%|██████████| 4283/4283 [12:34<00:00, 5.67img/s]

============================================================
SCAN SUMMARY
============================================================
  Images discovered:  4,283
  Images scanned:     4,283
  Images with text:   847
  OCR errors:         12
  Duration:           754.2s

  *** RECOVERY KEY MATCHES: 1 ***
    - /Volumes/Recovery/.../IMG_0042.png
      Key: AB12-CD34-EF56-GH78-IJ90-KL12 (high)
============================================================
```

## What It Scans

### Image Files (OCR)
jpg, jpeg, png, bmp, tiff, tif, gif, heic, heif, webp, icns, ico, psd, pcx, tga, sgi, rgb

Files without extensions or with generic extensions (`.data`, `.bin`, `.raw`) are identified by their file headers (magic bytes).

### Non-Image Files
- **Plist files** — Searched for CoreStorage/FileVault metadata and key patterns
- **Keychain files** — Detected and reported (manual inspection suggested via `security` command)
- **Text files** — txt, rtf, md, csv, log, and others searched for key patterns
- **Filenames** — All files checked for names containing: recovery, filevault, key, encrypt, vault, screenshot, password, etc.

## Background

FileVault 2 (introduced in macOS Lion, 2011) uses full-disk encryption. During setup, macOS displays a recovery key in the format `XXXX-XXXX-XXXX-XXXX-XXXX-XXXX` (6 groups of 4 alphanumeric characters). If you took a screenshot of this key and later had a drive failure, this tool can find that screenshot among thousands of recovered files.

## License

MIT
