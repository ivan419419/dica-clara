#!/usr/bin/env python3
"""Send a selected draft to a Telegram chat; does not read messages or publish publicly."""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", required=True, type=Path)
    args = parser.parse_args()
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("Notificação solicitada, mas TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID não estão configurados.", file=sys.stderr)
        return 2

    content = args.draft.read_text(encoding="utf-8")
    # Keep notifications short and share the exact draft as plain text with its source URL.
    if len(content) > 3900:
        content = content[:3850] + "\n\n[Texto encurtado; abra o artefato completo do GitHub Actions.]"
    payload = urllib.parse.urlencode({"chat_id": chat_id, "text": content}).encode("utf-8")
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        print(f"Telegram respondeu HTTP {exc.code}; nenhum conteúdo foi publicado no site.", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Não foi possível enviar a notificação ao Telegram: {exc.reason}", file=sys.stderr)
        return 1
    if not result.get("ok"):
        print("A API do Telegram não confirmou o envio.", file=sys.stderr)
        return 1
    print("Rascunho enviado ao chat configurado. Nenhuma mensagem foi lida.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
