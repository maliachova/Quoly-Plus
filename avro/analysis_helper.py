import os
import glob
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'funsi-main'))
import analysis
import comp



def postAnalysisCleanup():
    json_folder = "../analysis/"
    pattern = os.path.join(json_folder, "*.txt")
    files = [f for f in glob.glob(pattern) if os.path.isfile(f)]

    for file in files:
        if not comp.fileCheck(file):
            continue
        try:
            os.remove(file)
            print(f"Deleted {file}")
        except Exception as e:
            print(f"Could not delete {file}: {e}")

def avro_conversion():
    json_folder = "../analysis/json/"
    pattern = os.path.join(json_folder, "*.json")
    files = [f for f in glob.glob(pattern) if os.path.isfile(f)]

    avro_output_dir = os.path.expanduser("~/Thesis-2025/avro/avro-format/")
    os.makedirs(avro_output_dir, exist_ok=True)

    for file in files:
        if not comp.fileCheck(file):
            continue
        analysis.analysisFiltering(file)
        print(f"Converting {file} to Avro format")
        base_name = os.path.basename(file).replace('.json', '')
        avro_output = os.path.join(avro_output_dir, f"{base_name}.avro")

        analysis.json_to_avro(
            json_file=file,
            avro_file=avro_output,
            schema_file="avro/schemas/code_snippet.avsc"
        )
        try:
            os.remove(file)
            print(f"Deleted {file}")
        except Exception as e:
            print(f"Could not delete {file}: {e}")

def main():
    postAnalysisCleanup()
    avro_conversion()

if __name__ == "__main__":
    main()
