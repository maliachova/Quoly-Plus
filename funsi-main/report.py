# from fun_assess import getTags
# from embedding import tagEmbeddings, similarityComputation
# from comp import loadTags, calculate_similarity_matrix

# # Add your filename as a string:
# filename = "test_report.txt"
# # Test 1: Comparing tags with nlp and with embeddings (known snippets)
# # Known snippets from the original paper
# snippet1 = [" if (book != null &&borrowedBooks.contains(book)) { borrowedBooks.remove(book); book.returnBook();} "]
# snippet2 = ["switch (item) { case null: break;  default: if (listedItems.Contains(item)) { listedItems.Remove(item); item.ReturnItem(); } break;}"]
# snippet3 = ["void bubbleSort(int[] arr) {for(int i=0;i<arr.length-1;i++)for(int j=0;j<arr.length-i-1;j++)if(arr[j]>arr[j+1]){int t=arr[j];arr[j]=arr[j+1];arr[j+1]=t;}} "]
# snippet4 = ["int[] quickSort(int[] arr){if(arr.length<=1)return arr;int p=arr[arr.length/2];return Stream.concat(Stream.concat(Arrays.stream(arr).filter(x->x<p),Arrays.stream(arr).filter(x->x==p)),Arrays.stream(arr).filter(x->x>p)).toArray();}"]
# snippet5 = ["boolean checkMirror(String txt){int n=txt.length();for(int i=0;i<n/2;i++)if(txt.charAt(i)!=txt.charAt(n-i-1))return false;return true;}"]
# snippet6 = ["boolean sameBackwards(String word){return new StringBuilder(word).reverse().toString().equals(word);}"]

# ids = ["snippet1", "snippet2", "snippet3", "snippet4", "snippet5", "snippet6"]
# getTags(snippets=snippet1 + snippet2 + snippet3 + snippet4 + snippet5 + snippet6, ids=ids, filename="test_report.txt")

# # nlp
# def compare_tags(filename="test_report.txt"):
#     data = loadTags(filename)
#     ids = list(data.keys())
#     tags_list = [data[snippet_id]["tags"] for snippet_id in ids]
#     n = len(ids)
#     print("Pairwise tag similarity percentages:")
#     for i in range(n):
#         for j in range(i + 1, n):
#             sim = similarityComputation(tags_list[i], tags_list[j])
#             print(f"{ids[i]} vs {ids[j]}: {sim:.2f}%")


# if __name__ == "__main__":
#     data = loadTags(filename)
#     ids = list(data.keys())
#     tags_list = [data[snippet_id]["tags"] for snippet_id in ids]
#     n = len(ids)
#     calculate_similarity_matrix(data)
#     embeddings, idsx = tagEmbeddings(data)
#     output_file = "sim_matrices/similarity_matrix_test.txt"
#     sim_matrix = similarityComputation(embeddings, idsx, output_file, "use")
