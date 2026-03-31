import os
import time
import glob
import re
from nlp import calculate_similarity_percentage

# Suppress all TensorFlow warnings and errors
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Hide INFO, WARNING, ERROR messages
os.environ['CUDA_VISIBLE_DEVICES'] = ''  # Disable CUDA entirely
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Disable oneDNN optimizations
os.environ['XLA_FLAGS'] = '--xla_hlo_profile=false'  # Disable XLA profiling

def loadTags(filenames):
    if isinstance(filenames, str):
        filenames = [filenames]
    data = {}
    for filename in filenames:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split('\t')
                if len(parts) < 2:
                    continue
                snippet_id = parts[0].strip()
                tags_str = parts[1].strip()
                if tags_str.startswith('[') and tags_str.endswith(']'):
                    tags_str = tags_str[1:-1]
                tags = [t.strip() for t in tags_str.split(',') if t.strip()]
                code = parts[2] if len(parts) > 2 else ""
                cluster_idx = parts[3] if len(parts) > 3 else None
                data[snippet_id] = {
                    "tags": tags,
                    "code": code,
                    "cluster_id": cluster_idx
                }
    return data
def loadCSV(filename):
    data = {}
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split('\t')
            snippet_id = parts[0].strip()
            code = parts[1]
            data[snippet_id] = code
    return data

def calculate_similarity_matrix(tags_dict, ids_override=None):
    """Sequential fallback version"""
    ids = list(tags_dict.keys()) if ids_override is None else ids_override

    print(f"Calculating similarity matrix for {len(ids)} items sequentially...")
    print(f"Total comparisons needed: {len(ids)*(len(ids)+1)//2:,} (upper triangle only)")

    # Setup output file
    out_file = "sim_matrix_test2.txt"
    total_sim_time = 0
    start_time = time.time()

    with open(out_file, "w", buffering=1) as out:
        # Write header
        out.write("\t" + "\t".join(ids) + "\n")

        # Process each row
        for i, id_i in enumerate(ids):
            tags_i = tags_dict[id_i]["tags"]
            row = ["0.00"] * len(ids)

            # Only compute from diagonal onwards (j >= i)
            for j in range(i, len(ids)):
                id_j = ids[j]
                if i == j:
                    row[j] = "100.00"
                else:
                    sim_start = time.perf_counter()
                    sim = calculate_similarity_percentage(tags_i, tags_dict[id_j]["tags"]) * 100
                    total_sim_time += time.perf_counter() - sim_start
                    row[j] = f"{sim:.2f}"

            out.write(id_i + "\t" + "\t".join(row) + "\n")

            # Progress reporting
            if (i+1) % 10 == 0 or (i+1) == len(ids):
                elapsed = time.time() - start_time
                avg_sim_time = total_sim_time / ((i+1) * (len(ids) - i/2))  # rough estimate
                print(f"[{i+1}/{len(ids)} rows written] {elapsed:.1f}s elapsed | Avg sim: {avg_sim_time*1000:.2f}ms", flush=True)

    total_time = time.time() - start_time
    print(f"Sequential matrix calculation complete! Total time: {total_time:.1f}s")

def fileCheck(filename):
    try:
        if not os.path.exists(filename):
            print(f"Warning: File {filename} does not exist.")
            return False
        elif os.path.getsize(filename) == 0:
            print(f"Warning: File {filename} is empty.")
            return False
        else:
            return True
    except Exception as e:
        print(f"Error checking file {filename}: {e}")
        return False

def duplicateCheck(filename):
    data = loadCSV(filename)
    code_set = set()
    duplicates = 0

    unique_codes = []
    for snippet_id, content in data.items():
        code = content.strip()
        if code and code in code_set:
            duplicates += 1
        else:
            code_set.add(code)
            unique_codes.append((snippet_id, content))

    print(f"Found {duplicates} duplicates out of {len(data)} snippets")

    if duplicates > 0:
        with open(filename, 'w', encoding='utf-8') as f:
            for snippet_id, content in unique_codes:
                f.write(f"{snippet_id}\t{content}\n")
    return duplicates == 0

def turnToMethod(filename, output):
    data = loadCSV(filename)
    print(f"Processing {len(data)} snippets...")

    class_content = "class AnalysisClass {\n"

    for snippet_id, code in data.items():
        method_name = f"method_{snippet_id.replace('-', '_')}"
        class_content += f"    public void {method_name}() {{\n        {code.strip()}\n    }}\n\n"

    class_content += "}"

    with open(output, 'w', encoding='utf-8') as out:
        out.write(f"combined_analysis\t{class_content}\n")

def method():
    folder = "../csv_formatted/"
    pattern = os.path.join(folder, "BlocksOfCode_*_formatted.txt")
    for file in glob.glob(pattern):
        match = re.search(r'BlocksOfCode_(.*?)_formatted\.txt', os.path.basename(file))
        if not match:
            continue
        repo = match.group(1)
        filename = f"{repo}_methods.txt"
        data = loadCSV(file)
        if not data:
            print(f"Empty {file}, skipping...")
            continue
        output_path = f"../analysis/{filename}"
        turnToMethod(file, output_path)

def main():
    folder = "../csv_formatted/"
    pattern = os.path.join(folder, "BlocksOfCode_*_formatted.txt")
    files = glob.glob(pattern)
    for filepath in files:
        if not fileCheck(filepath):
            continue
        print(f"Checking duplicates in {filepath}...")
        duplicateCheck(filepath)
    method()

if __name__ == "__main__":
    main()
