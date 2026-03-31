def matchTags(centroid_file, tags_file):
    print(f"Reading centroid IDs from: {centroid_file}")
    centroid_ids = []
    cluster_id_map = {}
    with open(centroid_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        for line in lines[1:]:
            if line.strip() and '\t' in line:
                parts = line.strip().split('\t')
                if len(parts) >= 2:
                    centroid_id = parts[1]  # Extract only the centroid ID (second column)
                    cluster_id = parts[0]   # Extract the cluster ID (first column)
                    centroid_ids.append(centroid_id)
                    cluster_id_map[centroid_id] = cluster_id  # Map centroid ID to cluster ID

    print(f"Found {len(centroid_ids)} centroid IDs")
    found_tags = {}
    print(f"Searching for tags in: {tags_file}")
    with open(tags_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            if line.strip() and '\t' in line:
                parts = line.strip().split('\t')
                snippet_id = parts[0]

                if snippet_id in centroid_ids:
                    if len(parts) >= 2:
                        tags_part = parts[1]
                        # Extract tags from [tag1, tag2, tag3] format
                        if '[' in tags_part and ']' in tags_part:
                            start = tags_part.find('[')
                            end = tags_part.find(']') + 1
                            tags_str = tags_part[start+1:end-1]
                            tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()]
                        else:
                            tags = [tags_part]

                        found_tags[snippet_id] = tags
                        print(f"Found ID {snippet_id}: {tags}")

    missing = [cid for cid in centroid_ids if cid not in found_tags]
    if missing:
        print(f"\nMissing IDs (first 10): {missing[:10]}")

    return found_tags, cluster_id_map

if __name__ == "__main__":
    centroid_file = "cluster_exemplars.txt"
    tags_file = "tags/tags_java.txt"

    found_tags, cluster_id_map = matchTags(centroid_file, tags_file)

    with open("centroid_tags_results.txt", 'w', encoding='utf-8') as f:
        for cid, tags in found_tags.items():
            cluster_id = cluster_id_map.get(cid, "")
            f.write(f"{cid}\t[{', '.join(tags)}]\t{cluster_id}\n")

    print(f"\nResults saved to: centroid_tags_results.txt")
