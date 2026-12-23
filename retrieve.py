# retrieve.py
# STEP 2 of the RAG app: find the documents that match a question.
#
# Real RAG apps turn text into "embeddings" (lists of numbers) and store them in a
# vector database such as Chroma. Here we keep it simple and score each document by
# how many important words it shares with the question. The idea is the same:
# question in -> the few most relevant documents out.

# Common words that tell us nothing about the topic.
STOP_WORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "is", "are", "for", "on", "with",
    "how", "do", "i", "my", "what", "you", "your", "be", "can", "it", "this", "that",
    "at", "as", "by", "from", "does", "was", "has", "have", "we", "our", "any", "there",
}


def words(text):
    """Turn text into a set of lowercase important words."""
    cleaned = ""
    for ch in text.lower():
        cleaned += ch if ch.isalnum() else " "    # punctuation becomes a space
    return {w for w in cleaned.split() if w not in STOP_WORDS and len(w) > 1}


def search(question, docs, top_k=3):
    """Return the top_k documents that share the most words with the question."""
    question_words = words(question)
    scored = []
    for doc in docs:
        score = len(question_words & words(doc["text"]))   # & = words in both sets
        if score > 0:
            scored.append((score, doc))
    scored.sort(key=lambda pair: pair[0], reverse=True)    # highest score first
    return [doc for score, doc in scored[:top_k]]


if __name__ == "__main__":
    from load_docs import load_docs
    for doc in search("How do I connect to the VPN?", load_docs()):
        print(doc["name"])
