
# import os
# import time

# import matplotlib.pyplot as plt
# import numpy as np
# import seaborn as sns
# import torch
# from sentence_transformers import SentenceTransformer
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.manifold import TSNE
# from sklearn.metrics.pairwise import cosine_similarity
# from transformers import AutoModel, AutoTokenizer

# def load_tag_data(filename):
#     """Load tag data from file"""
#     data = {}
#     with open(filename, 'r', encoding='utf-8') as f:
#         for line in f:
#             parts = line.strip().split('\t')
#             if len(parts) >= 2:
#                 snippet_id = parts[0]
#                 tags_str = parts[1].strip('[]')
#                 tags = [tag.strip().strip("'") for tag in tags_str.split(',')]
#                 data[snippet_id] = tags
#     return data

# def create_embeddings_use(data):
#     """Create embeddings using Universal Sentence Encoder"""
#     print("Creating USE embeddings...")
#     start_time = time.time()
#     import tensorflow_hub as hub
#     embed = hub.load("https://tfhub.dev/google/universal-sentence-encoder/4")
#     ids = list(data.keys())
#     texts = [" ".join(tags) for tags in data.values()]
#     embeddings = embed(texts).numpy()
#     end_time = time.time()
#     print(f"USE embeddings created in {end_time - start_time:.2f} seconds")
#     return embeddings, ids

# def create_embeddings_sbert(data):
#     """Create embeddings using Sentence-BERT"""
#     print("Creating Sentence-BERT embeddings...")
#     start_time = time.time()
#     model = SentenceTransformer('all-MiniLM-L6-v2')
#     ids = list(data.keys())
#     texts = [" ".join(tags) for tags in data.values()]
#     embeddings = model.encode(texts)
#     end_time = time.time()
#     print(f"Sentence-BERT embeddings created in {end_time - start_time:.2f} seconds")
#     return embeddings, ids

# def create_embeddings_codebert(data):
#     """Create embeddings using CodeBERT"""
#     print("Creating CodeBERT embeddings...")
#     start_time = time.time()
#     tokenizer = AutoTokenizer.from_pretrained('microsoft/codebert-base')
#     model = AutoModel.from_pretrained('microsoft/codebert-base')
#     ids = list(data.keys())
#     embeddings = []
#     for tags in data.values():
#         text = " ".join(tags)
#         inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
#         with torch.no_grad():
#             outputs = model(**inputs)
#             embedding = outputs.last_hidden_state.mean(dim=1).squeeze().numpy()
#             embeddings.append(embedding)
#     embeddings = np.array(embeddings)
#     end_time = time.time()
#     print(f"CodeBERT embeddings created in {end_time - start_time:.2f} seconds")
#     return embeddings, ids

# def create_embeddings_tfidf(data):
#     """Create embeddings using TF-IDF"""
#     print("Creating TF-IDF embeddings...")
#     start_time = time.time()
#     ids = list(data.keys())
#     texts = [" ".join(tags) for tags in data.values()]
#     vectorizer = TfidfVectorizer()
#     embeddings = vectorizer.fit_transform(texts).toarray()
#     end_time = time.time()
#     print(f"TF-IDF embeddings created in {end_time - start_time:.2f} seconds")
#     return embeddings, ids

# def compute_similarity_matrix(embeddings, method_name):
#     """Compute cosine similarity matrix"""
#     print(f"Computing similarity matrix for {method_name}...")
#     similarity_matrix = cosine_similarity(embeddings)
#     return similarity_matrix

# def save_similarity_matrix(similarity_matrix, ids, filename):
#     """Save similarity matrix to file"""
#     with open(filename, 'w', encoding='utf-8') as f:
#         # Write header
#         f.write("ID\t" + "\t".join(ids) + "\n")

#         # Write matrix rows
#         for i, row_id in enumerate(ids):
#             row_values = [f"{val*100:.2f}" for val in similarity_matrix[i]]
#             f.write(f"{row_id}\t" + "\t".join(row_values) + "\n")

#     print(f"Similarity matrix saved to {filename}")

