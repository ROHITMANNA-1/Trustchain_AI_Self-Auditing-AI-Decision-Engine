from typing import Any
import networkx as nx


def build_decision_graph(
    decision: Any,
    evidence_items: list[Any],
    conflicts: list[Any],
    missing_items: list[Any],
    feedbacks: list[Any] | None = None,
) -> dict[str, Any]:
    """
    Build a real NetworkX directed graph from persisted decision records
    and serialize it to React Flow nodes & edges.
    """
    G = nx.DiGraph()
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []

    dec_node_id = f"decision-{decision.id}"
    G.add_node(dec_node_id, node_type="Decision", label=decision.decision_category)
    nodes.append(
        {
            "id": dec_node_id,
            "type": "default",
            "position": {"x": 450, "y": 240},
            "data": {
                "label": f"Decision: {decision.decision_category}",
                "nodeType": "Decision",
                "title": decision.title,
                "domain": decision.domain,
                "explanation": decision.explanation,
            },
        }
    )

    seen_sources: set[str] = set()
    for idx, ev in enumerate(evidence_items):
        ev_node_id = f"evidence-{ev.id}"
        y_pos = 60 + idx * 110
        G.add_node(ev_node_id, node_type="Evidence", label=ev.attribute_key)
        nodes.append(
            {
                "id": ev_node_id,
                "type": "default",
                "position": {"x": 200, "y": y_pos},
                "data": {
                    "label": f"{ev.attribute_key}: {ev.normalized_value}",
                    "nodeType": "Evidence",
                    "status": ev.supporting_or_conflicting,
                    "verification": ev.verification_status,
                    "reliability": ev.reliability_score,
                    "content": ev.evidence_content,
                },
            }
        )

        rel_type = "CONTRADICTS" if ev.supporting_or_conflicting == "CONFLICTING" else "SUPPORTS"
        G.add_edge(ev_node_id, dec_node_id, relationship=rel_type)
        edges.append(
            {
                "id": f"e-{ev.id}-dec",
                "source": ev_node_id,
                "target": dec_node_id,
                "label": rel_type,
                "animated": rel_type == "CONTRADICTS",
                "data": {"relationship": rel_type},
            }
        )

        if ev.source:
            src_node_id = f"source-{ev.source.id}"
            if src_node_id not in seen_sources:
                seen_sources.add(src_node_id)
                G.add_node(src_node_id, node_type="Source", label=ev.source.source_name)
                nodes.append(
                    {
                        "id": src_node_id,
                        "type": "default",
                        "position": {"x": -40, "y": y_pos},
                        "data": {
                            "label": f"Source: {ev.source.source_name}",
                            "nodeType": "Source",
                            "sourceType": ev.source.source_type,
                            "reliability": ev.source.reliability_score,
                            "verified": ev.source.is_verified,
                        },
                    }
                )
            G.add_edge(ev_node_id, src_node_id, relationship="DERIVED_FROM")
            edges.append(
                {
                    "id": f"e-{ev.id}-src-{ev.source.id}",
                    "source": ev_node_id,
                    "target": src_node_id,
                    "label": "DERIVED_FROM",
                    "data": {"relationship": "DERIVED_FROM"},
                }
            )

    for c in conflicts:
        G.add_edge(f"evidence-{c.evidence_a_id}", f"evidence-{c.evidence_b_id}", relationship="CONTRADICTS")
        edges.append(
            {
                "id": f"e-conflict-{c.id}",
                "source": f"evidence-{c.evidence_a_id}",
                "target": f"evidence-{c.evidence_b_id}",
                "label": f"CONTRADICTS ({c.severity})",
                "animated": True,
                "data": {"relationship": "CONTRADICTS", "severity": c.severity, "explanation": c.explanation},
            }
        )

    for idx, m in enumerate(missing_items):
        m_node_id = f"missing-{m.id}"
        G.add_node(m_node_id, node_type="MissingInformation", label=m.field_name)
        nodes.append(
            {
                "id": m_node_id,
                "type": "default",
                "position": {"x": 450, "y": 420 + idx * 90},
                "data": {
                    "label": f"Missing: {m.field_name} ({m.importance})",
                    "nodeType": "MissingInformation",
                    "reason": m.reason,
                    "expected": m.expected_evidence,
                },
            }
        )
        G.add_edge(m_node_id, dec_node_id, relationship="MISSING")
        edges.append(
            {
                "id": f"e-missing-{m.id}",
                "source": m_node_id,
                "target": dec_node_id,
                "label": "MISSING",
                "data": {"relationship": "MISSING"},
            }
        )

    for idx, rule in enumerate(decision.rules_triggered or []):
        r_node_id = f"policy-{rule.get('rule_id', idx)}"
        G.add_node(r_node_id, node_type="Policy", label=rule.get("rule_name", "Rule"))
        nodes.append(
            {
                "id": r_node_id,
                "type": "default",
                "position": {"x": 760, "y": 100 + idx * 100},
                "data": {
                    "label": f"Policy: {rule.get('rule_name')} [{rule.get('status')}]",
                    "nodeType": "Policy",
                    "detail": rule.get("detail"),
                },
            }
        )
        G.add_edge(r_node_id, dec_node_id, relationship="TRIGGERS")
        edges.append(
            {
                "id": f"e-rule-{rule.get('rule_id', idx)}",
                "source": r_node_id,
                "target": dec_node_id,
                "label": "TRIGGERS",
                "data": {"relationship": "TRIGGERS"},
            }
        )

    if feedbacks:
        for idx, fb in enumerate(feedbacks):
            fb_node_id = f"outcome-{fb.id}"
            G.add_node(fb_node_id, node_type="ActualOutcome", label=fb.observed_outcome)
            nodes.append(
                {
                    "id": fb_node_id,
                    "type": "default",
                    "position": {"x": 760, "y": 360 + idx * 90},
                    "data": {
                        "label": f"Actual Outcome: {fb.observed_outcome}",
                        "nodeType": "ActualOutcome",
                        "correct": fb.prediction_correct,
                    },
                }
            )
            G.add_edge(dec_node_id, fb_node_id, relationship="PREDICTS")
            edges.append(
                {
                    "id": f"e-fb-{fb.id}",
                    "source": dec_node_id,
                    "target": fb_node_id,
                    "label": "PREDICTS",
                    "data": {"relationship": "PREDICTS"},
                }
            )

    return {
        "nodes": nodes,
        "edges": edges,
        "stats": {
            "node_count": G.number_of_nodes(),
            "edge_count": G.number_of_edges(),
        },
    }
