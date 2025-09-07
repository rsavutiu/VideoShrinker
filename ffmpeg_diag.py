import subprocess
import sys
import os


def run_ffmpeg_diagnostics(ffmpeg_path, video_path):
    """
    Runs the 'ffmpeg -i' command directly to diagnose execution issues.

    Args:
        ffmpeg_path (str): The full path to the ffmpeg executable.
        video_path (str): The full path to the input video file.
    """
    print("--- Running FFmpeg Diagnostics ---")
    print(f"FFmpeg Path: {ffmpeg_path}")
    print(f"Video Path: {video_path}\n")

    # Verify if the ffmpeg executable exists at the provided path
    if not os.path.isfile(ffmpeg_path):
        print("ERROR: FFmpeg executable not found!")
        print("Please check the path and ensure the file exists.")
        return

    # Construct the exact command that moviepy is trying to run
    # The command is the executable, followed by the arguments
    command = [
        ffmpeg_path,
        '-hide_banner',
        '-i',
        video_path
    ]

    print("Executing command:")
    print(" ".join(command))
    print("\n--- Command Output ---")

    try:
        # Use subprocess.run() to execute the command directly.
        # It's more modern and easier to use than Popen for simple cases.
        # We also add a timeout to prevent the script from hanging indefinitely.
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,  # This will raise a CalledProcessError if the command fails
            timeout=30  # Wait for a maximum of 30 seconds
        )

        # Print the standard output and error streams
        print("STDOUT:")
        print(result.stdout)
        print("\nSTDERR:")
        print(result.stderr)

        print("\n--- Diagnostics Complete ---")
        print(
            "The command ran successfully. The issue may be with the video file itself or a different part of the moviepy logic.")

    except subprocess.TimeoutExpired:
        print("\nERROR: The FFmpeg command timed out.")
        print("This could indicate that the process is hanging or the video file is corrupted.")
    except subprocess.CalledProcessError as e:
        print(f"\nERROR: The FFmpeg command failed with a non-zero exit code ({e.returncode}).")
        print("STDOUT:")
        print(e.stdout)
        print("\nSTDERR:")
        print(e.stderr)
        print("\nPossible Causes:")
        print(" - File permissions issue (e.g., 'Permission denied')")
        print(" - Antivirus or security software blocking the executable")
        print(" - A malformed path or a dependency issue with the ffmpeg binary.")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        print("Please check your file paths and system permissions.")


if __name__ == "__main__":
    # Ensure the script is run with the correct number of arguments.
    if len(sys.argv) != 3:
        print("Usage: python diagnose_ffmpeg.py <ffmpeg_path> <video_path>")
        sys.exit(1)

    # The first argument is the path to ffmpeg, the second is the video path
    ffmpeg_exe_path = sys.argv[1]
    video_file_path = sys.argv[2]

    run_ffmpeg_diagnostics(ffmpeg_exe_path, video_file_path)
