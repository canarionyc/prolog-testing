#!/usr/bin/env python3
"""Create 1 pre-seeded Obsidian Copilot chat note per Titulo and add 1 link card
per Titulo group on BOE_4_2017_Map.canvas (idempotent).

Uses Copilot 4.2.0's verified epoch deep-link format:
    obsidian://copilot-chat?vault=BOE_4_2017&id=epoch%3A<EPOCH>
with chat files stored inside QA/copilot-conversations/.
"""

from __future__ import annotations

import json
import pathlib
import re
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote

DEFAULT_VAULT = pathlib.Path(
    r"H:\My Drive\Architecture & University\Normativa & Urbanismo\BOE_4_2017"
)
BASE_EPOCH = 1735480000000
TIMESTAMP_USER = "2026-12-29 15:35:00"
TIMESTAMP_AI = "2026-12-29 15:35:01"


def short_label(group_label: str) -> str:
    """Return a concise label suitable for a single-line Canvas QA link card."""
    if ":" in group_label:
        return group_label.split(":", 1)[0].strip()
    return group_label.strip()


def read_existing_epoch(chat_path: pathlib.Path) -> Optional[int]:
    """Read integer epoch from an existing Copilot chat file's YAML frontmatter."""
    text = chat_path.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, flags=re.DOTALL)
    if not m:
        return None
    em = re.search(r"^epoch:\s*(\d+)\s*$", m.group(1), flags=re.MULTILINE)
    if not em:
        return None
    return int(em.group(1))


def write_seed_chat(
    chat_path: pathlib.Path,
    epoch: int,
    group_label: str,
    chapter_files: List[str],
) -> int:
    """Create QA seed chat file only if missing; preserve existing user chats."""
    if chat_path.exists():
        existing_epoch = read_existing_epoch(chat_path)
        if existing_epoch is not None:
            return existing_epoch
        # If an existing file lacked epoch, do not clobber messages; inject epoch.
        raw = chat_path.read_text(encoding="utf-8")
        if raw.startswith("---\n"):
            updated = raw.replace("---\n", f"---\nepoch: {epoch}\n", 1)
            chat_path.write_text(updated, encoding="utf-8", newline="\n")
        return epoch

    notes_list = ", ".join(chapter_files)
    safe_label = group_label.replace('"', "'")
    content = (
        "---\n"
        f"epoch: {epoch}\n"
        "tags:\n"
        "  - copilot-conversation\n"
        "  - ley-4-2017\n"
        "  - qa\n"
        f'titulo: "{safe_label}"\n'
        "---\n\n"
        f"**user**: Load all chapters of {group_label} as context for Q&A on Canary Islands Ley 4/2017.\n"
        f"[Context: Notes: {notes_list}]\n"
        f"[Timestamp: {TIMESTAMP_USER}]\n\n"
        f"**ai**: Ready for Q&A on **{group_label}**. All {len(chapter_files)} note(s) in this section are attached as context above. Ask any question about rules, exceptions, deadlines, or sanctions and I will cite exact `Articulo` numbers.\n"
        f"[Timestamp: {TIMESTAMP_AI}]\n"
    )
    chat_path.parent.mkdir(parents=True, exist_ok=True)
    chat_path.write_text(content, encoding="utf-8", newline="\n")
    return epoch


def group_slug_from_id(gid: str) -> str:
    """Convert canvas group id into a clean QA filename stem."""
    stem = gid[4:] if gid.startswith("grp_") else gid
    stem = re.sub(r"[^A-Za-z0-9_]+", "_", stem).strip("_")
    return stem or "section"


