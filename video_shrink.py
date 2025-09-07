import os
import sys
import subprocess
from moviepy import VideoFileClip
import concurrent.futures
import threading
from tqdm import tqdm


def run_command(command):
    """Runs a shell command and returns the output."""
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True, shell=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error running command: {e.stderr}"


# A lock to ensure that print statements from different threads don't overlap.
# This makes the output much cleaner and easier to read.
print_lock = threading.Lock()

# A semaphore to limit the number of concurrent threads to 4.
# This acts as an "atomic lock" for the main loop.
MAX_WORKERS = 4
semaphore = threading.Semaphore(MAX_WORKERS)


def compress_video(video_path, output_path):
    """
    Compresses a single video file.

    This function will release a semaphore slot upon completion.

    Args:
        video_path (str): The full path to the input video file.
        output_path (str): The full path where the compressed video will be saved.
    """
    try:
        # Create a VideoFileClip object
        clip = VideoFileClip(video_path)

        # Get the original file size
        original_size_mb = os.path.getsize(video_path) / (1024 * 1024)

        # Set the desired bitrate for compression. You can adjust this value.
        bitrate = "1500k"

        # Write the video to the output path with the new bitrate
        # This will trigger FFmpeg to compress the video.
        clip.write_videofile(output_path, bitrate=bitrate, logger=None)

        # Get the compressed file size
        compressed_size_mb = os.path.getsize(output_path) / (1024 * 1024)

        # Use the lock to ensure print statements are not interleaved
        with print_lock:
            print(f"Compressed '{os.path.basename(video_path)}':")
            print(f"  Original size: {original_size_mb:.2f} MB")
            print(f"  Compressed size: {compressed_size_mb:.2f} MB")
            print(f"  Saved to: {output_path}\n")

    except Exception as e:
        with print_lock:
            print(f"Error processing video '{video_path}': {e}\n")
    finally:
        # Release a slot in the semaphore so the main loop can continue
        # with the next task.
        semaphore.release()


def process_folder(folder_path):
    """
    Processes all video files in a given folder using a semaphore
    to limit concurrent threads.

    Args:
        folder_path (str): The path to the folder containing videos.
    """
    if not os.path.isdir(folder_path):
        print(f"Error: The specified path '{folder_path}' is not a valid directory.")
        return

    # Create an output directory for compressed videos
    output_folder = os.path.join(folder_path, "compressed_videos")
    os.makedirs(output_folder, exist_ok=True)

    print(f"Scanning folder: {folder_path}\n")

    # Get a list of all files in the folder
    files = os.listdir(folder_path)

    # Filter for common video file extensions
    video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.webm']
    video_files = [f for f in files if os.path.splitext(f)[1].lower() in video_extensions]

    if not video_files:
        print("No video files found in the specified folder.")
        return

    # Use ThreadPoolExecutor to run compression tasks concurrently.
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = []
        for video_file in tqdm(video_files, desc="Queuing Tasks"):
            # Acquire a semaphore slot before submitting the task.
            # This line will block if the number of active threads is at the limit.
            semaphore.acquire()
            video_path = os.path.join(folder_path, video_file)
            output_path = os.path.join(output_folder, f"compressed_{video_file}")
            # Submit the compression task to the thread pool
            future = executor.submit(compress_video, video_path, output_path)
            futures.append(future)

        # Wait for all futures to complete
        for future in tqdm(concurrent.futures.as_completed(futures), total=len(futures), desc="Processing Videos"):
            try:
                future.result()
            except Exception as exc:
                print(f'A task generated an exception: {exc}')


if __name__ == "__main__":
    # Print the Python executable being used
    print("1. Python executable:")
    print(f"   {sys.executable}\n")

    # Print the Python version
    print("2. Python version:")
    print(f"   {sys.version.split(' ')[0]}\n")

    # Print the directory where pip-installed packages are located
    print("3. Site-packages directory:")
    print(f"   {sys.path[-2]}\n")

    # List all installed packages in the current environment
    print("4. Installed packages:")
    installed_packages = run_command("pip list")
    print(installed_packages)

    if len(sys.argv) < 2:
        print("Usage: python compress_videos.py <folder_path>")
        sys.exit(1)

    folder_path = sys.argv[1]
    process_folder(folder_path)
