import glob
import os
import gc
import warnings
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from embedding import tagEmbeddings
from comp import loadTags, fileCheck
from recluster import saveCentroids, appendTagFile, assignSnippets

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['CUDA_VISIBLE_DEVICES'] = ''
import tensorflow as tf
tf.compat.v1.logging.set_verbosity(tf.compat.v1.logging.ERROR)
warnings.filterwarnings('ignore')

if __name__ == "__main__":
    centroid_file = "centroid_tags_results.txt"
    folder = "../tags"
    pattern = os.path.join(folder, "*.txt")
    files = glob.glob(pattern)
    chunk_size = 2000

    for tag_file in files:
        if not fileCheck(tag_file):
            continue

        print(f"\n{'='*20} Processing {tag_file} {'='*20}")

        centroids_dict = loadTags([centroid_file])
        tags_dict = loadTags([tag_file])
        # Create centroid embeddings once
        centroid_embeddings, centroid_ids = tagEmbeddings(centroids_dict)

        if len(tags_dict) > chunk_size:
            print(f"Large file ({len(tags_dict)} snippets), processing in chunks...")

            tag_ids = list(tags_dict.keys())
            total_chunks = (len(tag_ids) + chunk_size - 1) // chunk_size
            all_cluster_mappings = {}
            updated_clusters_all = []
            final_updated_centroids = {}

            # Global tracking across chunks
            global_cluster_id = 0
            centroid_to_cluster_map = {}

            # Process in chunks
            for chunk_idx in range(total_chunks):
                start_idx = chunk_idx * chunk_size
                end_idx = min(start_idx + chunk_size, len(tag_ids))
                chunk_ids = tag_ids[start_idx:end_idx]
                chunk_tags_dict = {sid: tags_dict[sid] for sid in chunk_ids}

                print(f"Processing chunk {chunk_idx + 1}/{total_chunks} ({len(chunk_ids)} snippets)")

                # Create embeddings and cluster
                tag_embeddings, tag_ids_chunk = tagEmbeddings(chunk_tags_dict)
                all_embeddings = np.vstack([centroid_embeddings, tag_embeddings])
                all_ids = list(centroid_ids) + list(tag_ids_chunk)

                sim_matrix = cosine_similarity(all_embeddings, all_embeddings)
                sim_matrix = (sim_matrix * 100).astype(int)

                updated_centroids, updated_clusters, assigned = assignSnippets(
                    all_ids, sim_matrix, centroid_ids, similarity_threshold=60
                )

                # Build cluster mapping for this chunk with consistent IDs
                chunk_cluster_mapping = {}

                # Assign to existing centroids with consistent global IDs
                for centroid_id, snippet_ids in updated_centroids.items():
                    # Get or create consistent cluster ID for this centroid
                    if centroid_id not in centroid_to_cluster_map:
                        centroid_to_cluster_map[centroid_id] = global_cluster_id
                        global_cluster_id += 1

                    cluster_id = centroid_to_cluster_map[centroid_id]

                    # Assign cluster ID to the centroid itself
                    if centroid_id in chunk_ids:
                        chunk_cluster_mapping[str(centroid_id).strip()] = cluster_id

                    # Assign same cluster ID to all snippets that joined this centroid
                    for sid in snippet_ids:
                        if sid != centroid_id and sid in chunk_ids:
                            chunk_cluster_mapping[str(sid).strip()] = cluster_id

                # Add new clusters with sequential global IDs
                for cluster in updated_clusters:
                    cluster_id = global_cluster_id
                    global_cluster_id += 1

                    for sid in cluster['members']:
                        if sid in chunk_ids:
                            chunk_cluster_mapping[str(sid).strip()] = cluster_id

                # Accumulate results
                all_cluster_mappings.update(chunk_cluster_mapping)
                updated_clusters_all.extend(updated_clusters)

                # Accumulate updated centroids
                if updated_centroids:
                    final_updated_centroids.update(updated_centroids)

                print(f"Chunk {chunk_idx + 1} completed: {len(chunk_cluster_mapping)} snippets clustered")
                gc.collect()

            # Use accumulated results
            cluster_mapping = all_cluster_mappings
            updated_clusters = updated_clusters_all
            updated_centroids = final_updated_centroids

        else:
            print(f"Small file ({len(tags_dict)} snippets), processing normally...")

            # Regular processing for small files
            tag_embeddings, tag_ids = tagEmbeddings(tags_dict)
            all_embeddings = np.vstack([centroid_embeddings, tag_embeddings])
            all_ids = list(centroid_ids) + list(tag_ids)

            sim_matrix = cosine_similarity(all_embeddings, all_embeddings)
            sim_matrix = (sim_matrix * 100).astype(int)

            updated_centroids, updated_clusters, assigned = assignSnippets(
                all_ids, sim_matrix, centroid_ids, similarity_threshold=60
            )

            # Build cluster mapping
            cluster_mapping = {}
            for cluster_idx, (centroid_id, snippet_ids) in enumerate(updated_centroids.items()):
                # Assign cluster ID to the centroid itself
                if centroid_id in tags_dict:
                    cluster_mapping[str(centroid_id).strip()] = cluster_idx

                # Assign same cluster ID to all snippets that joined this centroid
                for sid in snippet_ids:
                    if sid != centroid_id:
                        cluster_mapping[str(sid).strip()] = cluster_idx

            offset = len(updated_centroids)
            for i, cluster in enumerate(updated_clusters):
                for sid in cluster['members']:
                    cluster_mapping[str(sid).strip()] = offset + i

        # Handle unclustered snippets
        unclustered = [sid for sid in tags_dict if str(sid).strip() not in cluster_mapping]
        next_cluster_id = max(cluster_mapping.values()) + 1 if cluster_mapping else 0
        for i, sid in enumerate(unclustered):
            cluster_mapping[str(sid).strip()] = next_cluster_id + i

        print(f"Total snippets: {len(tags_dict)}, Clustered: {len(cluster_mapping)}")

        # Save results
        appendTagFile(tag_file, cluster_mapping)

        # Save centroids
        if updated_centroids or updated_clusters:
            saveCentroids(updated_clusters, tags_dict, centroid_file, updated_centroids)

        gc.collect()
       