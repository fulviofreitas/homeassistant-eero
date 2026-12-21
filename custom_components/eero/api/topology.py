"""Mesh topology of one network: which eero is upstream of which.

Built from what each eero reports about its own uplink (see the raw readers on
``EeroDevice``). The payload is undocumented and carries no parent ID that is
safe to trust, so a parent is only ever named when it is unambiguous: a URL
that matches another eero, else a user-facing name that exactly one other eero
has. An ambiguous or missing parent is None; this module never guesses.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .eero import EeroDevice


def _resolve_upstream(eero: EeroDevice, eeros: list[EeroDevice]) -> EeroDevice | None:
    """Return the one other eero that is this eero's upstream, or None."""
    if eero.is_gateway is True:
        return None
    others = [other for other in eeros if other is not eero]
    if (url := eero.upstream_url) is not None:
        by_url = [other for other in others if other.url == url]
        if len(by_url) == 1:
            return by_url[0]
    if (name := eero.upstream_name) is not None:
        by_name = [other for other in others if other.location == name]
        if len(by_name) == 1:
            return by_name[0]
    return None


@dataclass(frozen=True, eq=False)
class MeshTopology:
    """Upstream and downstream links between the eeros of one network."""

    upstreams: dict[EeroDevice, EeroDevice | None] = field(default_factory=dict)
    downstreams: dict[EeroDevice, list[EeroDevice]] = field(default_factory=dict)

    @classmethod
    def build(cls, eeros: list[EeroDevice]) -> MeshTopology:
        """Resolve every eero's upstream, and the reverse map, in one pass."""
        upstreams: dict[EeroDevice, EeroDevice | None] = {}
        downstreams: dict[EeroDevice, list[EeroDevice]] = {}
        for eero in eeros:
            parent = _resolve_upstream(eero, eeros)
            upstreams[eero] = parent
            if parent is not None:
                downstreams.setdefault(parent, []).append(eero)
        return cls(upstreams, downstreams)

    def upstream_of(self, eero: EeroDevice) -> EeroDevice | None:
        """Return the resolved parent of an eero, or None."""
        return self.upstreams.get(eero)

    def downstream_of(self, eero: EeroDevice) -> list[EeroDevice]:
        """Return the eeros resolved as children of an eero."""
        return list(self.downstreams.get(eero, []))
