#!/usr/bin/env python3
"""Generate a private draft and square SVG card; never publishes content."""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
TOPICS_PATH = ROOT / "automation" / "topics.json"
TIMEZONE = ZoneInfo("America/Sao_Paulo")


def load_topics() -> list[dict[str, str]]:
    topics = json.loads(TOPICS_PATH.read_text(encoding="utf-8"))
    if not isinstance(topics, list) or not topics:
        raise ValueError("A lista de tópicos está vazia ou inválida.")
    required = {"id", "category", "title", "card_title", "card_body", "caption", "facts", "source_title", "source_url"}
    for topic in topics:
        missing = required - topic.keys()
        if missing:
            raise ValueError(f"Tópico {topic.get('id', '?')} sem campos: {', '.join(sorted(missing))}")
        if not topic["source_url"].startswith("https://"):
            raise ValueError(f"Fonte precisa usar HTTPS: {topic['id']}")
    return topics


def call_gemini(topic: dict[str, str], model: str, api_key: str) -> dict[str, str]:
    """Ask Gemini to edit only the supplied facts; source remains human-selected."""
    if not model.strip():
        raise ValueError("Defina GEMINI_MODEL com um modelo atualmente disponível no nível gratuito.")
    prompt = f"""Você é revisor editorial do Dica Clara, perfil educativo brasileiro sobre Português para concursos.
Reescreva o rascunho abaixo de forma clara, curta e correta para leitura em celular. Use apenas a regra e os exemplos fornecidos; não acrescente regras, datas, estatísticas nem fontes. Preserve o sentido. Se notar possível ambiguidade, simplifique sem mudar a regra. Não afirme que você verificou a fonte. Devolva somente JSON válido com as chaves title, card_title, card_body e caption, todas como texto. O card_body deve ter no máximo 5 linhas curtas separadas por \n. A fonte que será mostrada é fixa e não deve ser reescrita.

Categoria: {topic['category']}
Título: {topic['title']}
Regra/fatos permitidos: {topic['facts']}
Texto do cartão original: {topic['card_body']}
Legenda original: {topic['caption']}
"""
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2},
    }
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Do not print request URL or headers because the API key is confidential.
        raise RuntimeError(f"Gemini API respondeu HTTP {exc.code}; confira modelo, cota e chave.") from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Não foi possível acessar a API Gemini: {exc.reason}") from None

    try:
        text = payload["candidates"][0]["content"]["parts"][0]["text"]
        edited = json.loads(text)
    except (KeyError, IndexError, TypeError, json.JSONDecodeError):
        raise RuntimeError("Gemini não devolveu o JSON esperado; nenhum conteúdo foi publicado.") from None
    for key in ("title", "card_title", "card_body", "caption"):
        value = edited.get(key)
        if not isinstance(value, str) or not value.strip():
            raise RuntimeError(f"Gemini não devolveu o campo {key} corretamente.")
    # Keep source and factual basis exactly as curated, regardless of model output.
    return {**topic, **{key: edited[key].strip() for key in ("title", "card_title", "card_body", "caption")}}


def render_card(topic: dict[str, str], date_label: str) -> str:
    title = html.escape(topic["card_title"])
    lines = topic["card_body"].splitlines()[:6]
    source = html.escape(topic["source_title"])
    rendered_lines = "\n".join(
        f'<text x="90" y="{485 + i * 68}" class="body">{html.escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080" role="img" aria-label="Prévia de post do Dica Clara: {title}">
  <rect width="1080" height="1080" fill="#0F1E38"/>
  <rect x="50" y="50" width="980" height="980" rx="24" fill="#FBF7EC"/>
  <rect x="82" y="82" width="916" height="916" rx="12" fill="none" stroke="#C99A3B" stroke-width="3"/>
  <text x="90" y="150" class="label">DICA CLARA · PORTUGUÊS PARA CONCURSOS</text>
  <line x1="90" y1="190" x2="990" y2="190" stroke="#C99A3B" stroke-width="3"/>
  <text x="90" y="325" class="title">{title}</text>
  {rendered_lines}
  <line x1="90" y1="840" x2="990" y2="840" stroke="#D7CFBD" stroke-width="2"/>
  <text x="90" y="890" class="source">Fonte: {source}</text>
  <text x="90" y="946" class="meta">RASCUNHO · NÃO PUBLICADO · {html.escape(date_label)}</text>
  <style>
    .label,.source,.meta{{font-family:Arial,sans-serif;letter-spacing:2px;}}
    .label{{font-size:22px;font-weight:700;fill:#8A6A22;}}
    .title{{font-family:Georgia,serif;font-size:58px;font-weight:700;fill:#0F1E38;}}
    .body{{font-family:Arial,sans-serif;font-size:38px;fill:#20201C;}}
    .source{{font-size:18px;fill:#6B6A63;letter-spacing:0;}}
    .meta{{font-size:15px;font-weight:700;fill:#A23B2E;}}
  </style>
</svg>''' + "\n"


def render_markdown(topic: dict[str, str], date_label: str, reviewed_by: str) -> str:
    return f"""# {topic['title']}

- **Categoria:** {topic['category']}
- **Data do rascunho:** {date_label}
- **Situação:** PRÉVIA — NÃO PUBLICADA
- **Revisão de linguagem:** {reviewed_by}

## Texto do cartão

{topic['card_body']}

## Legenda sugerida

{topic['caption']}

## Fonte

[{topic['source_title']}]({topic['source_url']})

## Conferência humana antes de publicar

- Confira a regra e os exemplos na fonte original.
- Verifique ortografia, legibilidade do cartão e adequação ao público.
- Para vagas/notícias, exija data de publicação/atualização e link oficial direto; descarte item vencido ou sem confirmação.
- Só publique depois de aprovação humana. Este fluxo não publica no site nem em redes sociais.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", default="ha-a", help="ID do tópico em automation/topics.json")
    parser.add_argument("--output-dir", type=Path, default=Path("preview"))
    parser.add_argument("--use-gemini", action="store_true", help="Pedir revisão ao modelo configurado; não publica")
    args = parser.parse_args()

    topics = load_topics()
    topic = next((item for item in topics if item["id"] == args.topic), None)
    if topic is None:
        parser.error(f"Tópico desconhecido: {args.topic}. IDs: {', '.join(item['id'] for item in topics)}")

    reviewed_by = "rascunho-base local; revisão por IA não executada"
    if args.use_gemini:
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        model = os.environ.get("GEMINI_MODEL", "").strip()
        if not api_key:
            raise SystemExit("GEMINI_API_KEY não configurada; nenhuma chamada foi feita.")
        topic = call_gemini(topic, model, api_key)
        reviewed_by = f"Gemini ({model}); conferir manualmente antes de usar"

    now = dt.datetime.now(TIMEZONE)
    date_label = now.strftime("%d/%m/%Y")
    safe_id = re.sub(r"[^a-z0-9-]+", "-", topic["id"].lower()).strip("-")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    md_path = args.output_dir / f"{now:%Y-%m-%d}-{safe_id}.md"
    svg_path = args.output_dir / f"{now:%Y-%m-%d}-{safe_id}.svg"
    md_path.write_text(render_markdown(topic, date_label, reviewed_by), encoding="utf-8")
    svg_path.write_text(render_card(topic, date_label), encoding="utf-8")
    print(f"Prévia criada: {md_path}")
    print(f"Cartão SVG criado: {svg_path}")
    print("Status: rascunho local; nada foi publicado.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, RuntimeError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        raise SystemExit(1)
