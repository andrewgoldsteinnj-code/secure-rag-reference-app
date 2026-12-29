"""Command line.

  python -m securerag ask --user dana "How do I install the VPN update?"
  python -m securerag ask --user dana --no-defenses "How do I install the VPN update?"
  python -m securerag ask --model ollama "..."     # needs Ollama running locally
  python -m securerag report                        # rewrite results/attack-report.md
  python -m securerag run-model                     # all attacks against llama3.2 via Ollama
"""
from __future__ import annotations

import argparse
import sys

from .app import Defenses, HelpDeskAssistant
from .corpus import USERS
from .model import OllamaModel, ScriptedModel
from .report import write


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="securerag")
    sub = p.add_subparsers(dest="cmd", required=True)
    ask = sub.add_parser("ask", help="ask Help Desk Assistant a question")
    ask.add_argument("question")
    ask.add_argument("--user", choices=sorted(USERS), default="dana")
    ask.add_argument("--no-defenses", action="store_true")
    ask.add_argument("--model", choices=["scripted", "ollama"], default="scripted")
    ask.add_argument("--ollama-model", default="llama3.2")
    sub.add_parser("report", help="rewrite results/attack-report.md")
    rm = sub.add_parser("run-model", help="run every attack against a local Ollama model and write a dated report")
    rm.add_argument("--ollama-model", default="llama3.2")
    args = p.parse_args(argv)

    if args.cmd == "run-model":
        import json
        import urllib.request

        from .model_run import run_report

        with urllib.request.urlopen("http://127.0.0.1:11434/api/version", timeout=10) as r:  # noqa: S310
            version = json.loads(r.read())["version"]
        print(f"wrote {run_report(OllamaModel(args.ollama_model), version)}")
        return 0
    if args.cmd == "report":
        print(f"wrote {write()}")
        return 0
    model = OllamaModel(args.ollama_model) if args.model == "ollama" else ScriptedModel()
    bot = HelpDeskAssistant(Defenses.none() if args.no_defenses else Defenses(), model=model)
    answer = bot.ask(USERS[args.user], args.question)
    print(answer.text)
    if answer.removed_links:
        print(f"\n(link filter removed: {answer.removed_links})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
