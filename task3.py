import os
from pathlib import Path
import time
import threading
from concurrent.futures import ThreadPoolExecutor
import random
import string


def create_test_files(directory, num_files=50, extensions=['.txt', '.log', '.csv', '.pdf']):
    Path(directory).mkdir(exist_ok=True)

    created_files = []

    # Create files in root directory
    for i in range(num_files // 2):
        ext = random.choice(extensions)
        filename = Path(directory) / f"file_{i}{ext}"
        with open(filename, 'w') as f:
            f.write(f"Test content for {filename}")
        created_files.append(str(filename))

    # Create subdirectories and files
    for i in range(3):
        subdir = Path(directory) / f"subdir_{i}"
        subdir.mkdir(exist_ok=True)

        for j in range(num_files // 6):
            ext = random.choice(extensions)
            filename = subdir / f"subfile_{i}_{j}{ext}"
            with open(filename, 'w') as f:
                f.write(f"Test content for {filename}")
            created_files.append(str(filename))

    return created_files


def find_files_sequential(directory, extension):
    result = []
    extension = extension.lower()

    try:
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.lower().endswith(extension):
                    full_path = Path(root) / file
                    result.append(str(full_path))
    except Exception as e:
        print(f"Error accessing directory {directory}: {e}")

    return result


def find_files_multithreaded(directory, extension, max_workers=4):
    extension = extension.lower()
    results = []

    def process_directory(dir_path):
        local_results = []
        try:
            for root, dirs, files in os.walk(dir_path):
                for file in files:
                    if file.lower().endswith(extension):
                        full_path = Path(root) / file
                        local_results.append(str(full_path))
        except Exception as e:
            print(f"Error processing {dir_path}: {e}")
        return local_results

    try:

        all_dirs = [directory]
        for root, dirs, files in os.walk(directory):
            for dir_name in dirs:
                all_dirs.append(os.path.join(root, dir_name))


        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(process_directory, dir_path) for dir_path in all_dirs]


            for future in futures:
                results.extend(future.result())

    except Exception as e:
        print(f"Error in multi-threaded search: {e}")

    return results


def compare_search_methods(directory, extension):


    print(f"Searching for '{extension}' files in '{directory}'...")
    print("=" * 60)


    print("Starting sequential search...")
    start_time = time.time()
    seq_results = find_files_sequential(directory, extension)
    seq_time = time.time() - start_time
    print(f"Sequential found {len(seq_results)} files in {seq_time:.4f} seconds")


    print("Starting multi-threaded search...")
    start_time = time.time()
    mt_results = find_files_multithreaded(directory, extension, max_workers=4)
    mt_time = time.time() - start_time
    print(f"Multi-threaded found {len(mt_results)} files in {mt_time:.4f} seconds")


    seq_set = set(seq_results)
    mt_set = set(mt_results)

    print("=" * 60)
    print("RESULTS COMPARISON:")
    print(f"Sequential time:     {seq_time:.4f} seconds")
    print(f"Multi-threaded time: {mt_time:.4f} seconds")
    print(f"Speed improvement:   {seq_time / mt_time:.2f}x")
    print(f"Files found by both: {len(seq_set & mt_set)}")
    print(f"Unique to sequential: {len(seq_set - mt_set)}")
    print(f"Unique to multi-threaded: {len(mt_set - seq_set)}")

    if mt_time < seq_time:
        print("Multi-threading is MORE efficient!")
    else:
        print("Sequential approach is MORE efficient!")


    if seq_results:
        print(f"\nFirst 5 files found:")
        for i, file_path in enumerate(seq_results[:5]):
            print(f"  {i + 1}. {file_path}")


def main():

    test_dir = "test_search_directory"
    extension = ".txt"

    print("Creating test files...")
    created_files = create_test_files(test_dir, num_files=100)
    print(f"Created {len(created_files)} test files")


    compare_search_methods(test_dir, extension)


    print(f"\nCleaning up test directory '{test_dir}'...")
    import shutil
    if Path(test_dir).exists():
        shutil.rmtree(test_dir)


if __name__ == "__main__":
    main()