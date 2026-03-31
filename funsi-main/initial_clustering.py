import numpy as np
from sklearn.cluster import AffinityPropagation

def readMatrix(file_path):
    with open(file_path, "r") as file:
        lines = file.readlines()
    ids = lines[0].strip().split("\t")

    matrix = []
    row_ids = []
    for line in lines[1:]:
        parts = line.strip().split("\t")
        row_ids.append(parts[0])
        values = parts[1:]
        matrix.append([float(value) for value in values])

    if row_ids != ids:
        print("Row IDs:", row_ids)
        print("Header IDs (excluding placeholder):", ids)
        raise ValueError("Row IDs do not match header IDs.")

    similarity_matrix = np.array(matrix)
    distance_matrix = 1 - (similarity_matrix / 100)

    return distance_matrix, ids

def affinityClustering(distance_matrix, ids):
    similarity_matrix = 1 - distance_matrix
    clustering = AffinityPropagation(affinity='precomputed', random_state=42)
    cluster_labels = clustering.fit_predict(similarity_matrix)

    exemplars = clustering.cluster_centers_indices_

    cluster_mapping = {}
    for i, snippet_id in enumerate(ids):
        cluster_mapping[snippet_id] = cluster_labels[i]

    print(f"Found {len(exemplars)} clusters")
    print(f"Created cluster mapping for {len(cluster_mapping)} snippets")

    return cluster_labels, exemplars, cluster_mapping

def saveExemplars(cluster_labels, snippet_ids, exemplars):
    unique_clusters = np.unique(cluster_labels)
    cluster_sizes = {}
    cluster_exemplars = {}

    snippet_ids = np.array(snippet_ids)

    for cluster_id in unique_clusters:
        cluster_mask = cluster_labels == cluster_id
        cluster_indices = np.where(cluster_mask)[0]
        cluster_size = len(cluster_indices)
        cluster_sizes[cluster_id] = cluster_size

        exemplar_idx = exemplars[cluster_id]
        exemplar_id = snippet_ids[exemplar_idx]
        cluster_exemplars[cluster_id] = exemplar_id

    with open("cluster_exemplars.txt", "w", encoding="utf-8") as f:
        f.write("Cluster_ID\tExemplar_ID\tCluster_Size\n")
        for cluster_id in sorted(cluster_exemplars.keys()):
            exemplar_id = cluster_exemplars[cluster_id]
            size = cluster_sizes[cluster_id]
            f.write(f"{cluster_id}\t{exemplar_id}\t{size}\n")

    print(f"Exemplar IDs saved to: cluster_exemplars.txt")

    return cluster_sizes



# values for testing!
# if __name__ == "__main__":
#     file_path = "sim_matrices/sim_matrix_use.txt"
#     distance_matrix, ids = readMatrix(file_path)
#     cluster_labels, exemplars, cluster_mapping = affinityClustering(distance_matrix, ids)
#     distance_matrix, ids = readMatrix(file_path)
#     cluster_labels, exemplars, cluster_mapping = affinityClustering(distance_matrix, ids)
#     saveExemplars(cluster_labels, ids, exemplars)
#     appendTagFile("tags/tags_java.txt", cluster_mapping)
