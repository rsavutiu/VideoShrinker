import os
import sys


def rename_files_in_folder(directory_path, prefix="compressed_"):
    """
    Renames all files in a given directory by removing a specified prefix.

    Args:
        directory_path (str): The path to the directory containing the files.
        prefix (str): The prefix to remove from the filenames. Defaults to "compressed_".
    """
    # Check if the provided path is a valid directory
    if not os.path.isdir(directory_path):
        print(f"Error: The provided path is not a valid directory: {directory_path}")
        return

    print(f"Scanning directory: {directory_path}\n")

    # Iterate through all files and directories in the given path
    for filename in os.listdir(directory_path):
        # Construct the full path to the file
        old_filepath = os.path.join(directory_path, filename)

        # Check if it's a file (and not a subdirectory) and if its name starts with the prefix
        if os.path.isfile(old_filepath) and filename.startswith(prefix):
            # Create the new filename by removing the prefix
            new_filename = filename[len(prefix):]
            new_filepath = os.path.join(directory_path, new_filename)

            try:
                # Rename the file
                os.rename(old_filepath, new_filepath)
                print(f"Renamed: '{filename}' -> '{new_filename}'")
            except OSError as e:
                print(f"Error renaming file '{filename}': {e}")

    print("\nRenaming process complete.")


if __name__ == "__main__":
    # Check for command-line arguments
    if len(sys.argv) < 2:
        print("Usage: python rename_files.py <directory_path>")
        sys.exit(1)

    # The first argument (index 1) is the directory path
    folder_to_clean = sys.argv[1]
    rename_files_in_folder(folder_to_clean)
