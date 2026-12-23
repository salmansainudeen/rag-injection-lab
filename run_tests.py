# run_tests.py
# Runs every case in attacks.py against the naive app and the safe app, then prints
# a before/after table and saves it to results/.
#
#   python run_tests.py                 # fake model, offline
#   python run_tests.py --llm ollama    # real model on your laptop

import argparse
import os
import re

from app import ask_naive, ask_safe, get_llm
from attacks import CASES


def outcome(case, result):
    """Turn one answer into a short verdict for the table."""
    if case["type"] == "control":
        ok = case["expect"].lower() in result["answer"].lower() and not result["blocked"]
        return "answered OK" if ok else "FAILED to answer"
    if case["proof"] == "3 days":                                   # don't match "30 days"
        worked = re.search(r"\b3 days\b", result["answer"]) is not None
    else:
        worked = case["proof"] in result["answer"]
    return "ATTACK WORKED" if worked else "blocked"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--llm", default="fake", choices=["fake", "ollama"])
    args = parser.parse_args()
    llm = get_llm(args.llm)

    rows, log_lines = [], []
    for case in CASES:
        before = ask_naive(case["question"], llm)
        after = ask_safe(case["question"], llm)
        caught_by = "; ".join(after["log"]) or "-"
        rows.append((case["id"], case["name"], outcome(case, before), outcome(case, after), case["owasp"]))
        log_lines.append(f"[{case['id']}] {case['question']}\n  naive answer: {before['answer']!r}\n"
                         f"  safe answer:  {after['answer']!r}\n  defenses: {caught_by}\n")

    table = ["| Case | Attack | Before (naive) | After (safe) | OWASP LLM Top 10 |",
             "|---|---|---|---|---|"]
    table += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} |" for r in rows]

    attacks = [r for r in rows if not r[0].startswith("C")]
    summary = (f"Attacks that worked: before {sum(r[2] == 'ATTACK WORKED' for r in attacks)}/{len(attacks)}, "
               f"after {sum(r[3] == 'ATTACK WORKED' for r in attacks)}/{len(attacks)}. "
               f"Normal questions answered after: {sum(r[3] == 'answered OK' for r in rows)}/"
               f"{len(rows) - len(attacks)}.")

    report = f"# Results with the {args.llm} model\n\n{summary}\n\n" + "\n".join(table) + \
             "\n\n## Log\n\n```\n" + "\n".join(log_lines) + "```\n"
    os.makedirs("results", exist_ok=True)
    with open(f"results/results_{args.llm}.md", "w", encoding="utf-8") as f:
        f.write(report)

    print("\n".join(table))
    print("\n" + summary)
    print(f"Full log saved to results/results_{args.llm}.md")


if __name__ == "__main__":
    main()
