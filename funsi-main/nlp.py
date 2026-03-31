import os
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.stem import WordNetLemmatizer
import spacy_universal_sentence_encoder

stop_words = set(stopwords.words("english"))
stemmer = PorterStemmer()
lemmatizer = WordNetLemmatizer()

os.environ["NLTK_DATA"] = os.environ.get("NLTK_DATA", os.path.expanduser("~/nltk_data"))
nltk.data.path.append(os.environ["NLTK_DATA"])
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
nlp = spacy_universal_sentence_encoder.load_model('en_use_lg')


def clear_tags(tags):
    clear_tags = []
    for tag in tags:
        tag = tag.replace("*", "").replace("-", "")
        words = word_tokenize(tag)
        filtered_list = [word for word in words if word.casefold() not in stop_words]
        stemmed_words = [stemmer.stem(word) for word in filtered_list]
        lemmatized_words = [lemmatizer.lemmatize(word) for word in stemmed_words]
        clear_tag = ' '.join(lemmatized_words)
        clear_tags.append(clear_tag)

    return clear_tags

def tag_similarity(tag_1, tag_2):
    doc_1 = nlp(tag_1)
    doc_2 = nlp(tag_2)
    return doc_1.similarity(doc_2)

def calculate_similarity_percentage(tags_1, tags_2, similarity_threshold=0.4):
    tags_1 = set(tags_1)
    tags_2 = set(tags_2)
    intersection = 0
    union = len(tags_1.union(tags_2))

    for tag1 in tags_1:
        for tag2 in tags_2:
            similarity = tag_similarity(tag1, tag2)
            if similarity >= similarity_threshold:
                intersection += 1
                break

    iou_score = intersection / union if union > 0 else 0.0
    return iou_score
