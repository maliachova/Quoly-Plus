import sys
import glob
import os
import json
from avro.datafile import  DataFileWriter
from avro.io import DatumWriter
from avro_formatting import load_schema


sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'funsi-main'))
from comp import loadCSV, turnToMethod



def analysisFiltering(json_file):
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    filtered_methods = []


    for method in data.get('methods', []):
        halstead = method.get('halstead', {})
        filtered_method = {
            "id": method.get("name").removeprefix("method_"),
            "tags": [],
            "language": "java",
            "code": "",
            "cluster_id": None,
            'codeLines': method['codeLines'],
            'loc': method['loc'],
            'lloc': method['lloc'],
            'commentDensity': method['commentDensity'],
            'cyclomaticComplexity': method['cyclomaticComplexity'],
            'nestingLevel': method['nestingLevel'],
            'nestingLevelNLE': method['nestingLevelNLE'],
            'ad': method['ad'],
            'halstead_n1': halstead['n1'],
            'halstead_n2': halstead['n2'],
            'halstead_N1': halstead['N1'],
            'halstead_N2': halstead['N2'],
            'halstead_length': halstead['length'],
            'halstead_vocabulary': halstead['vocabulary'],
            'halstead_volume': halstead['volume'],
            'halstead_difficulty': halstead['difficulty'],
            'halstead_effort': halstead['effort'],
            'halstead_bugs': halstead['bugs'],
            'halstead_time': halstead['time'],
            "maintainabilityIndexVS": method.get("maintainabilityIndexVS"),
            "maintainabilityIndexVSWithComments": method.get("maintainabilityIndexVSWithComments"),
            "maintainabilityIndexClassic":method.get("maintainabilityIndexClassic"),
            "maintainabilityIndexClassicRaw": method.get("maintainabilityIndexClassicRaw")
        }
        filtered_methods.append(filtered_method)
    filtered_data = {'methods': filtered_methods}

    with open(json_file, 'w') as f:
        json.dump(filtered_data, f, indent=2)
    return filtered_data

def json_to_avro(json_file, avro_file, schema_file="schemas/code_snippet.avsc"):

    schema = load_schema(schema_file)

    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    with open(avro_file, 'wb') as f:
        writer = DataFileWriter(f, DatumWriter(), schema, codec='deflate')
        for method in data.get('methods', []):
            writer.append(method)

        writer.close()

    print(f"Converted {len(data.get('methods', []))} methods to Avro: {avro_file}")

def main():
    folder = "../csv_formatted/"
    pattern = os.path.join(folder, "*.txt")
    files = [f for f in glob.glob(pattern) if os.path.isfile(f)]
    for file in files:
        data = loadCSV([file])
        if not data:
            print(f"Empty {file}, skipping...")
            continue
        turnToMethod(file, "analysis/{os.path.basename(file).replace('.txt', '_methods.txt')}")



if __name__ == "__main__":
    main()
