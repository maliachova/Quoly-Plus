import os
import warnings
import time
import numpy as np
import tensorflow as tf
from sklearn.metrics.pairwise import cosine_similarity
tf.compat.v1.logging.set_verbosity(tf.compat.v1.logging.ERROR)
warnings.filterwarnings('ignore')
from comp import loadTags

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Hide INFO, WARNING, ERROR messages
os.environ['CUDA_VISIBLE_DEVICES'] = ''  # Disable CUDA entirely
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Disable oneDNN optimizations
os.environ['XLA_FLAGS'] = '--xla_hlo_profile=false'  # Disable XLA profiling

def tagEmbeddings(tags_dict):
    import tensorflow_hub as hub
    model = hub.load("https://tfhub.dev/google/universal-sentence-encoder/4")
    documents, ids = [], []
    for snippet_id, data in tags_dict.items():
        tag_text = ", ".join(data['tags'])
        documents.append(tag_text)
        ids.append(snippet_id)
    embeddings = model(documents).numpy()
    return embeddings, ids

def avroEmbeddings(tags_dict):
    import tensorflow_hub as hub
    model = hub.load("https://tfhub.dev/google/universal-sentence-encoder/4")
    documents, ids = [], []

    for snippet_id, tags in tags_dict.items():
        if isinstance(tags, list):
            tag_text = ", ".join(tags)
        elif isinstance(tags, dict) and 'tags' in tags:
            tag_text = ", ".join(tags['tags'])
        else:
            tag_text = str(tags)

        documents.append(tag_text)
        ids.append(snippet_id)
    embeddings = model(documents).numpy()
    return embeddings, ids

def similarityComputation(embeddings, ids, output_file, method_name):
    if embeddings is None or len(embeddings) == 0 or np.array(embeddings).ndim != 2 or embeddings.shape[0] == 0:
        print(f"Embeddings for {method_name} are empty or not 2D! Skipping similarity computation.")
        return None
    start_time = time.time()
    similarity_matrix = cosine_similarity(embeddings)
    similarity_matrix = (similarity_matrix * 100)
    computation_time = time.time() - start_time
    print(f"Similarity computation complete in {computation_time:.1f} seconds!")
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("\t" + "\t".join(ids) + "\n")
        for i, row_id in enumerate(ids):
            row_values = [f"{similarity_matrix[i][j]:.2f}" for j in range(len(ids))]
            f.write(row_id + "\t" + "\t".join(row_values) + "\n")
            if (i+1) % 100 == 0:
                print(f"  Written {i+1}/{len(ids)} rows")
    print(f"Similarity matrix saved to: {output_file}")
    return similarity_matrix

def main():
    data = loadTags(["tags/tags_java.txt"])
    embeddings, ids = tagEmbeddings(data)
    output_file = "sim_matrices/similarity_matrix_java.txt"
    similarityComputation(embeddings, ids, output_file, "USE")

if __name__ == "__main__":
    main()
