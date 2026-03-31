import os
import numpy as np


def loadCentroids(filename="centroid_tags_results.txt"):
    centroids = []
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 1:
                centroids.append(parts[0])
    return centroids

def loadMatrix(filename="sim_matrices/sim_matrix_java_csv.txt"):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        if not lines:
            print("Error: File is empty")
            return [], np.array([])

        delimiter = '\t'
        header_line = lines[0].strip()
        header_parts = header_line.split(delimiter)
        print(f"Header has {len(header_parts)} parts")

        if header_parts[0].strip() == '':
            ids = [part.strip() for part in header_parts[1:] if part.strip()]
        else:
            ids = [part.strip() for part in header_parts if part.strip()]

        print(f"Found {len(ids)} column IDs")
        if len(ids) > 0:
            print(f"First few IDs: {ids[:5]}")

        # Load matrix data
        matrix = []
        row_ids = []

        for i, line in enumerate(lines[1:], 1):  # Skip header
            line = line.strip()
            if not line:  # Skip empty lines
                continue

            parts = line.split(delimiter)
            if len(parts) < 2:  # Skip malformed lines
                print(f"Skipping malformed line {i}: {repr(line[:50])}")
                continue

            row_id = parts[0].strip()
            if not row_id:
                print(f"Skipping line {i} with empty row ID")
                continue

            row_data = []
            for j, val in enumerate(parts[1:]):
                if j >= len(ids):
                    break
                try:
                    row_data.append(float(val.strip()))
                except ValueError:
                    print(f"Invalid value at line {i}, column {j}: {repr(val)}")
                    row_data.append(0.0)

            # Pad row if too short
            while len(row_data) < len(ids):
                row_data.append(0.0)

            # Truncate if too long
            row_data = row_data[:len(ids)]

            matrix.append(row_data)
            row_ids.append(row_id)

            if i <= 5:  # Debug first few rows
                print(f"Row {i}: ID={row_id}, data_length={len(row_data)}")

        if not matrix:
            print("Error: No valid data rows found")
            return [], np.array([])

        # Convert to numpy array
        matrix = np.array(matrix, dtype=np.float32)

        print(f"Loaded {len(row_ids)} row IDs, {len(ids)} column IDs")
        print(f"Matrix shape: {matrix.shape}")

        # Use row_ids as the canonical list (they should match the matrix rows)
        if len(row_ids) != matrix.shape[0]:
            print(f"Error: Row ID count ({len(row_ids)}) doesn't match matrix rows ({matrix.shape[0]})")
            return [], np.array([])

        return row_ids, matrix

    except Exception as e:
        print(f"Error loading matrix: {e}")
        import traceback
        traceback.print_exc()
        return [], np.array([])

def assignSnippets(ids, matrix, centroid_ids, similarity_threshold=0.70):
    id_to_index = {id_val: idx for idx, id_val in enumerate(ids)}

    # Phase 1: Assign to existing centroids
    centroid_clusters = {}
    assigned = set()

    print("=== PHASE 1: Assigning to existing centroids ===")
    for centroid_id in centroid_ids:
        if centroid_id not in id_to_index:
            print(f"Error: Centroid {centroid_id} not found in similarity matrix")
            continue

        centroid_idx = id_to_index[centroid_id]
        cluster_members = [centroid_id]  # Centroid belongs to its own cluster
        assigned.add(centroid_id)

        # Find all snippets with similarity >= threshold using MATRIX values
        for i in range(min(len(ids), matrix.shape[1])):
            snippet_id = ids[i]
            similarity_score = matrix[centroid_idx][i]
            if snippet_id != centroid_id and similarity_score >= similarity_threshold:
                cluster_members.append(snippet_id)
                assigned.add(snippet_id)

        centroid_clusters[centroid_id] = cluster_members

    # Phase 2: Cluster unassigned snippets using matrix similarities
    unassigned = [id_val for id_val in ids if id_val not in assigned]
    print(f"\n=== PHASE 2: Clustering {len(unassigned)} unassigned snippets ===")

    new_clusters = []
    processed_unassigned = set()

    for snippet_id in unassigned:
        if snippet_id in processed_unassigned:
            continue

        snippet_idx = id_to_index[snippet_id]
        cluster_members = [snippet_id]
        processed_unassigned.add(snippet_id)

        # Find similar unassigned snippets using matrix values
        for other_id in unassigned:
            if other_id in processed_unassigned:
                continue

            other_idx = id_to_index[other_id]

            # Safety checks for matrix bounds
            if snippet_idx >= matrix.shape[0] or other_idx >= matrix.shape[1]:
                continue

            similarity_score = matrix[snippet_idx][other_idx]  # Direct matrix lookup

            if similarity_score >= similarity_threshold:
                cluster_members.append(other_id)
                processed_unassigned.add(other_id)

        new_clusters.append({
            'centroid': snippet_id,  # First one becomes centroid
            'members': cluster_members,
            'size': len(cluster_members)
        })


    return centroid_clusters, new_clusters, assigned

