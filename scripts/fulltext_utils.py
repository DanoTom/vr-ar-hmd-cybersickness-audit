"""Lectura de data/screening_log.csv y de textos completos (JATS XML, HTML, PDF, TXT) en bloques por sección."""
import csv
import re
import subprocess
import sys
from collections import Counter, namedtuple

from lxml import etree, html

Block = namedtuple("Block", "cls title kind text")  # cls: abstract|methods|results|other · kind: p|table

SECTION = [
    ("references", r"^(references?|bibliography|literature cited|acknowledge?ments?|funding|author contributions?|"
                   r"conflicts? of interest|declaration|supplementary|data availability)\b"),
    ("abstract", r"^abstract\b"),
    ("methods", r"method|material|apparatus|equipment|hardware|experiment(al)?\b(?!.*result)|participants?|procedure|"
                r"measures?\b|stimul|study design|user study|implementation|set-?up|system"),
    ("results", r"result|finding|outcome|analys[ie]s"),
]
# Alias de columnas admitidos en screening_log.csv. Si el log usa otro nombre, agregarlo acá.
ALIASES = {
    "study_id": ["study_id"],
    "title": ["title"],
    "doi": ["doi"],
    "arxiv_id": ["arxiv_id", "arxiv"],
    "source_db": ["source_db", "source", "database"],
    "publication_year": ["publication_year", "year", "pub_year"],
    "venue_type": ["venue_type"],
    "peer_reviewed": ["peer_reviewed", "is_peer_reviewed"],
    "kin_cluster_id": ["kin_cluster_id"],
    "doi_verified": ["doi_verified"],
    "fulltext_url": ["fulltext_url", "oa_url", "pdf_url", "url"],
    "fulltext_format": ["fulltext_format", "format"],
    "fulltext_path": ["fulltext_path", "local_path", "file_path", "filename", "file", "path"],
    "decision": ["screening_decision", "fulltext_decision", "stage3b_decision", "decision", "final_decision", "status"],
    "reason": ["exclusion_reason", "reason", "screening_reason", "decision_reason"],
}


def squash(text):
    return re.sub(r"\s+", " ", text or "").strip()


def classify(title):
    low = re.sub(r"^[\W\d]+", "", title.lower())
    return next((cls for cls, rx in SECTION if re.search(rx, low)), None)


def local(el):
    return etree.QName(el).localname.lower() if isinstance(el.tag, str) else ""


def serialize_table(el):
    caption = squash(" ".join(" ".join(c.itertext()) for c in el.iter() if local(c) in ("label", "caption")))
    rows = []
    for tr in el.iter():
        if local(tr) == "tr":
            cells = [squash("".join(c.itertext())) for c in tr if local(c) in ("td", "th")]
            if any(cells):
                rows.append(" | ".join(cells))
    return "\n".join(([caption] if caption else []) + rows) if rows else ""


def _markup_blocks(root):
    """Recorre JATS o HTML en orden de documento, manteniendo la sección vigente."""
    blocks, cls, title = [], "other", ""

    def walk(el):
        nonlocal cls, title
        tag = local(el)
        if tag in ("ref-list", "ack", "script", "style", "nav", "footer"):
            return
        if tag in ("table-wrap", "table"):
            text = serialize_table(el)
            if text and cls != "references":
                blocks.append(Block(cls, title, "table", text))
            return
        saved = (cls, title)
        if tag == "abstract":
            cls, title = "abstract", "Abstract"
        elif tag == "sec":
            head = squash(" ".join("".join(t.itertext()) for t in el if local(t) == "title"))
            # Una subsección hereda la clase del padre: "Participants" en Results sigue siendo Results.
            cls = classify(head) if saved[0] == "other" and classify(head) else ("references" if classify(head) == "references" else cls)
            title = head or title
        elif re.fullmatch(r"h[1-6]", tag):
            head = squash("".join(el.itertext()))
            new = classify(head)
            if new or tag in ("h1", "h2"):
                cls = new or "other"
            title = head
            return
        if tag in ("p", "li") and not any(local(c) in ("table-wrap", "table") for c in el.iter()):
            text = squash("".join(el.itertext()))
            if text and cls != "references":
                blocks.append(Block(cls, title, "p", text))
        else:
            for child in el:
                walk(child)
        if tag in ("abstract", "sec"):
            cls, title = saved

    walk(root)
    return blocks


def _text_blocks(text):
    blocks, cls, title = [], "other", ""
    for para in re.split(r"\n\s*\n", text):
        lines = [ln.strip() for ln in para.strip().splitlines() if ln.strip()]
        if not lines:
            continue
        head = lines[0]
        if len(head) < 80 and not head.endswith((".", ",", ";")) and classify(head):
            cls, title, lines = classify(head), head, lines[1:]
        if lines and cls != "references":
            blocks.append(Block(cls, title, "p", squash(" ".join(lines))))
    return blocks


def load_blocks(path):
    ext = path.suffix.lower()
    if ext in (".xml", ".nxml"):
        parser = etree.XMLParser(recover=True, resolve_entities=False, no_network=True, huge_tree=True)
        return _markup_blocks(etree.parse(str(path), parser).getroot())
    if ext in (".html", ".htm"):
        return _markup_blocks(html.fromstring(path.read_bytes()))
    if ext == ".pdf":
        out = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], capture_output=True, check=True, timeout=60)
        return _text_blocks(out.stdout.decode("utf-8", "replace"))
    return _text_blocks(path.read_text(encoding="utf-8", errors="replace"))


def read_log(path):
    if not path.exists():
        sys.exit(f"No existe {path}. Falta subir la salida de la etapa 3B.")
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        sys.exit(f"{path} está vacío.")
    return rows


def pick(row, field):
    """Valor de un campo canónico, probando los alias en orden."""
    for name in ALIASES[field]:
        if squash(row.get(name)):
            return squash(row[name])
    return ""


def select(rows, column, wanted, field):
    """Filtra filas cuyo valor en `column` (o el alias detectado) está en `wanted`. Falla mostrando qué hay."""
    column = column or next((a for a in ALIASES[field] if a in rows[0]), None)
    if column not in rows[0]:
        sys.exit(f"No encuentro la columna de {field}. Columnas del log: {', '.join(rows[0])}")
    hits = [r for r in rows if squash(r[column]).lower() in wanted]
    if not hits:
        sys.exit(f"Ninguna fila con {column} en {sorted(wanted)}. Valores: {dict(Counter(r[column] for r in rows))}")
    return hits


def index_fulltext(folder):
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    files = {norm(p.stem): p for p in sorted(folder.rglob("*")) if p.suffix.lower() in (".xml", ".nxml", ".html", ".htm", ".pdf", ".txt")}

    def find(row):
        explicit = pick(row, "fulltext_path")
        if explicit:
            for cand in (folder / explicit, folder.parent.parent / explicit, folder / explicit.split("/")[-1]):
                if cand.is_file():
                    return cand
        for value in row.values():  # el nombre del archivo es algún identificador de la fila (DOI, PMCID, arXiv, id)
            key = norm(value or "")
            if len(key) >= 4 and key in files:
                return files[key]
        return None

    return find
