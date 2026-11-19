# File Triage & Hash Analysis Tool

COMP H2702 Scripting for Cybersecurity, Individual Project, Scenario C
Author: Eric Testa Farrelly B00120087

## Purpose

The purpose of the triage.py application is to analyse a folder of unknown files to quickly discover whether the contents of these files match existing files already known to the user, using SHA-256 hash. It marks each file as known or unknown, finds identical files that have different names, and creates a report file with the results. This is useful for an analyst because in an investigation there can be hundreds of files, and checking by hand can be slow and it is easy to miss identical files.

## What the tool does

- Lists every file in a folder (hidden files and subfolders are skipped)
- Records each file's name, extension, size and last-modified time
- Calculates a SHA-256 hash for each file
- Compares each hash against `hashes_reference.csv` and marks the file KNOWN or UNKNOWN
- Groups files that have identical hashes, even if their names differ
- Prints the results and saves a CSV and a TXT report

## Requirements

- Python 3.10 or later


## Project files

```
file-triage/
├── triage.py              main script
├── hashes_reference.csv   reference list of known SHA-256 hashes
├── samples/               five safe sample files supplied for the project
└── reports/               output reports are saved here
```

## How to run

From inside the `file-triage` folder:

bash
cd file-triage

bash
python3 triage.py


This analyses the `samples` folder by default. To analyse a different folder:

bash
python3 triage.py <folder name>


## Output

- On screen: each file with its status, then any duplicate groups
- `reports/triage_report.csv`: one row per file with all details
- `reports/triage_summary.txt`: a readable summary

## Error handling

- A folder that doesn't exist: the tool prints a clear error and stops
- A file that can't be read: a message is printed and the other files are still processed
- A missing reference CSV: a message is printed and every file is treated as UNKNOWN
- An invalid hash in the reference CSV: that row is skipped with a warning

## Interpreting the results

The tool marks each file as KNOWN or UNKNOWN. A KNOWN result means the file is identical to a file in the reference list, while an UNKNOWN result means the file isn’t identical to any file in the reference list, but this doesn’t mean that the file is malicious or safe. A KNOWN result is only as good as the reference list: here the list holds baseline files, but if it held known malware, a match would mean the file is malicious. A file is marked UNREADABLE if the tool could not open it, so it could not be checked and should be looked at separately.

## Example results

Running the tool on the supplied samples folder: 

sample_a.txt KNOWN
sample_b.txt KNOWN
sample_c.txt UNKNOWN
sample_d.bin KNOWN
sample_e.bin UNKNOWN
Duplicates: ['sample_a.txt', 'sample_b.txt']
CSV report saved to reports/triage_report.csv
Text report saved to reports/triage_summary.txt

These results show the five files matched the reference list and were marked KNOWN, and two were marked UNKNOWN. sample_a.txt and sample_b.txt were classesd as duplicates due to having the same SHA-256 hash but different names. sample_c.txt was the exact same as sample_a.txt but with only one extra full stop, hence why the hashes are different and was marked as UNKNOWN. 