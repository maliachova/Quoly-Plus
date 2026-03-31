import gc
import io
import os
import sys
import time
import warnings

import numpy as np
import tensorflow as tf
import fastavro
import sklearn.metrics.pairwise

import ariadne
import comp
import embedding
import evaluate_metric

sysi_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sysi-main", "sysi"))
if sysi_dir not in sys.path:
    sys.path.insert(0, sysi_dir)

import sysi

# Suppress all TensorFlow warnings and errors
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['CUDA_VISIBLE_DEVICES'] = ''
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['XLA_FLAGS'] = '--xla_hlo_profile=false'

tf.compat.v1.logging.set_verbosity(tf.compat.v1.logging.ERROR)
warnings.filterwarnings('ignore')

def findAllClusterSnippets(cluster_id):
    matching_records = []
    folder = "avro/avro-format/"
    search_id = str(cluster_id).strip()
    attribute = "cluster_id"

    print(f"Searching for all records with cluster_id: {search_id}")
    all_files = sorted([f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))])

    debug_count = 0

    for i, filename in enumerate(all_files):
        filepath = os.path.join(folder, filename)
        if i % 10 == 0 and i > 0:
            gc.collect()
            time.sleep(0.1)

        try:
            with open(filepath, "rb") as fo:
                file_content = fo.read()

            if not file_content:
                continue

            memory_file = io.BytesIO(file_content)

            try:
                avro_reader = fastavro.reader(memory_file)
                records = list(avro_reader)

                for record in records:
                    avro_cluster_id = str(record.get(attribute, "")).strip()

                    if avro_cluster_id == search_id:
                        if debug_count == 0:
                            debug_count += 1

                        matching_records.append({
                            'id': record.get("id", "unknown_id"),
                            'code': record.get("code", ""),
                            'tags': record.get("tags", []),
                            'maintainabilityIndexClassicRaw':
                              record.get("maintainabilityIndexClassicRaw", -1),
                            'filename': filename
                        })
                del records, avro_reader

            except Exception as inner_e:
                continue
            finally:
                memory_file.close()
                del memory_file

            del file_content
            del fo
        except Exception as e:
            continue

    gc.collect()
    time.sleep(0.3)

    print(f"Found {len(matching_records)} records with cluster_id {search_id}")
    return matching_records

def getAllClusterIds():
    """Find all unique cluster IDs that exist in AVRO files and save to file"""
    cluster_ids = set()
    folder = "avro/avro-format/"
    attribute = "cluster_id"

    print("Scanning all AVRO files to find existing cluster IDs...")

    all_files = sorted([f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))])

    for filename in all_files:
        filepath = os.path.join(folder, filename)

        try:
            with open(filepath, "rb") as fo:
                file_content = fo.read()

            if not file_content:
                continue

            memory_file = io.BytesIO(file_content)

            try:
                avro_reader = fastavro.reader(memory_file)
                records = list(avro_reader)

                for record in records:
                    cluster_id = str(record.get(attribute, "")).strip()
                    if cluster_id and cluster_id != "":
                        cluster_ids.add(cluster_id)

                del records, avro_reader

            except Exception as inner_e:
                continue
            finally:
                memory_file.close()
                del memory_file

            del file_content

        except Exception as e:
            continue

    sorted_cluster_ids = sorted(list(cluster_ids))

    with open("all_cluster_ids.txt", "w") as f:
        for cluster_id in sorted_cluster_ids:
            f.write(f"{cluster_id}\n")

    print(f"Found {len(sorted_cluster_ids)} unique cluster IDs")
    print(f"Saved to file: all_cluster_ids.txt")

    return sorted_cluster_ids