def saveCentroids(new_clusters, tags_dict, filename="centroid_tags_results.txt", updated_centroids=None):
    """Append only new centroids to the file, do not modify existing ones."""

    # Load existing centroid IDs
    existing_centroid_ids = set()
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split('\t')
                if len(parts) >= 1:
                    existing_centroid_ids.add(parts[0].strip())

    # Prepare new centroid lines to append
    lines_to_append = []
    if new_clusters:
        print(f"Appending {len(new_clusters)} new centroids...")
        max_cluster_num = getMaxNumber(filename)
        next_cluster_num = max_cluster_num + 1

        for i, cluster in enumerate(new_clusters):
            centroid_id = cluster['centroid']
            if centroid_id in existing_centroid_ids:
                continue  # Skip if already present

            cluster_number = cluster.get('cluster_number', next_cluster_num + i)
            all_tags = []
            for member_id in cluster['members']:
                member_id_clean = str(member_id).strip()
                if member_id_clean in tags_dict:
                    member_data = tags_dict[member_id_clean]
                    if isinstance(member_data, dict) and 'tags' in member_data:
                        member_tags = member_data['tags']
                        if isinstance(member_tags, list):
                            if member_tags and isinstance(member_tags[0], list):
                                all_tags.extend(member_tags[0])
                            else:
                                all_tags.extend(member_tags)
                        else:
                            all_tags.append(str(member_tags))
            unique_tags = list(set([tag.strip() for tag in all_tags if tag.strip()]))
            centroid_tags_str = ', '.join(unique_tags[:20])
            lines_to_append.append(f"{centroid_id}\t[{centroid_tags_str}]\t{cluster_number}\n")

    # Append new centroids to the file
    if lines_to_append:
        with open(filename, 'a', encoding='utf-8') as f:
            for line in lines_to_append:
                f.write(line)
        print(f"Appended {len(lines_to_append)} new centroids to {filename}")
    else:
        print("No new centroids to append.")

def getMaxNumber(filename="centroid_tags_results.txt"):
    """Get the maximum cluster number from existing centroid file"""
    max_num = -1
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f):
                parts = line.strip().split("\t")
                if len(parts) >= 3:  # If cluster number exists in file
                    try:
                        cluster_num = int(parts[2])
                        max_num = max(max_num, cluster_num)
                    except ValueError:
                        continue
                else:
                    # If no cluster number in file, use line number
                    max_num = max(max_num, line_num)
    except FileNotFoundError:
        print(f"File {filename} not found, starting cluster numbers from 0")
        return -1

    return max_num
def appendTagFile(tag_file, cluster_mapping):
    # Read all lines from the original file
    with open(tag_file, 'r', encoding='utf-8') as fin:
        lines = fin.readlines()
    # Overwrite the file with the cluster index appended
    with open(tag_file, 'w', encoding='utf-8') as fout:
        for line in lines:
            parts = line.rstrip('\n').split('\t')
            if len(parts) < 2:
                continue
            snippet_id = parts[0].strip()
            tags = parts[1].strip()
            code = parts[2] if len(parts) > 2 else ""
            cluster_idx = cluster_mapping.get(snippet_id, "unclustered")
            fout.write(f"{snippet_id}\t{tags}\t{code}\t{cluster_idx}\n")