# def analyze_similarity_statistics(similarity_matrix, method_name):
#     upper_triangle = np.triu(similarity_matrix, k=1)
#     similarities = upper_triangle[upper_triangle > 0]
#     if similarities.size == 0:
#         stats = {
#             'method': method_name,
#             'mean_similarity': float('nan'),
#             'std_similarity': float('nan'),
#             'min_similarity': float('nan'),
#             'max_similarity': float('nan'),
#             'median_similarity': float('nan')
#         }
#     else:
#         stats = {
#             'method': method_name,
#             'mean_similarity': np.mean(similarities),
#             'std_similarity': np.std(similarities),
#             'min_similarity': np.min(similarities),
#             'max_similarity': np.max(similarities),
#             'median_similarity': np.median(similarities)
#         }
#     return stats

# def create_visualization(embeddings_dict, ids, output_dir="comparison_plots"):
#     """Create visualization comparing embedding methods"""
#     os.makedirs(output_dir, exist_ok=True)

#     # Create t-SNE plots for each method
#     plt.figure(figsize=(20, 5))

#     for i, (method_name, embeddings) in enumerate(embeddings_dict.items()):
#         plt.subplot(1, len(embeddings_dict), i+1)

#         # Reduce to 2D using t-SNE
#         tsne = TSNE(n_components=2, random_state=42, perplexity=min(30, len(embeddings)-1))
#         embeddings_2d = tsne.fit_transform(embeddings)

#         plt.scatter(embeddings_2d[:, 0], embeddings_2d[:, 1], alpha=0.6)
#         plt.title(f'{method_name} t-SNE')
#         plt.xlabel('Component 1')
#         plt.ylabel('Component 2')

#     plt.tight_layout()
#     plt.savefig(f"{output_dir}/embeddings_tsne_comparison.png", dpi=300, bbox_inches='tight')
#     plt.close()

#     print(f"t-SNE visualization saved to {output_dir}/embeddings_tsne_comparison.png")

# def further_analysis(similarity_matrices, ids, output_dir="comparison_plots"):
#     os.makedirs(output_dir, exist_ok=True)
#     fig, axes = plt.subplots(2, 2, figsize=(16, 16))
#     axes = axes.ravel()
#     for i, (method_name, sim_matrix) in enumerate(list(similarity_matrices.items())[:4]):
#         upper_triangle = np.triu(sim_matrix, k=1)
#         similarities = upper_triangle[upper_triangle > 0]
#         axes[i].hist(similarities, bins=30, color='skyblue', edgecolor='black')
#         axes[i].set_title(f'{method_name} Similarity Distribution')
#         axes[i].set_xlabel('Similarity')
#         axes[i].set_ylabel('Frequency')
#     plt.tight_layout()
#     plt.savefig(f"{output_dir}/similarity_histograms.png")
#     plt.close()
#     print(f"All histograms saved to {output_dir}/similarity_histograms.png")

# def create_similarity_heatmaps(similarity_matrices, output_dir="comparison_plots"):
#     os.makedirs(output_dir, exist_ok=True)
#     fig, axes = plt.subplots(2, 2, figsize=(16, 16))
#     axes = axes.ravel()
#     for i, (method_name, sim_matrix) in enumerate(list(similarity_matrices.items())[:4]):
#         subset_size = min(50, sim_matrix.shape[0])
#         subset_matrix = sim_matrix[:subset_size, :subset_size]
#         sns.heatmap(subset_matrix, ax=axes[i], cmap='viridis', xticklabels=False, yticklabels=False)
#         axes[i].set_title(f'{method_name} Similarity Matrix')
#     plt.tight_layout()
#     plt.savefig(f"{output_dir}/similarity_heatmaps.png", dpi=300, bbox_inches='tight')
#     plt.close()
#     print(f"Similarity heatmaps saved to {output_dir}/similarity_heatmaps.png")

# def create_comparison_report(stats_list, similarity_matrices, output_file="embedding_comparison_report.txt"):
#     """Create comprehensive comparison report"""
#     with open(output_file, 'w', encoding='utf-8') as f:
#         f.write("EMBEDDING METHODS COMPARISON REPORT\n")
#         f.write("=" * 80 + "\n\n")

