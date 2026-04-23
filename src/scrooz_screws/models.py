from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(slots=True)
class CategoryRecord:
    source_category: str
    source_subcategory: str
    url: str
    parent_url: str
    depth: int
    discovered_from: str

    def to_dict(self) -> dict[str, str | int]:
        return asdict(self)

