"""News deduplication via SHA-256 canonical title+source fingerprinting."""

import hashlib
import re


def compute_content_hash(title: str, source: str = "") -> str:
    cleaned = re.sub(r"[^a-z0-9 ]", "", title.lower()).strip()
    key = f"{cleaned}|{source.lower().strip()}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()