#         # Summary statistics
#         f.write("SIMILARITY STATISTICS SUMMARY\n")
#         f.write("-" * 50 + "\n")
#         f.write(f"{'Method':<15} | {'Mean':<8} | {'Std':<8} | {'Min':<8} | {'Max':<8} | {'Median':<8}\n")
#         f.write("-" * 80 + "\n")

#         for stats in stats_list:
#             f.write(f"{stats['method']:<15} | "
#                    f"{stats['mean_similarity']:<8.4f} | "
#                    f"{stats['std_similarity']:<8.4f} | "
#                    f"{stats['min_similarity']:<8.4f} | "
#                    f"{stats['max_similarity']:<8.4f} | "
#                    f"{stats['median_similarity']:<8.4f}\n")

#         f.write("\n" + "=" * 80 + "\n\n")

#         # Method comparisons
#         f.write("DETAILED METHOD ANALYSIS\n")
#         f.write("-" * 50 + "\n\n")

#         for stats in stats_list:
#             f.write(f"{stats['method'].upper()} ANALYSIS:\n")
#             f.write(f"  Average Similarity: {stats['mean_similarity']:.4f}\n")
#             f.write(f"  Standard Deviation: {stats['std_similarity']:.4f}\n")
#             f.write(f"  Range: {stats['min_similarity']:.4f} - {stats['max_similarity']:.4f}\n")
#             f.write(f"  Median: {stats['median_similarity']:.4f}\n")

#             # Interpretation
#             if stats['mean_similarity'] > 0.7:
#                 f.write("  → High average similarity (may indicate less discrimination)\n")
#             elif stats['mean_similarity'] < 0.3:
#                 f.write("  → Low average similarity (good discrimination)\n")
#             else:
#                 f.write("  → Moderate average similarity (balanced)\n")

#             if stats['std_similarity'] > 0.2:
#                 f.write("  → High variance (good range of similarities)\n")
#             else:
#                 f.write("  → Low variance (similarities clustered together)\n")

#             f.write("\n")

#         # Recommendations
#         f.write("RECOMMENDATIONS\n")
#         f.write("-" * 50 + "\n")

#         best_discrimination = min(stats_list, key=lambda x: x['mean_similarity'])
#         best_range = max(stats_list, key=lambda x: x['std_similarity'])

#         f.write(f"Best discrimination (lowest mean similarity): {best_discrimination['method']}\n")
#         f.write(f"Best range (highest std deviation): {best_range['method']}\n")

#         f.write("\nFor code functionality clustering:\n")
#         f.write("- CodeBERT: Recommended for code-specific semantic understanding\n")
#         f.write("- Sentence-BERT: Good balance of performance and accuracy\n")
#         f.write("- USE: Fast but may be less code-specific\n")
#         f.write("- OpenAI: High quality but requires API calls\n")
#         f.write("- TF-IDF: Simple, interpretable, and fast for tag-based similarity\n")

#     print(f"Comparison report saved to {output_file}")

# def main():
#     # Load IDs (header row) from one of your sim_matrix files
#     with open("sim_matrices/sim_matrix_codebert.txt", "r", encoding="utf-8") as f:
#         ids = f.readline().strip().split("\t")[1:]

#     # Load similarity matrices from files
#     similarity_matrices = {}
#     for method_name in ["CodeBERT", "Sentence-BERT", "TF-IDF", "USE"]:  # Add others if needed
#         filename = f"sim_matrices/sim_matrix_{method_name.lower()}.txt"
#         if os.path.exists(filename):
#             matrix = np.loadtxt(filename, skiprows=1, usecols=range(1, len(ids)+1))
#             similarity_matrices[method_name] = matrix

#     # Create visualizations
#     create_similarity_heatmaps(similarity_matrices)
#     further_analysis(similarity_matrices, ids)

#     print("Visualizations and further analysis created!")

# if __name__ == "__main__":
#     main()
    