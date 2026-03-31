import os
import gc
import glob
import re
import warnings
from comp import fileCheck
from ariadne import call
from pymongo import MongoClient


import tensorflow as tf
tf.compat.v1.logging.set_verbosity(tf.compat.v1.logging.ERROR)
warnings.filterwarnings('ignore')

# Suppress all TensorFlow warnings and errors
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Hide INFO, WARNING, ERROR messages
os.environ['CUDA_VISIBLE_DEVICES'] = ''  # Disable CUDA entirely
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Disable oneDNN optimizations
os.environ['XLA_FLAGS'] = '--xla_hlo_profile=false'  # Disable XLA profiling

def connectBase(uri, database_name):
    uri = os.getenv("MONGODB_URI", uri)
    database_name = os.getenv("MONGODB_DATABASE", database_name)
    client = MongoClient(uri)
    db = client[database_name]
    return db

def getCSVSnippets(filename="csv_java.txt"):
    snippet_ids = []
    snippets = []

    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) == 2:
                csv_snippet_id = parts[0]
                csv_code_snippet = parts[1]
                snippet_ids.append(csv_snippet_id)
                snippets.append(csv_code_snippet)

    return snippet_ids, snippets

def getBaseSnippets(collection_name, field_name, query=None):
    db = connectBase()
    collection = db[collection_name]


    if query is None:
        query = {}

    random_snippets = list(collection.aggregate([
        {"$match": query},  # filter documents based on query (cluster id)
        {"$sample": {"size": 10000}},  # Get 10000 random snippets to get the most
        {"$project": {field_name: 1, "_id": 1}}  # Include _id
    ]))
    return random_snippets



def getTags(snippets, ids, filename="extracted_snippets_tags.txt"):
    message_count = 0

    with open(filename, "a", encoding="utf-8") as f:
        for i, (snippet, snippet_id) in enumerate(zip(snippets, ids), start=1):

            if i % 1000 == 0:
                print(f"Progress: {i}/{len(snippets)} ({i/len(snippets)*100:.1f}%)")



# keeping og code cause you really never know atp
# def getTags(snippets, ids, model='claude', filename="extracted_snippets_tags.txt"):
#     chat_handler = None
            # if chat_handler is None or message_count >= 50:
            #     if chat_handler is not None:
            #         try:
            #             chat_handler.close()
            #             time.sleep(5)
            #         except:
            #             pass
            #     chat_handler = LLMHandler(model)
            #     message_count = 0
            # # snippet_to_use = snippet[:2000] if len(snippet) > 1500 else snippet

            message = (
                f"Analyze the following code snippet and assign tags that specify every one of its distinct functionalities. "
                f"No duplicate tags and try to be concise when possible and try to cover the main functionalities. "
                f"Here is the code snippet:\n'''{snippet}'''\n"
                "Print the tags after the headline 'tags' in one line, separated by commas, no duplicates, no *  and also no - between words, regular spaces."
                "Example: tags: exception handling, null handling, etc\n"
                "Do it no matter what kind the code snippet is."
            )


            response = None

            for attempt in range(2):
                try:

                    response = call(message)
                    message_count += 1
                    break
                except Exception as e:
                    error_msg = str(e)
                    print(f"Error on attempt {attempt+1} for snippet {i} (ID: {snippet_id}): {error_msg}")


                    if "timeout" in error_msg.lower():
                        import time
                        time.sleep(10)

                    if attempt == 1:
                        response = None
            if response is None:
                print(f"FAILED: Snippet {i} (ID: {snippet_id})")
                continue

            # for attempt in range(2):
            #     try:
            #         formatted_message = [{"role": "user", "message": message}]
            #         response = chat_handler.send_message(formatted_message)
            #         message_count += 1
            #         break
            #     except Exception as e:
            #         error_msg = str(e)
            #         print(f"Error on attempt {attempt+1} for snippet {i} (ID: {snippet_id}): {error_msg}")


            #         if "timeout" in error_msg.lower():
            #             import time
            #             time.sleep(10)

            #         if attempt == 1:
            #             response = None

            # if response is None:
            #     print(f"FAILED: Snippet {i} (ID: {snippet_id})")
            #     continue

            tags_line = ""
            for line in response.splitlines():
                if "tags" in line.lower():
                    tags_line = line.split(":", 1)[-1].strip()
                    break

            tags = [tag.strip() for tag in tags_line.split(",") if tag.strip()]

            clean_snippet = snippet.replace('\n', '\\n').replace('\t', '\\t').replace('\r', '\\r')
            clean_snippet = clean_snippet.encode('utf-8', errors='ignore').decode('utf-8')

            try:
                f.write(f"{snippet_id}\t[{', '.join(tags)}]\t{clean_snippet}\n")
                f.flush()
            except UnicodeEncodeError as e:
                print(f"Unicode error: {e} for snippet {snippet_id}, skipping...")
                continue

            # Memory cleanup
            if i % 100 == 0:
                gc.collect()


if __name__ == "__main__":
    PROCESS_MONGODB = False # Set to True to process MongoDB snippets
    PROCESS_CSV_FILES = True   # Set to True to process CSV/text files

    if PROCESS_MONGODB:
        collection_name = "snippets"
        field_name = "code"
        query = {"language": "java"}
        random_snippets = getBaseSnippets(collection_name, field_name, query)
        snippets = [doc[field_name] for doc in random_snippets]
        ids = [str(doc["_id"]) for doc in random_snippets]
        getTags(snippets, ids, filename="tags/tags_java_mongodb.txt")
    if PROCESS_CSV_FILES:

        folder = "../csv_formatted/"
        pattern = os.path.join(folder, "BlocksOfCode_*_formatted.txt")
        tags_folder = "../tags/"

        for filepath in glob.glob(pattern):
            match = re.search(r'BlocksOfCode_(.*?)_formatted\.txt', os.path.basename(filepath))
            if not match:
                continue
            repo = match.group(1)
            tag_filename = f"{repo}.txt"
            tag_filepath = os.path.join(tags_folder, tag_filename)
            if not fileCheck(filepath):
                try:
                    os.remove(filepath)
                except Exception as e:
                    print(f"Could not delete {filepath}: {e}")
                continue
            if os.path.exists(tag_filepath):
                print(f"Skipping {filepath} (already assessed: {tag_filepath})")
                try:
                    os.remove(filepath)
                except Exception as e:
                    print(f"Could not delete {filepath}: {e}")
                continue
            print(f"======= Processing {filepath} to {tag_filename} =========")

            snippet_ids, snippets = getCSVSnippets(filepath)
            getTags(snippets, snippet_ids, filename=tag_filepath)


            try:
                os.remove(filepath)
            except Exception as e:
                print(f"Could not delete {filepath}: {e}")