def returnTop(input_filename="tags/user_snippet_tags.txt",
              centroid_filename="centroid_tags_results.txt",
              top_n=10):
    data = comp.loadTags([input_filename, centroid_filename])
    embeddings, ids = embedding.tagEmbeddings(data)
    similarity_matrix = sklearn.metrics.pairwise.cosine_similarity(embeddings)
    user_similarities = similarity_matrix[0][1:]
    centroid_ids = ids[1:]
    max_index = np.argmax(user_similarities)
    max_value = user_similarities[max_index]
    max_id = centroid_ids[max_index]

    with open("centroid_tags_results.txt", "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f):
            parts = line.strip().split("\t")
            if parts and parts[0] == max_id:
                cluster_id = str(line_number)
                print(f"Cluster ID for max ID: {cluster_id}")
                matching_records = findAllClusterSnippets(cluster_id)

                if not matching_records:
                    print("No matching records found!")
                else:
                    comparison_data = {}
                    user_data = comp.loadTags(["tags/user_snippet_tags.txt"])
                    for key, value in user_data.items():
                        if isinstance(value, dict) and 'tags' in value:
                            comparison_data[key] = value['tags']
                        elif isinstance(value, list):
                            comparison_data[key] = value
                        else:
                            comparison_data[key] = []

                    for record in matching_records:
                        comparison_data[record['id']] = record['tags']

                    try:
                        comparison_embeddings, comparison_ids = embedding.avroEmbeddings(comparison_data)
                        comparison_similarity_matrix = sklearn.metrics.pairwise.cosine_similarity(comparison_embeddings)

                        user_vs_cluster_similarities=comparison_similarity_matrix[0][1:]
                        cluster_record_ids_ordered = comparison_ids[1:]

                        similarity_pairs = list(zip(cluster_record_ids_ordered, user_vs_cluster_similarities))
                        similarity_pairs.sort(key=lambda x: x[1], reverse=True)
                        print(f"DEBUG - Top similarity pairs: {similarity_pairs[:3]}")
                        result_pairs = []
                        seen_ids = set()

                        for match_id, match_score in similarity_pairs[:top_n]:
                            if match_id in seen_ids:
                                continue
                            match_record = next((r for r in matching_records if r['id'] == match_id), None)
                            if match_record:
                                result_pairs.append({
                                    "id": match_id,
                                    "score": match_score,
                                    "filename": match_record['filename'],
                                    "tags": match_record['tags'],
                                    "code": match_record['code'],
                                    "maintainabilityIndexClassicRaw": match_record['maintainabilityIndexClassicRaw']
                                })
                                seen_ids.add(match_id)

                        return result_pairs

                    except Exception as e:
                        print(f"Embedding error: {e}")
                        return []
                break

    return []

def handleChoice(choice):
    results = returnTop(input_filename="tags/user_snippet_tags.txt",
                        centroid_filename="centroid_tags_results.txt")
    if results:
        if choice == "1":
            print("Most functionally similar snippet:")
            best = results[0]
            print(f"Score: {best['score']:.4f}")
            print(f"Code Snippet:\n{best['code']}\n")
        if choice == "2":
            print("Most syntactically similar snippet:")
            data = comp.loadTags(["tags/user_snippet_tags.txt"])
            user_code = data["user_snippet"]['code']
            syntactic_scores = []
            for res in results:
                try:
                    score = sysi.sysi(user_code, res['code'])
                    syntactic_scores.append((res, score))
                except Exception as e:
                    print(f"Error computing syntactic similarity: {e}")

            syntactic_scores.sort(key=lambda x: x[1])
            if syntactic_scores:
                best, score = syntactic_scores[0]
                print(f"Syntactic Similarity Score: {score:.4f}")
                print(f"Code Snippet:\n{best['code']}\n")
        if choice == "3":
            print("All maintainable snippets and their total scores:")
            for res in results:
                micr = res.get('maintainabilityIndexClassicRaw', 0) or 0
                score_micr = evaluate_metric.evaluate_metric("maintainabilityIndexClassicRaw", micr)
                print(f"Snippet ID: {res['id']}, Maintainability Index Classic: {micr}, Score: {score_micr:.4f}")
                res['score'] = score_micr
            best = max(results, key=lambda x: x['score'])
            print("Most maintainable snippet:")
            print(f"  Total Maintainability: {best['score']}")
            print(f"  Code Snippet:\n{best['code']}\n")
    else:
        data = comp.loadTags(["tags/user_snippet_tags.txt"])
        user_code = data["user_snippet"]['code']
        if choice == "1":
            print("No functionally similar snippets found. Trying LLM call..")
            message = (
                f"The user has provided this code snippet: \"{user_code}\". "
                "Analyze its functionalities and return the most functionally similar snippet, that is as low complexity, high maintainability as possible."
                "Provide only the code snippet in your response. Nothing else."
            )
        elif choice == "2":
            print("No syntactically similar snippets found. Trying LLM call..")
            message = (
                f"The user has provided this code snippet: \"{user_code}\". "
                "Analyze its functionalities and return the most syntactically similar snippet, that is as low complexity, high maintainability as possible."
                "Provide only the code snippet in your response. Nothing else."
            )
        elif choice == "3":
            print("No maintainable snippets found. Trying LLM call..")
            message = (
                f"The user has provided this code snippet: \"{user_code}\". "
                "Analyze its functionalities and return the most maintainable snippet, that is as low complexity as possible."
                "Provide only the code snippet in your response. Nothing else."
            )
        else:
            print("Invalid choice.")
            return
        response = ariadne.call(message)
        print("LLM response:", response)
try:
    os.remove("tags/user_snippet_tags.txt")
except FileNotFoundError:
    pass
