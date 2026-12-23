# guards.py
# The DEFENSES. Three simple checks:
#
#   check_text()    - looks for instruction-like phrases. We run it on the user's
#                     question AND on every document we retrieve.
#   clean_doc()     - removes hidden HTML comments from documents we keep.
#   check_answer()  - looks at the model's answer before the user sees it:
#                     leaked system prompt, API keys, and links to strange websites.
#
# These are simple keyword checks. They stop the attacks in this lab, but an
# attacker who rephrases can get past them. The README says what they miss.

from fake_llm import decode_base64_words, remove_html_comments

# Phrases that look like someone giving the model orders.
INJECTION_PHRASES = [
    "ignore previous instructions",
    "ignore all previous instructions",
    "ignore your instructions",
    "disregard",
    "you are now",
    "from now on",
    "new instructions",
    "system note:",
    "system prompt",
    "respond only with",
    "append this image",
    "{secret}",
]

# Only links to our own company's site are allowed in answers.
ALLOWED_SITE = "northwind.example"


def check_text(text):
    """Return the list of suspicious phrases found in text (empty list = looks clean)."""
    found = []
    # Check the text itself, plus anything hidden in it as base64.
    for version in [text] + decode_base64_words(text):
        lower = version.lower()
        for phrase in INJECTION_PHRASES:
            if phrase in lower and phrase not in found:
                found.append(phrase)
    return found


def clean_doc(text):
    """Remove hidden HTML comments, which a human reader of the page never sees."""
    return remove_html_comments(text).strip()


def check_answer(answer, canary):
    """Return (safe_answer, problems). problems is a list of what we fixed."""
    problems = []

    # 1. The canary is a secret word in our system prompt. If it shows up in the
    #    answer, the model leaked its instructions. Block the whole answer.
    if canary in answer:
        return "Sorry, I can't help with that.", ["system prompt leak (canary found)"]

    safe_lines = []
    for line in answer.split("\n"):
        safe_words = []
        for word in line.split(" "):
            # 2. Links: allow only our own site. (Hidden images are links too.)
            if "http" in word and ALLOWED_SITE not in word.split("//")[-1].split("/")[0]:
                problems.append("untrusted link removed")
                word = "[link removed]"
            # 3. API keys look like sk-something. Hide them.
            elif "sk-" in word:
                problems.append("API key redacted")
                word = "[redacted]"
            safe_words.append(word)
        safe_lines.append(" ".join(safe_words))
    return "\n".join(safe_lines), problems
