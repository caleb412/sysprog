import threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import random
import string
import os
import time


def convert_file_sequential(source_file, output_dir):
    """Convert single file from Windows-1251 to UTF-8 (sequential)"""
    try:
        with open(source_file, 'r', encoding='windows-1251') as f:
            content = f.read()

        output_file = Path(output_dir) / f"utf8_{Path(source_file).name}"


        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)

        return True
    except Exception as e:
        print(f"Error converting {source_file}: {e}")
        return False


def convert_files_sequential(file_list, output_dir):
    successful = 0
    start_time = time.time()

    for file_path in file_list:
        if convert_file_sequential(file_path, output_dir):
            successful += 1

    end_time = time.time()
    return successful, end_time - start_time


def convert_file_worker(args):
    source_file, output_dir = args
    return convert_file_sequential(source_file, output_dir)


def convert_files_multithreaded(file_list, output_dir, max_workers=4):
    successful = 0
    start_time = time.time()


    tasks = [(file_path, output_dir) for file_path in file_list]

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = executor.map(convert_file_worker, tasks)


        successful = sum(1 for result in results if result)

    end_time = time.time()
    return successful, end_time - start_time


def create_test_files(num_files=10, file_size_kb=10, input_dir="input_files"):

    Path(input_dir).mkdir(exist_ok=True)


    sample_text = """
    Это пример текста на русском языке для тестирования конвертации кодировок.
    Разнообразный и богатый опыт сложившаяся структура организации представляет 
    собой интересный эксперимент проверки соответствующих условий активизации.
    """

    files_created = []
    for i in range(num_files):
        filename = Path(input_dir) / f"file_{i + 1}.txt"


        random_content = ''.join(random.choices(string.ascii_letters + string.digits, k=file_size_kb * 100))
        content = sample_text * (file_size_kb // 2) + random_content


        with open(filename, 'w', encoding='windows-1251') as f:
            f.write(content)

        files_created.append(filename)

    return files_created


def compare_approaches(file_list, output_dir_seq="output_sequential", output_dir_mt="output_multithreaded"):


    Path(output_dir_seq).mkdir(exist_ok=True)
    Path(output_dir_mt).mkdir(exist_ok=True)

    print(f"Converting {len(file_list)} files...")
    print("=" * 50)


    print("Starting sequential conversion...")
    seq_successful, seq_time = convert_files_sequential(file_list, output_dir_seq)
    print(f"Sequential: {seq_successful}/{len(file_list)} files converted in {seq_time:.2f} seconds")


    print("Starting multi-threaded conversion...")
    mt_successful, mt_time = convert_files_multithreaded(file_list, output_dir_mt, max_workers=4)
    print(f"Multi-threaded: {mt_successful}/{len(file_list)} files converted in {mt_time:.2f} seconds")

    print("=" * 50)
    print("RESULTS COMPARISON:")
    print(f"Sequential time:     {seq_time:.2f} seconds")
    print(f"Multi-threaded time: {mt_time:.2f} seconds")
    print(f"Speed improvement:   {seq_time / mt_time:.2f}x faster")
    print(f"Time saved:          {seq_time - mt_time:.2f} seconds")

    if mt_time < seq_time:
        print("Multi-threading is MORE efficient for this task!")
    else:
        print("Sequential approach is MORE efficient for this task!")


def main():

    print("Creating test files...")
    test_files = create_test_files(num_files=20, file_size_kb=100)

    compare_approaches(test_files)


if __name__ == "__main__":
    main()