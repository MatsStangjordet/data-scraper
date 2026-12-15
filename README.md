# Data scraper

`data-scraper.py` turns mainframe test-data exports into Excel lookup workbooks for each bank. It merges category files by `Kundenummer`, marks category membership with `J` or `N`, and adds an `OBS Matrix` when the corresponding OBS data is available. The BM workbook also includes agreement IDs and user types from PAC when matching records are available.

## Setup

From the repository directory, use Python 3.11 or later and install the pinned dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Prepare the inputs

1. Obtain the mainframe export from `/srv/ebs/sftp/pwhq1ftp/receive/ITM` on `10.252.6.94` and extract the files directly into a local directory such as `ITM/`. The scraper scans that directory without recursing. Filenames must contain `.B` followed by the four-digit bank ID and a dot, for example `.B4702.`. The CSV files use semicolons and Latin-1 encoding.

   | Data | File suffix |
   | --- | --- |
   | PM categories | `.CSV` |
   | BM categories | `.CSV.BM` |
   | PM OBS matrix | `.OBS.CSV` |
   | BM OBS matrix | `.OBS.CSV.BM` |

2. Use an existing PAC workbook (`.xlsx` or `.xlsm`) or generate one with the extractor if you have access to the configured Oracle database. The extractor writes `pac_data.xlsx` in the current directory. A positive integer limits the number of rows. Omit it to export all matching rows.

   ```bash
   python cbs-data-extract.py
   # Export up to 10 rows for a quick check
   python cbs-data-extract.py 10
   ```

   The scraper reads the first sheet and expects `BANK_ID`, `FORETAKSNR`, `AVTALE_ID`, `PERSONNR`, and `BRUKERTYPE`. It matches `FORETAKSNR` (padded to 11 digits) to `Kundenummer` within the same bank.

## Run the scraper

```bash
python data-scraper.py --base-dir ITM --pac-file pac_data.xlsx
```

| Option | Effect |
| --- | --- |
| `-b`, `--base-dir` | Directory containing the extracted mainframe files. Required. |
| `-p`, `--pac-file` | Path to the PAC workbook. Required even when BM processing is skipped. |
| `--only-bank 4702` | Process just bank `4702` and continue if banks have different sets of input files. |
| `--skip-pm` | Skip PM workbooks. |
| `--skip-bm` | Skip BM workbooks. |
| `-v`, `--verbose` | Show more processing details in the terminal. |
| `-h`, `--help` | Show command-line help. |

A run without `--only-bank` checks that all banks have the same set of filename suffixes after `.B<bank_id>.` before processing.

## Find the results

The scraper writes its workbooks and log next to `data-scraper.py`.

| Path | Contents |
| --- | --- |
| `Out_Exel_Exports_<YYYYMMDD>/<bank_id>_<YYYYMMDD>.xlsx` | PM workbook |
| `Out_Exel_Exports_<YYYYMMDD>/<bank_id>_BM_<YYYYMMDD>.xlsx` | BM workbook |
| `script_<YYYYMMDD>.log` | Processing log and final summary |

Check the terminal summary and log for skipped files and processing errors. The scraper can continue after a PM or BM failure, so check that each expected workbook was created. Rerunning on the same day overwrites workbooks with the same names and appends to the existing log.
