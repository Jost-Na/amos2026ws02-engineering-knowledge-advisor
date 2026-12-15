from collections.abc import Collection, Sequence

from services import FactView


def select_facts(
    candidates: Sequence[FactView],
    matched_pairs: Collection[tuple[str, str]],
    max_facts: int,
) -> list[FactView]:
    """Greedily select a small, deterministic set of facts covering matched pairs."""
    remaining: set[tuple[str, str]] = set(matched_pairs)
    coverage_by_id: dict[int, set[tuple[str, str]]] = {
        fact.id: set(fact.pairs) & remaining for fact in candidates
    }
    selected: list[FactView] = []

    while remaining and len(selected) < max_facts:
        ranked: list[FactView] = sorted(
            (fact for fact in candidates if coverage_by_id[fact.id] & remaining),
            key=lambda fact: (
                -len(coverage_by_id[fact.id] & remaining),
                len(fact.pairs),
                fact.sort_key,
                fact.record_id,
                fact.id,
            ),
        )
        if not ranked:
            break

        chosen: FactView = ranked[0]
        selected.append(chosen)
        remaining.difference_update(coverage_by_id[chosen.id])

    return selected


def expand_facts_by_anchor(
    selected: Sequence[FactView],
    candidates: Sequence[FactView],
    matched_pairs: Collection[tuple[str, str]],
    max_facts: int,
) -> list[FactView]:
    """Add candidate facts attached to selected anchors, within the context limit."""
    expanded: list[FactView] = list(selected)
    if len(expanded) >= max_facts:
        return expanded

    selected_ids: set[int] = {fact.id for fact in selected}
    anchor_ids: set[str] = {
        fact.anchor_id for fact in selected if fact.anchor_id is not None
    }
    if not anchor_ids:
        return expanded

    matched_pair_set: set[tuple[str, str]] = set(matched_pairs)
    related: list[FactView] = sorted(
        (
            fact
            for fact in candidates
            if fact.id not in selected_ids and fact.anchor_id in anchor_ids
        ),
        key=lambda fact: (
            -len(set(fact.pairs) & matched_pair_set),
            fact.record_id == fact.anchor_id,
            len(fact.pairs),
            fact.record_id,
            fact.id,
        ),
    )
    expanded.extend(related[: max_facts - len(expanded)])
    return expanded
