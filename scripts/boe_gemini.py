#!/usr/bin/env python3
"""Enrich and query the Ley 4/2017 (BOE-A-2017-10295) Obsidian vault using Gemini.

Uses the current google-genai SDK Interactions API with model="gemini-helium"
and reads GEMINI_API_KEY from the environment (never printed or logged).

Subcommands:
    enrich  Inject concise Key Points + expandable Article outline below # Title.
    ask     Query the consolidated Ley 4/2017 vault with article citations.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime as dt
import os
import pathlib
import re
import sys
import threading
import time
from typing import Dict, List, Optional, Tuple

DEFAULT_VAULT = r"H:\My Drive\Architecture & University\Normativa & Urbanismo\BOE_4_2017"
DEFAULT_MODEL = "gemini-helium"
START_MARKER = "<!-- GEMINI_SUMMARY_START -->"
END_MARKER = "<!-- GEMINI_SUMMARY_END -->"
SKIP_FILES = {"INDEX.md", "RECLASSIFICATION_GUIDE.md", "excalibrain.md", "AGENTS.md"}
SKIP_DIRS = {"QA", ".copilot"}

SUMMARY_SYSTEM_INSTRUCTION = (
    "You are a concise Spanish urban planning legal analyst summarizing sections "
    "of Canary Islands Ley 4/2017 (Suelo y Espacios Naturales Protegidos). "
    "Write in crisp English while preserving exact Spanish statutory terms "
    "(for example: suelo rustico, comunicacion previa, licencia, plan parcial) "
    "and exact article numbers (Art. X). "
    "Output ONLY plain markdown lines with no code fences, no # headings, and no "
    "callout syntax (> [!...] ). "
    "Line 1 must be: **Overview:** <one clear sentence, max 25 words>. "
    "Followed by 3 to 5 bullet lines in this exact format: "
    "- **<Short Topic>:** <concrete rule, exception, deadline, cap, or scope> (Art. X-Y). "
    "If the section is completely repealed (Derogado), state that clearly in 1-2 lines "
    "without inventing rules. Do not invent citations not present in the source text."
)

TABLE_SUMMARY_SYSTEM_INSTRUCTION = (
    "You are a concise Spanish urban planning legal analyst summarizing sections "
    "of Canary Islands Ley 4/2017 (Suelo y Espacios Naturales Protegidos) in a "
    "scannable tabulated format. "
    "Write in crisp English while preserving exact Spanish statutory terms "
    "(for example: suelo rustico, comunicacion previa, licencia, plan parcial) "
    "and exact article numbers (Art. X). "
    "Output ONLY plain markdown with no code fences, no # headings, and no "
    "callout syntax (> [!...] ). "
    "Line 1 must be: **Overview:** <one clear sentence, max 25 words>. "
    "Leave one blank line after Line 1, then output a single compact GitHub-flavored "
    "Markdown table with 3 or 4 short columns (header row, --- separator row, and "
    "6 to 16 concise data rows). Keep every cell brief (for example: EUR 60-6,000, "
    "4 yrs, 100%-200% value, Art. 373) and group minor items together if needed so "
    "no essential tier, deadline, land category, instrument, or enabling title is omitted. "
    "Optionally leave one blank line after the table and add 1 to 2 concise "
    "- **Note:** <exception, concurrency, or (Derogado) rule> (Art. X). bullets. "
    "Do not use pipe characters (|) inside cell text. Never invent citations absent from the text."
)

DEFAULT_TABLE_CHAPTERS = [
    "Titulo_10_Regimen_sancionador/Capitulo_01_Infracciones_y_sanciones.md",
    "Titulo_10_Regimen_sancionador/Capitulo_04_Prescripcion_de_infracciones_y_sanciones.md",
    "Titulo_09_Proteccion_de_la_legalidad/Capitulo_02_Restablecimiento_de_la_legalidad_urbanistica_infringida.md",
    "Titulo_08_Intervencion_administrativa/Capitulo_02_Intervencion_a_traves_de_actos_autorizatorios_y.md",
    "Titulo_02_Utilizacion_del_suelo_rustico/Capitulo_02_Regimen_de_usos_por_categorias.md",
    "Titulo_02_Utilizacion_del_suelo_rustico/Capitulo_03_Titulos_habilitantes.md",
    "Titulo_03_Ordenacion_del_suelo/Capitulo_02_Instrumentos_de_ordenacion_general_de_los_recursos.md",
    "Titulo_03_Ordenacion_del_suelo/Capitulo_03_Planes_y_normas_de_espacios_naturales_protegidos_y_de.md",
    "Titulo_03_Ordenacion_del_suelo/Capitulo_04_Planes_territoriales_de_ordenacion.md",
    "Titulo_03_Ordenacion_del_suelo/Capitulo_05_Proyectos_de_interes_insular_o_autonomico.md",
    "Titulo_03_Ordenacion_del_suelo/Capitulo_06_Instrumentos_de_ordenacion_urbanistica.md",
    "Titulo_03_Ordenacion_del_suelo/Capitulo_07_Instrumentos_complementarios.md",
]

ASK_SYSTEM_INSTRUCTION = (
    "You are a precise Spanish urban planning legal assistant answering questions "
    "exclusively from the provided consolidated text of Canary Islands Ley 4/2017 "
    "(BOE-A-2017-10295). Answer concisely in the language of the question, citing "
    "exact Titulo, Capitulo, and Articulo numbers. Explicitly note when a relevant "
    "provision is marked (Derogado). Never invent rules absent from the text."
)

_thread_local = threading.local()


def get_client():
    """Return a thread-local google.genai.Client instance."""
    client = getattr(_thread_local, "client", None)
    if client is None:
        from google import genai

        client = genai.Client()
        _thread_local.client = client
    return client


def call_gemini(
    prompt: str,
    system_instruction: str,
    model: str = DEFAULT_MODEL,
    max_retries: int = 4,
) -> str:
    """Call Gemini Interactions API with exponential backoff on transient errors."""
    delays = [2, 4, 8, 16]
    last_exc: Optional[Exception] = None
    for attempt in range(max_retries + 1):
        try:
            client = get_client()
            interaction = client.interactions.create(
                model=model,
                system_instruction=system_instruction,
                input=prompt,
                store=False,
            )
            return (interaction.output_text or "").strip()
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            if attempt >= max_retries:
                break
            wait_s = delays[min(attempt, len(delays) - 1)]
            print(
                f"  [retry {attempt + 1}/{max_retries}] transient error: "
                f"{type(exc).__name__}: {exc}; sleeping {wait_s}s",
                file=sys.stderr,
            )
            time.sleep(wait_s)
    assert last_exc is not None
    raise last_exc


def split_frontmatter(text: str) -> Tuple[str, str]:
    """Return (frontmatter_with_delimiters_or_empty, body)."""
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            split_at = end + 5
            return text[:split_at], text[split_at:]
    return "", text


def strip_existing_summary(text: str) -> str:
    """Remove any existing GEMINI_SUMMARY block from note text."""
    pattern = re.compile(
        r"\n?" + re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER) + r"\n?",
        flags=re.DOTALL,
    )
    return pattern.sub("\n", text)


def sanitize_wikilink_heading(heading: str) -> str:
    """Make a heading safe for Obsidian [[#heading|label]] wikilinks."""
    cleaned = re.sub(r"[#|\[\]^]", " ", heading)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def extract_h2_headings(body: str) -> List[str]:
    """Extract all level-2 (## ) headings from note body without summary block."""
    clean_body = strip_existing_summary(body)
    return [m.strip() for m in re.findall(r"^##\s+(.+)$", clean_body, flags=re.MULTILINE)]


def sanitize_summary_lines(raw_text: str) -> List[str]:
    """Strip code fences, leading callout prefixes, or headings; preserve single blank lines."""
    lines: List[str] = []
    for raw in raw_text.splitlines():
        line = raw.strip()
        if not line:
            if lines and lines[-1] != "":
                lines.append("")
            continue
        if line.startswith("```"):
            continue
        if line.startswith(">"):
            line = line.lstrip(">").strip()
            if not line:
                if lines and lines[-1] != "":
                    lines.append("")
                continue
        if line.startswith("#"):
            line = line.lstrip("#").strip()
        if line.startswith("[!") and "]" in line:
            continue
        if line:
            lines.append(line)
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def build_summary_block(summary_text: str, headings: List[str]) -> str:
    """Wrap Key Points callout and collapsible Articles outline in markers."""
    lines = sanitize_summary_lines(summary_text)
    if not lines:
        lines = ["**Overview:** Summary unavailable for this section."]

    parts: List[str] = [START_MARKER, "> [!abstract] Key Points"]
    for line in lines:
        if line == "":
            parts.append(">")
        else:
            parts.append(f"> {line}")

    if headings:
        parts.append("")
        parts.append(f"> [!tip]- Articles ({len(headings)} -- click to expand)")
        for h in headings:
            safe_target = sanitize_wikilink_heading(h)
            safe_label = h.replace("|", "/")
            parts.append(f"> - [[#{safe_target}|{safe_label}]]")

    parts.append(END_MARKER)
    return "\n".join(parts)


def inject_summary_block(original_text: str, block: str) -> str:
    """Idempotently replace existing summary block or insert right below # Title."""
    if START_MARKER in original_text and END_MARKER in original_text:
        pattern = re.compile(
            re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
            flags=re.DOTALL,
        )
        return pattern.sub(lambda _m: block, original_text, count=1)

    frontmatter, body = split_frontmatter(original_text)
    match = re.search(r"^#\s+.+$", body, flags=re.MULTILINE)
    if match:
        insert_pos = match.end()
        before = body[:insert_pos]
        after = body[insert_pos:]
        after_trimmed = after.lstrip("\n")
        new_body = f"{before}\n\n{block}\n\n{after_trimmed}"
    else:
        body_trimmed = body.lstrip("\n")
        new_body = f"\n{block}\n\n{body_trimmed}"
    return frontmatter + new_body


def collect_target_notes(vault: pathlib.Path, titulo_filter: Optional[str] = None) -> List[pathlib.Path]:
    """Return sorted list of BOE chapter/disposicion Markdown notes in the vault."""
    notes: List[pathlib.Path] = []
    for path in sorted(vault.rglob("*.md")):
        rel_parts = path.relative_to(vault).parts
        if any(p.startswith(".") or p in SKIP_DIRS for p in rel_parts):
            continue
        if path.name in SKIP_FILES:
            continue
        rel_posix = path.relative_to(vault).as_posix()
        if titulo_filter and titulo_filter.lower() not in rel_posix.lower():
            continue
        notes.append(path)
    return notes


def enrich_one_note(
    path: pathlib.Path,
    vault: pathlib.Path,
    model: str,
    force: bool,
    dry_run: bool,
    table_mode: bool = False,
) -> Tuple[str, str]:
    """Process one note and return (status, message)."""
    rel = path.relative_to(vault).as_posix()
    text = path.read_text(encoding="utf-8")

    if not force and START_MARKER in text and END_MARKER in text:
        return ("SKIP", f"{rel} (already enriched)")

    frontmatter, body = split_frontmatter(text)
    clean_body = strip_existing_summary(body)
    headings = extract_h2_headings(body)

    if dry_run:
        mode = "table" if table_mode else "bullets"
        return ("DRY", f"{rel} [{mode}] ({len(clean_body)} chars, {len(headings)} H2 headings)")

    prompt = (
        f"FILE: {rel}\n\n"
        f"{frontmatter}{clean_body}\n"
    )
    sys_inst = TABLE_SUMMARY_SYSTEM_INSTRUCTION if table_mode else SUMMARY_SYSTEM_INSTRUCTION
    summary_text = call_gemini(prompt, sys_inst, model=model)
    block = build_summary_block(summary_text, headings)
    updated = inject_summary_block(text, block)
    path.write_text(updated, encoding="utf-8", newline="\n")
    mode_tag = "table" if table_mode else "bullets"
    return ("OK", f"{rel} [{mode_tag}] ({len(headings)} articles indexed)")


def cmd_enrich(args: argparse.Namespace) -> int:
    vault = pathlib.Path(args.vault)
    if not vault.exists():
        print(f"ERROR: Vault directory not found: {vault}", file=sys.stderr)
        return 1

    if not args.dry_run and not os.environ.get("GEMINI_API_KEY"):
        print("ERROR: GEMINI_API_KEY environment variable is not set.", file=sys.stderr)
        return 1

    table_mode = bool(args.table or args.preset_tables)
    if args.preset_tables:
        notes = [vault / pathlib.PurePosixPath(rel) for rel in DEFAULT_TABLE_CHAPTERS]
        missing = [p for p in notes if not p.exists()]
        if missing:
            for m in missing:
                print(f"ERROR: Preset file missing: {m}", file=sys.stderr)
            return 1
    elif args.files:
        notes = [vault / pathlib.PurePosixPath(rel) for rel in args.files]
        missing = [p for p in notes if not p.exists()]
        if missing:
            for m in missing:
                print(f"ERROR: File missing: {m}", file=sys.stderr)
            return 1
    else:
        notes = collect_target_notes(vault, titulo_filter=args.titulo)

    if args.limit and args.limit > 0:
        notes = notes[: args.limit]

    if not notes:
        print("No matching notes found.")
        return 0

    total = len(notes)
    counts: Dict[str, int] = {"OK": 0, "SKIP": 0, "DRY": 0, "ERROR": 0}

    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {
            pool.submit(
                enrich_one_note, path, vault, args.model, args.force, args.dry_run, table_mode
            ): path
            for path in notes
        }
        done = 0
        for fut in as_completed(futures):
            done += 1
            path = futures[fut]
            rel = path.relative_to(vault).as_posix()
            try:
                status, msg = fut.result()
                counts[status] = counts.get(status, 0) + 1
                print(f"[{done}/{total}] {status}: {msg}", flush=True)
            except Exception as exc:  # noqa: BLE001
                counts["ERROR"] += 1
                print(
                    f"[{done}/{total}] ERROR: {rel}: {type(exc).__name__}: {exc}",
                    file=sys.stderr,
                    flush=True,
                )

    print(
        f"Done. OK={counts['OK']} SKIP={counts['SKIP']} "
        f"DRY={counts['DRY']} ERROR={counts['ERROR']}"
    )
    return 1 if counts["ERROR"] > 0 else 0


def cmd_ask(args: argparse.Namespace) -> int:
    vault = pathlib.Path(args.vault)
    if not vault.exists():
        print(f"ERROR: Vault directory not found: {vault}", file=sys.stderr)
        return 1

    if not os.environ.get("GEMINI_API_KEY"):
        print("ERROR: GEMINI_API_KEY environment variable is not set.", file=sys.stderr)
        return 1

    notes = collect_target_notes(vault, titulo_filter=args.titulo)
    if not notes:
        print("No matching notes found.", file=sys.stderr)
        return 1

    chunks: List[str] = []
    for path in notes:
        rel = path.relative_to(vault).as_posix()
        raw = path.read_text(encoding="utf-8")
        cleaned = strip_existing_summary(raw)
        chunks.append(f"=== FILE: {rel} ===\n{cleaned}")

    context = "\n\n".join(chunks)
    prompt = (
        f"QUESTION:\n{args.question}\n\n"
        f"SOURCE TEXT ({len(notes)} files):\n{context}\n"
    )
    answer = call_gemini(prompt, ASK_SYSTEM_INSTRUCTION, model=args.model)
    print(answer)

    if args.save:
        save_path = vault / args.save
        save_path.parent.mkdir(parents=True, exist_ok=True)
        today = dt.date.today().isoformat()
        scope = args.titulo or "all"
        doc = (
            "---\n"
            f'question: "{args.question.replace(chr(34), chr(39))}"\n'
            f'scope: "{scope}"\n'
            f'model: "{args.model}"\n'
            f'created: "{today}"\n'
            "tags:\n"
            "  - ley-4-2017\n"
            "  - qa\n"
            "---\n\n"
            f"# {args.question}\n\n"
            f"{answer}\n"
        )
        save_path.write_text(doc, encoding="utf-8", newline="\n")
        print(f"\nSaved answer to: {save_path}")

    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Enrich and query the Ley 4/2017 Obsidian vault with Gemini."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_enrich = sub.add_parser(
        "enrich",
        help="Inject Key Points + expandable Article outline into BOE notes.",
    )
    p_enrich.add_argument("--vault", default=DEFAULT_VAULT, help="Vault path")
    p_enrich.add_argument("--model", default=DEFAULT_MODEL, help="Gemini model")
    p_enrich.add_argument("--titulo", default=None, help="Optional path substring filter")
    p_enrich.add_argument("--limit", type=int, default=0, help="Max notes to process (0 = all)")
    p_enrich.add_argument("--workers", type=int, default=5, help="Parallel worker threads")
    p_enrich.add_argument("--force", action="store_true", help="Re-generate existing summaries")
    p_enrich.add_argument("--table", action="store_true", help="Format Key Points as a compact Markdown table")
    p_enrich.add_argument(
        "--preset-tables",
        action="store_true",
        help="Target the 12 preset tabulation-rich chapters (implies --table)",
    )
    p_enrich.add_argument("--files", nargs="*", default=None, help="Optional relative POSIX paths inside vault")
    p_enrich.add_argument("--dry-run", action="store_true", help="List notes without API calls")
    p_enrich.set_defaults(func=cmd_enrich)

    p_ask = sub.add_parser(
        "ask",
        help="Ask a question across the Ley 4/2017 vault with article citations.",
    )
    p_ask.add_argument("question", help="Question to ask about Ley 4/2017")
    p_ask.add_argument("--vault", default=DEFAULT_VAULT, help="Vault path")
    p_ask.add_argument("--model", default=DEFAULT_MODEL, help="Gemini model")
    p_ask.add_argument("--titulo", default=None, help="Optional path substring filter")
    p_ask.add_argument("--save", default=None, help="Optional relative .md path inside vault")
    p_ask.set_defaults(func=cmd_ask)

    return parser


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
