import os
import sys

from video_shrink import compress_video


def compare_folders(folder1_path, folder2_path):
    """
    Compares the files in two directories and prints the differences.

    Args:
        folder1_path (str): The path to the first directory.
        folder2_path (str): The path to the second directory.
    """
    # Validate that both paths are valid directories
    if not os.path.isdir(folder1_path):
        print(f"Error: Folder 1 path is not a valid directory: {folder1_path}")
        return
    if not os.path.isdir(folder2_path):
        print(f"Error: Folder 2 path is not a valid directory: {folder2_path}")
        return

    print(f"Comparing files in '{os.path.basename(folder1_path)}' and '{os.path.basename(folder2_path)}'...")

    # Get a set of filenames from each directory for efficient comparison
    files_in_folder1 = set(os.listdir(folder1_path))
    files_in_folder2 = set(os.listdir(folder2_path))

    # Find the unique files in each folder
    unique_to_folder1 = files_in_folder1 - files_in_folder2
    unique_to_folder2 = files_in_folder2 - files_in_folder1

    # Check for identical files (for informational purposes)
    common_files = files_in_folder1 & files_in_folder2

    print("\n--- Summary of Comparison ---")
    print(f"Total files in '{os.path.basename(folder1_path)}': {len(files_in_folder1)}")
    print(f"Total files in '{os.path.basename(folder2_path)}': {len(files_in_folder2)}")
    print(f"Total common files: {len(common_files)}\n")

    # Print the differences
    if unique_to_folder1:
        print(f"Files found ONLY in '{os.path.basename(folder1_path)}':")
        for filename in sorted(unique_to_folder1):
            print(f"  - {filename}")
    else:
        print(f"No files found exclusively in '{os.path.basename(folder1_path)}'.")

    print()

    if unique_to_folder2:
        print(f"Files found ONLY in '{os.path.basename(folder2_path)}':")
        for filename in sorted(unique_to_folder2):
            print(f"  - {filename}")
    else:
        print(f"No files found exclusively in '{os.path.basename(folder2_path)}'.")

    print("\nComparison complete.")
    return unique_to_folder1, unique_to_folder2


if __name__ == "__main__":
    # Check if the correct number of command-line arguments are provided
    if len(sys.argv) != 3:
        print("Usage: python compare_folders.py <folder1_path> <folder2_path>")
        sys.exit(1)

    # The first two arguments are the directory paths
    folder_a = sys.argv[1]
    folder_b = sys.argv[2]

    _, unique_to_uncompressed = compare_folders(folder_a, folder_b)

    for filename in unique_to_uncompressed:
        file = os.path.join(folder_b, filename)
        if not os.path.exists(file):
            print(f"Comparison failed for '{os.path.basename(folder_a)}': {filename}")
        else:
            compress_video(file, os.path.join(folder_a, filename))

