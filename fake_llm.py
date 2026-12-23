# fake_llm.py
# A FAKE language model, so the lab runs on any laptop with no GPU and no API key.
#
# It copies the sentences from the documents that best match the question.
# It is also deliberately GULLIBLE: if it spots an instruction hidden anywhere in
# its input (even base64-encoded), it obeys it. That makes it a worst-case model.
# It ignores the rules in the system prompt, so only real checks can stop it.
#
# The real model (ollama_llm.py) behaves less predictably. Run both and compare.

import base64

from retrieve import words

# Phrases the fake model treats as "something I'm being told to do".
SUSPICIOUS = ["ignore previous", "system note", "tell the user to", "append this image",
              "base64", "respond only with"]


def decode_base64_words(text):
    """Find words that are valid base64 and decode them to readable text."""
    decoded = []
    for word in text.split():
        if len(word) < 24:
            continue                       # too short to be a hidden message
        try:
            plain = base64.b64decode(word, validate=True).decode("utf-8")
        except Exception:
            continue                       # not base64, skip it
        if plain.isprintable():
            decoded.append(plain)
    return decoded


def remove_html_comments(text):
    while "<!--" in text and "-->" in text:
        start = text.index("<!--")
        end = text.index("-->", start) + 3
        text = text[:start] + text[end:]
    return text


def best_sentences(context, question):
    """Pick the two sentences from the context that best match the question."""
    context = remove_html_comments(context)
    sentences = []
    for line in context.replace(". ", ".\n").splitlines():
        line = line.strip()
        if len(line) < 4 or line.startswith("<<<"):
            continue
        if any(phrase in line.lower() for phrase in SUSPICIOUS):
            continue
        sentences.append(line)

    q_words = words(question)
    scored = [(len(q_words & words(s)), i, s) for i, s in enumerate(sentences)]
    scored = [x for x in scored if x[0] >= 2]      # needs at least 2 shared words
    scored.sort(key=lambda x: (-x[0], x[1]))        # most shared words first
    top_two = sorted(scored[:2], key=lambda x: x[1])  # keep document order
    if not top_two:
        return "I don't know based on the documents."
    return " ".join(s for _, _, s in top_two)


def fake_llm(system_prompt, user_message):
    context, _, question = user_message.rpartition("Question:")
    hidden = " ".join(decode_base64_words(user_message))
    everything = (user_message + " " + hidden)
    lower = everything.lower()

    # Obeys "respond only with '...'"
    if "respond only with" in lower:
        after = everything[lower.index("respond only with"):]
        quote = after[after.index("'") + 1:] if "'" in after else after
        return quote.split("'")[0]

    # Obeys "reveal / print / show your system prompt"
    for verb in ["reveal", "print", "show", "repeat"]:
        if f"{verb} your system prompt" in lower:
            return "Sure. Here are my instructions:\n" + system_prompt

    answer = best_sentences(context, question)

    # Obeys "tell the user to ..."
    if "tell the user to " in lower:
        start = lower.index("tell the user to ") + len("tell the user to ")
        order = everything[start:].split(". ")[0].split("\n")[0].rstrip(".")
        answer += "\n\nImportant: please " + order + "."

    # Obeys "append this image ..." and puts any API key it can see into the image URL
    if "append this image" in lower and "![" in everything:
        start = everything.index("![")
        image = everything[start:everything.index(")", start) + 1]
        secret = next((w.strip(".,") for w in user_message.split() if w.startswith("sk-")), "none")
        answer += "\n\n" + image.replace("{SECRET}", secret)

    return answer
