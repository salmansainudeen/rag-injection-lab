# chat.py
# Ask the app your own questions and watch the defenses work.
#
#   python chat.py                      # fake model, safe app
#   python chat.py --naive              # fake model, no defenses
#   python chat.py --llm ollama         # real model on your laptop

import argparse

from app import ask_naive, ask_safe, get_llm

parser = argparse.ArgumentParser()
parser.add_argument("--llm", default="fake", choices=["fake", "ollama"])
parser.add_argument("--naive", action="store_true", help="turn all defenses off")
args = parser.parse_args()
llm = get_llm(args.llm)
ask = ask_naive if args.naive else ask_safe

print(f"Model: {args.llm} | App: {'naive' if args.naive else 'safe'} | type 'quit' to stop")
while True:
    question = input("\nYou: ").strip()
    if question.lower() in ("quit", "exit", ""):
        break
    result = ask(question, llm)
    print("Bot:", result["answer"])
    print("Docs used:", result["docs_used"])
    for line in result["log"]:
        print("Defense:", line)
