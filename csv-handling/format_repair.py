import csv
import time
import random
import re
import os
import glob

def clean_code(code_text):
    if not code_text:
        return ""

    cleaned = re.sub(r'\s+', ' ', code_text.strip())
    cleaned = cleaned.replace('\n', ' ').replace('\r', '')
    return cleaned

def generate_mongo_style_id():

    timestamp = hex(int(time.time()))[2:].zfill(8)
    machine = ''.join([hex(random.randint(0, 15))[2:] for _ in range(6)])
    process = ''.join([hex(random.randint(0, 15))[2:] for _ in range(4)])
    counter = ''.join([hex(random.randint(0, 15))[2:] for _ in range(6)])

    return timestamp + machine + process + counter

def process_csv(input_file, output_file):
    limit = 10000
    try:
        csv.field_size_limit(1000000)
        with open(input_file, 'r', encoding='utf-8') as infile:
            csv_reader = csv.reader(infile)
            # headers = next(csv_reader)
            rows = list(csv_reader)
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as outfile:
            for row in rows[:limit]:
                mongo_id = generate_mongo_style_id()
                code = clean_code(row[1]) if len(row) > 1 else ""
                outfile.write(f"{mongo_id}\t{code}\n")
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found")
    except Exception as e:
        print(f"Error processing file: {str(e)}")

def process_folder(input_folder, output_folder):
    pattern = os.path.join(input_folder, "*.csv")
    files = glob.glob(pattern)
    print(f"Found {len(files)} CSV files in {input_folder}")
    for input_file in files:
        base_name = os.path.basename(input_file).replace('.csv', '_formatted.txt')
        output_file = os.path.join(output_folder, base_name)
        if os.path.exists(output_file):
            print(f"Skipping {input_file}, output already exists.")
            os.remove(input_file)
            continue
        print(f"Processing {input_file} -> {output_file}")
        process_csv(input_file, output_file)
        try:
            os.remove(input_file)
            print(f"Deleted input file: {input_file}")
        except Exception as e:
            print(f"Could not delete {input_file}: {e}")

def main():
    input_folder = "../csv_files"
    output_folder = "../csv_formatted"
    process_folder(input_folder, output_folder)


if __name__ == "__main__":
    main()
