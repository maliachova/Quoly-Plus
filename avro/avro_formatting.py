import sys
import warnings
import os
import json
import glob
import avro.schema
from avro.datafile import DataFileReader, DataFileWriter
from avro.io import DatumReader, DatumWriter
import tensorflow as tf
tf.compat.v1.logging.set_verbosity(tf.compat.v1.logging.ERROR)
warnings.filterwarnings('ignore')


sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'funsi-main'))
from comp import loadTags

# Suppress all TensorFlow warnings and errors
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Hide INFO, WARNING, ERROR messages
os.environ['CUDA_VISIBLE_DEVICES'] = ''  # Disable CUDA entirely
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Disable oneDNN optimizations
os.environ['XLA_FLAGS'] = '--xla_hlo_profile=false'  # Disable XLA profiling

def create_schema(schema_file="schemas/code_snippet.avsc"):
    os.makedirs(os.path.dirname(schema_file), exist_ok=True)
    schema_dict = {
  "type": "record",
  "name": "CodeSnippet",
  "namespace": "com.quoly.snippets",
  "fields": [
    {"name": "id", "type": "string"},
    {"name": "tags", "type": {"type": "array", "items": "string"}, "default": []},
    {"name": "language", "type": "string", "default": ""},
    {"name": "code", "type": "string", "default": ""},
    {"name": "cluster_id", "type": ["null", "string"], "default": None},
    {"name": "codeLines", "type": ["null", "int"], "default": None},
    {"name": "loc", "type": ["null", "int"], "default": None},
    {"name": "lloc", "type": ["null", "int"], "default": None},
    {"name": "commentDensity", "type": ["null", "double"], "default": None},
    {"name": "cyclomaticComplexity", "type": ["null", "int"], "default": None},
    {"name": "nestingLevel", "type": ["null", "int"], "default": None},
    {"name": "nestingLevelNLE", "type": ["null", "int"], "default": None},
    {"name": "ad", "type": ["null", "int"], "default": None},
    {"name": "halstead_n1", "type": ["null", "int"], "default": None},
    {"name": "halstead_n2", "type": ["null", "int"], "default": None},
    {"name": "halstead_N1", "type": ["null", "int"], "default": None},
    {"name": "halstead_N2", "type": ["null", "int"], "default": None},
    {"name": "halstead_length", "type": ["null", "int"], "default": None},
    {"name": "halstead_vocabulary", "type": ["null", "int"], "default": None},
    {"name": "halstead_volume", "type": ["null", "double"], "default": None},
    {"name": "halstead_difficulty", "type": ["null", "double"], "default": None},
    {"name": "halstead_effort", "type": ["null", "double"], "default": None},
    {"name": "halstead_bugs", "type": ["null", "double"], "default": None},
    {"name": "halstead_time", "type": ["null", "double"], "default": None},

    {"name": "maintainabilityIndexVS", "type": ["null", "double"], "default": None},
    {"name": "maintainabilityIndexVSWithComments", "type": ["null", "double"], "default": None},
    {"name": "maintainabilityIndexClassic", "type": ["null", "double"], "default": None},
    {"name": "maintainabilityIndexClassicRaw", "type": ["null", "double"], "default": None}
  ]
}

    with open(schema_file, 'w', encoding='utf-8') as f:
        json.dump(schema_dict, f, indent=2)
    print(f"Created schema file: {schema_file}")

def load_schema(schema_file="schemas/code_snippet.avsc"):
    if not os.path.exists(schema_file):
        create_schema(schema_file)
    with open(schema_file, 'r', encoding='utf-8') as f:
        schema_dict = json.load(f)
    return avro.schema.parse(json.dumps(schema_dict))


def turn_to_avro(data_dict,
                 output_file="avro/avro-format/java.avro",
                 schema_file="avro/schemas/java.avsc"):

    schema = load_schema(schema_file)

    with open(output_file, 'wb') as out:
        writer = DataFileWriter(out, DatumWriter(), schema, codec='deflate')
        for snippet_id, data in data_dict.items():
            cluster_id = data.get('cluster_id')
            writer.append({
                "id": snippet_id,
                "tags": [tag.strip('"') for tag in data.get('tags', [])],
                "language": "java",
                "code": data.get('code', ""),
                "cluster_id": cluster_id
            })
        writer.close()

def update_avro(data_dict, avro_file="metrics.avro",
                        schema_file="schemas/code_snippet.avsc"):
    schema = load_schema(schema_file)
    if not os.path.exists(avro_file):
        print(f"Avro file {avro_file} does not exist")
        return False

    existing_records = read_avro(avro_file)
    updated_count = 0

    for snippet_id, data in data_dict.items():
        for record in existing_records:
            if record['id'] == snippet_id:
                if 'tags' in data:
                    record['tags'] = [tag.strip('"') for tag in data.get('tags', [])]
                if 'code' in data:
                    record['code'] = data.get('code', "")
                if 'cluster_id' in data:
                    record['cluster_id'] = data.get('cluster_id')
                updated_count += 1
                break
        else:
            print(f"Record with ID '{snippet_id}' not found in {avro_file}")
    with open(avro_file, 'wb') as out:
        writer = DataFileWriter(out, DatumWriter(), schema, codec='deflate')
        for record in existing_records:
            writer.append(record)
        writer.close()

    print(f"Updated {updated_count} records in {avro_file}")
    return True

def read_avro(avro_file="avro/avro-format/java.avro"):
    records = []
    with open(avro_file, 'rb') as f:
        reader = DataFileReader(f, DatumReader())
        for record in reader:
            records.append(record)
        reader.close()
    return records



if __name__ == "__main__":
    folder = "../tags"
    pattern = os.path.join(folder, "*.txt")
    files = [f for f in glob.glob(pattern) if os.path.isfile(f)]
    for tag_file in files:
        data = loadTags([tag_file])
        if not data:
            print(f"No tags found in {tag_file}, skipping...")
            continue

        avro_path = f"avro/avro-format/{os.path.basename(tag_file).replace('.txt', '.avro')}"
        update_avro(
            data,
            avro_file=avro_path,
            schema_file="avro/schemas/code_snippet.avsc"
        )
        try:
            os.remove(tag_file)
            print(f"Deleted tag file: {tag_file}")
        except Exception as e:
            print(f"Error deleting tag file {tag_file}: {e}")
