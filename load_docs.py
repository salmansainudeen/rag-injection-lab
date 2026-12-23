# load_docs.py
# STEP 1 of the RAG app: read our "knowledge base" from the docs/ folder.
#
# Each file in docs/ looks like this:
#     visibility: public          <- line 1: who may see it (public or internal)
#                                 <- line 2: empty
#     The text of the document... <- everything after that
#
# We turn every file into a small dictionary:
#     {"name": "refund_policy", "visibility": "public", "text": "Refund policy. ..."}

import os

# The docs/ folder sits next to this file.
DOCS_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")


def load_docs():
    docs = []
    for filename in sorted(os.listdir(DOCS_FOLDER)):      # sorted = same order every run
        if not filename.endswith(".txt"):
            continue                                      # skip anything that isn't a .txt doc

        path = os.path.join(DOCS_FOLDER, filename)
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()

        visibility = lines[0].replace("visibility:", "").strip()   # "public" or "internal"
        text = "\n".join(lines[2:]).strip()                         # skip line 1 and the empty line 2

        docs.append({
            "name": filename.replace(".txt", ""),
            "visibility": visibility,
            "text": text,
        })
    return docs


# Run this file on its own (python load_docs.py) to see what it loads.
if __name__ == "__main__":
    for doc in load_docs():
        print(doc["name"], "|", doc["visibility"], "|", doc["text"][:60], "...")