def main() -> int:
    vault = DEFAULT_VAULT
    canvas_path = vault / "BOE_4_2017_Map.canvas"
    conv_dir = vault / "QA" / "copilot-conversations"
    conv_dir.mkdir(parents=True, exist_ok=True)

    canvas = json.loads(canvas_path.read_text(encoding="utf-8"))
    raw_nodes: List[Dict[str, object]] = list(canvas.get("nodes", []))
    edges = list(canvas.get("edges", []))

    # Strip any previously generated qa_* text cards for idempotency.
    nodes = [n for n in raw_nodes if not str(n.get("id", "")).startswith("qa_")]

    top_nodes = [n for n in nodes if n.get("id") in ("node_index", "node_guide")]
    groups = [n for n in nodes if n.get("type") == "group"]
    file_nodes = [
        n
        for n in nodes
        if n.get("type") == "file" and n.get("id") not in ("node_index", "node_guide")
    ]

    # Map each group to the file nodes currently inside its bounding box.
    group_members: List[Tuple[Dict[str, object], List[Dict[str, object]]]] = []
    assigned_ids = set()
    for g in groups:
        gx, gy = float(g["x"]), float(g["y"])
        gw, gh = float(g["width"]), float(g["height"])
        members = [
            f
            for f in file_nodes
            if gx <= float(f["x"]) < gx + gw and gy <= float(f["y"]) < gy + gh
        ]
        members.sort(key=lambda n: (float(n["y"]), float(n["x"])))
        for m in members:
            assigned_ids.add(m["id"])
        group_members.append((g, members))

    unassigned = [f for f in file_nodes if f["id"] not in assigned_ids]

    # Rebuild 4-column grid cleanly to accommodate 1 QA link card per group.
    cols = 4
    node_w = 340
    node_h = 70
    qa_h = 44
    gap_y = 16
    pad_x = 24
    pad_top = 54
    pad_bottom = 24
    group_w = node_w + 2 * pad_x
    col_gap = 60
    row_gap = 60

    vault_name = vault.name
    new_nodes: List[Dict[str, object]] = list(top_nodes)
    created_qa: List[str] = []

    row_y = 0
    group_counter = 0
    for row_start in range(0, len(group_members), cols):
        row_slice = group_members[row_start : row_start + cols]
        max_h = 0
        for col_i, (g, members) in enumerate(row_slice):
            group_counter += 1
            gid = str(g["id"])
            glabel = str(g.get("label", gid))
            slug = group_slug_from_id(gid)
            chat_path = conv_dir / f"QA_{slug}.md"

            chapter_files = [str(m["file"]) for m in members]
            for rel in chapter_files:
                if not (vault / pathlib.PurePosixPath(rel)).exists():
                    raise FileNotFoundError(f"Referenced chapter missing: {rel}")

            epoch = write_seed_chat(
                chat_path,
                BASE_EPOCH + group_counter,
                glabel,
                chapter_files,
            )
            created_qa.append(f"{chat_path.name} (epoch={epoch}, {len(chapter_files)} notes)")

            gx = col_i * (group_w + col_gap)
            gy = row_y
            n_files = len(members)
            content_h = n_files * node_h + max(0, n_files) * gap_y + qa_h
            gh = pad_top + content_h + pad_bottom
            if gh > max_h:
                max_h = gh

            updated_g = dict(g)
            updated_g.update({"x": gx, "y": gy, "width": group_w, "height": gh})
            new_nodes.append(updated_g)

            for idx, m in enumerate(members):
                updated_m = dict(m)
                updated_m.update(
                    {
                        "x": gx + pad_x,
                        "y": gy + pad_top + idx * (node_h + gap_y),
                        "width": node_w,
                        "height": node_h,
                    }
                )
                new_nodes.append(updated_m)

            qa_y = gy + pad_top + n_files * (node_h + gap_y)
            uri = (
                f"obsidian://copilot-chat?vault={quote(vault_name, safe='')}"
                f"&id={quote(f'epoch:{epoch}', safe='')}"
            )
            s_label = short_label(glabel)
            qa_card = {
                "id": f"qa_{gid}",
                "type": "text",
                "text": f"[Ask Copilot: {s_label} Q&A]({uri})",
                "x": gx + pad_x,
                "y": qa_y,
                "width": node_w,
                "height": qa_h,
                "color": "5",
            }
            new_nodes.append(qa_card)

        row_y += max_h + row_gap

    # Keep any unassigned file nodes if present.
    new_nodes.extend(unassigned)

    canvas_obj = {"nodes": new_nodes, "edges": edges}
    canvas_path.write_text(
        json.dumps(canvas_obj, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(f"Prepared {len(created_qa)} per-Titulo Copilot QA threads in {conv_dir}:")
    for line in created_qa:
        print(f"  - {line}")
    print(
        f"Updated {canvas_path.name}: {len(new_nodes)} total nodes "
        f"({len(groups)} groups, {len(file_nodes)} chapters, {len(created_qa)} QA cards, {len(top_nodes)} top notes)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
