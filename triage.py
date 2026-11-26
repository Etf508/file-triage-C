# triage.py
# COMP H2702 Project - Scenario C: File Triage & Hash Analysis
# Author: Eric Testa Farrelly B001200087
# Lists the files in a folder, records their details and
# calculates a SHA-256 hash for each one.


import sys
import csv
import hashlib
from pathlib import Path
from datetime import datetime


def calculate_sha256(file_path):                                    # Calculate the SHA256 hash of a file
    sha256 = hashlib.sha256()

    try:
        with open(file_path, "rb") as f:                            # Read the file in binary mode
            chunk = f.read(4096)                                    # Read 4096 bytes at a time so big files don't fill memory

            while chunk:                                            # Keep going until there is nothing left to read
                sha256.update(chunk)
                chunk = f.read(4096)

    except OSError as error:                                        # File missing or cannot be read
        print(f"Error reading file {file_path}: {error}")
        return None

    return sha256.hexdigest()                                       # Return hash value


def collect_file_info(folder):                                      # Collects file information from a folder
    file_info_list = []

    for file_path in sorted(Path(folder).iterdir()):                # Iterate through files in the folder
        if file_path.is_dir():                                      # Skip folders
            continue
        if file_path.name.startswith("."):                          # Skip hidden files   
            continue

        stats = file_path.stat()                                    # Get the file's size and modified time
        modified_time = datetime.fromtimestamp(stats.st_mtime)

        file_info = {                                               # Create a dictionary to store file information
            "file_name": file_path.name,
            "extension": file_path.suffix,
            "file_size": stats.st_size,
            "last_modified": modified_time.strftime("%Y-%m-%d %H:%M:%S"),
            "sha256": calculate_sha256(file_path),
        }
        file_info_list.append(file_info)                           # Append the file information to the list

    return file_info_list




def load_reference_hashes(csv_path):                                # Load reference hashes from CSV file
    reference = {}

    try:
        with open(csv_path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if len(row["sha256"]) == 64:                       # Check if the SHA256 hash is valid (64 characters long)
                    reference[row["sha256"]] = row["label"]
                else:
                    print(f"Warning: invalid hash skipped: {row['sha256']}")

    except OSError as error:                                       # Reference CSV missing or cannot be read
        print(f"Could not read reference file {csv_path}: {error}")

    return reference




def classify_files(file_info_list, reference):                      # Mark each file as KNOWN, UNKNOWN or UNREADABLE
    for file_info in file_info_list:
        file_hash = file_info["sha256"]

        if file_hash is None:                                       # File could not be hashed
            file_info["status"] = "UNREADABLE"
            file_info["label"] = ""
        elif file_hash in reference:                                # Hash matches the reference list
            file_info["status"] = "KNOWN"
            file_info["label"] = reference[file_hash]
        else:
            file_info["status"] = "UNKNOWN"
            file_info["label"] = ""

    return file_info_list


def find_duplicates(file_info_list):                                # Group files that have the same SHA-256 hash
    hash_groups = {}

    for file_info in file_info_list:
        file_hash = file_info["sha256"]
        if file_hash is not None:                                  # Skip files that could not be hashed
            if file_hash not in hash_groups:
                hash_groups[file_hash] = []                        # First time seeing this hash
            hash_groups[file_hash].append(file_info["file_name"])

    duplicates = {}
    for file_hash, names in hash_groups.items():
        if len(names) > 1:                                         # More than one file has this hash
            duplicates[file_hash] = names

    return duplicates 


def save_csv_report(files, output_path):                           # Save one row per file to a CSV report
    columns = ["file_name", "extension", "file_size", "last_modified", "sha256", "status", "label"]

    try:
        with open(output_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(files)
        print(f"CSV report saved to {output_path}")
    except OSError as error:                                       # Folder missing or file cannot be written
        print(f"Could not write CSV report {output_path}: {error}")


def save_txt_report(files, duplicates, output_path):               # Save a readable summary for an analyst
    try:
        with open(output_path, "w") as f:
            f.write("FILE TRIAGE REPORT\n\n")

            for file_info in files:
                f.write(f"{file_info['file_name']} - {file_info['status']} - {file_info['sha256']}\n")

            f.write("\nDuplicate files:\n")
            for file_hash, names in duplicates.items():
                f.write(f"{names} - {file_hash}\n")

        print(f"Text report saved to {output_path}")
    except OSError as error:                                       # Folder missing or file cannot be written
        print(f"Could not write text report {output_path}: {error}")



def main():                                                        # Run the full triage workflow
    folder = "samples"                                             # Default folder
    if len(sys.argv) > 1:                                          # Use the folder given on the command line
        folder = sys.argv[1]

    if not Path(folder).is_dir():                                  # Stop if the folder doesn't exist
        print(f"Error: folder '{folder}' does not exist.")
        return

    files = collect_file_info(folder)                              # Collect details and hashes 
    reference = load_reference_hashes("hashes_reference.csv")
    classify_files(files, reference)
    duplicates = find_duplicates(files)

    for file_info in files:
        print(file_info["file_name"], file_info["status"])

    for names in duplicates.values():
        print("Duplicates:", names)

    save_csv_report(files, "reports/triage_report.csv")            # Save results to the reports folder
    save_txt_report(files, duplicates, "reports/triage_summary.txt")

if __name__ == "__main__":
    main()                                                         # Only run main() when the script is run directly