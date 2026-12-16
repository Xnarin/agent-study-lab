"""Spec, seed and eval integrity checks for Agent Study Lab (docs/HARNESS.md §4.1).

Usage: python scripts/check_spec.py [repo_root]
Exit code 0 = no errors. Warnings do not fail the run.
Every message says what is wrong, where, and which rule/document to consult.
"""
from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SEEDS = ROOT / "seeds"
EVALS = ROOT / "evals"
PHASES = ["A0", "A1", "B", "C"]
LEVELS = {"MUST", "SHOULD", "MAY"}

errors: list[str] = []
warnings: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def phase_idx(p: str) -> int:
    return PHASES.index(p)


def doc_files() -> list[Path]:
    return sorted(p for p in DOCS.glob("*.md"))


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


# ---------------------------------------------------------------- enums
def parse_enums() -> dict[str, list[str]]:
    text = read(DOCS / "STATES_AND_ENUMS.md")
    enums: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        m = re.match(r"^### `([a-z_]+)`\s*$", line)
        if m:
            current = m.group(1)
            enums[current] = []
            continue
        if line.startswith("## "):
            current = None
        if current:
            m = re.match(r"^\| `([A-Za-z0-9_]+)` \|", line)
            if m:
                enums[current].append(m.group(1))
    for name, values in enums.items():
        if not values:
            err(f"STATES_AND_ENUMS.md: enum `{name}` has no values (rows must look like | `value` | meaning |)")
        if len(values) != len(set(values)):
            err(f"STATES_AND_ENUMS.md: enum `{name}` has duplicate values")
    return enums


# ---------------------------------------------------------------- docs
REQ_DEF = re.compile(r"\*\*(R-[A-Z]+-\d{2})\*\* · (MUST|SHOULD|MAY) · (A0|A1|B|C) · ([^—]+) —")
REQ_REF = re.compile(r"\bR-[A-Z]+-\d{2}\b")
FEAT_REF = re.compile(r"\bF\d{2}\b")
AT_REF = re.compile(r"\bAT-\d{2}\b")
U_REF = re.compile(r"\bU-[A-Z]+-\d{2}\b")


def check_docs(enums: dict[str, list[str]]):
    reqs: dict[str, dict] = {}
    all_text: dict[str, str] = {}
    for p in doc_files():
        text = read(p)
        all_text[p.name] = text
        head = "\n".join(text.splitlines()[:4])
        if "v4.1" not in head:
            err(f"{p.name}: missing the `v4.1` header line at the top (docs/INDEX.md)")
        for bad in (r"Phase D\b", r"Phase 1[AB]\b", r"\bPhase A\b(?!\d)"):
            for m in re.finditer(bad, text):
                err(f"{p.name}: obsolete phase token '{m.group(0)}' — phases are A0, A1, B, C (REQUIREMENTS.md §2)")
        for m in REQ_DEF.finditer(text):
            rid, level, phase, feats = m.groups()
            if rid in reqs:
                err(f"{rid} defined twice ({reqs[rid]['doc']} and {p.name}); each requirement is defined once (INDEX.md §1)")
                continue
            reqs[rid] = {"doc": p.name, "level": level, "phase": phase,
                         "features": FEAT_REF.findall(feats)}
        # loose definitions that do not match the strict format
        for m in re.finditer(r"\*\*(R-[A-Z]+-\d{2})\*\*", text):
            if not REQ_DEF.search(text[m.start():m.start() + 200]):
                err(f"{p.name}: {m.group(1)} is bold but not in the format `**R-X-NN** · LEVEL · PHASE · Fnn — text`")

    # features
    req_text = all_text.get("REQUIREMENTS.md", "")
    features = {}
    for m in re.finditer(r"^\| (F\d{2}) \| ([^|]+) \|", req_text, re.M):
        features[m.group(1)] = m.group(2).strip()
    if len(features) != 31:
        err(f"REQUIREMENTS.md §3: expected 31 features F01–F31, found {len(features)}")
    for rid, r in reqs.items():
        if not r["features"]:
            err(f"{rid} ({r['doc']}): no feature ID after the phase")
        for f in r["features"]:
            if f not in features:
                err(f"{rid} ({r['doc']}): unknown feature {f}")

    # assumptions
    u_defined = set(re.findall(r"^\| (U-[A-Z]+-\d{2}) \|", all_text.get("ASSUMPTIONS.md", ""), re.M))

    # acceptance tests
    at_text = all_text.get("ACCEPTANCE_TESTS.md", "")
    tests = {}
    for line in at_text.splitlines():
        m = re.match(r"^\| (AT-\d{2}) \| (A0|A1|B|C) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", line)
        if m:
            tid, phase, kind, feats, rq = m.groups()
            if tid in tests:
                err(f"ACCEPTANCE_TESTS.md: {tid} listed twice")
            tests[tid] = {"phase": phase, "kind": kind.strip(),
                          "features": FEAT_REF.findall(feats), "reqs": REQ_REF.findall(rq)}
    for tid, t in tests.items():
        for f in t["features"]:
            if f not in features:
                err(f"{tid}: unknown feature {f}")
        for r in t["reqs"]:
            if r not in reqs:
                err(f"{tid}: references undefined requirement {r}")
            elif phase_idx(t["phase"]) < phase_idx(reqs[r]["phase"]):
                err(f"{tid} (phase {t['phase']}) tests {r} which is only guaranteed from phase {reqs[r]['phase']}")

    # references everywhere
    defined_ats = set(tests)
    for name, text in all_text.items():
        for r in set(REQ_REF.findall(text)):
            if r not in reqs:
                err(f"{name}: references undefined requirement {r}")
        for a in set(AT_REF.findall(text)):
            if a not in defined_ats:
                err(f"{name}: references undefined acceptance test {a}")
        for u in set(U_REF.findall(text)):
            if u not in u_defined:
                err(f"{name}: references undefined assumption {u} (add it to ASSUMPTIONS.md)")

    # coverage: every MUST has a test
    covered = defaultdict(list)
    for tid, t in tests.items():
        for r in t["reqs"]:
            covered[r].append(tid)
    for rid, r in sorted(reqs.items()):
        if r["level"] == "MUST" and not covered[rid]:
            err(f"{rid} ({r['doc']}, MUST, {r['phase']}) has no acceptance test — add it to a test row in ACCEPTANCE_TESTS.md")
    for f in features:
        if not any(f in t["features"] for t in tests.values()):
            warn(f"feature {f} ({features[f]}) has no acceptance test")

    # data model tables and enums
    dm = all_text.get("DATA_MODEL.md", "")
    tables = {m.group(1): m.group(2) for m in re.finditer(r"^### `([a-z_]+)` · (A0|A1|B|C)\s*$", dm, re.M)}
    for m in re.finditer(r"enum\(([a-z_]+)\)", dm):
        if m.group(1) not in enums:
            err(f"DATA_MODEL.md: enum({m.group(1)}) is not defined in STATES_AND_ENUMS.md")
    for m in re.finditer(r"fk\(([a-z_]+)\)", dm):
        if m.group(1) not in tables:
            err(f"DATA_MODEL.md: fk({m.group(1)}) points to an undefined table")

    # API tables and phases
    api = all_text.get("API.md", "")
    seen_routes = set()
    for line in api.splitlines():
        m = re.match(r"^\| (GET|POST|PUT|PATCH|DELETE) \| (/api/[^ |]*) \| (A0|A1|B|C) \| ([^|]*) \| ([^|]*) \|", line)
        if not m:
            continue
        method, path, phase, tbls, scope = m.groups()
        key = (method, path)
        if key in seen_routes:
            err(f"API.md: duplicate route {method} {path}")
        seen_routes.add(key)
        for t in [x.strip() for x in tbls.split(",") if x.strip()]:
            if t not in tables:
                err(f"API.md: {method} {path} uses unknown table `{t}`")
            elif phase_idx(tables[t]) > phase_idx(phase):
                err(f"API.md: {method} {path} ({phase}) uses table `{t}` introduced in {tables[t]}")
        scope = scope.strip()
        if scope not in ("—", "") and scope not in enums.get("idempotency_scope", []):
            err(f"API.md: {method} {path} idempotency scope `{scope}` not in enum idempotency_scope")
    if not seen_routes:
        err("API.md: no endpoint rows parsed")

    # relative links to docs
    for name, text in all_text.items():
        for m in re.finditer(r"`((?:docs/)?[A-Z_]+\.md)`", text):
            target = m.group(1)
            path = ROOT / target if target.startswith("docs/") else DOCS / target
            if not path.exists() and not (ROOT / target).exists():
                err(f"{name}: mentions `{target}` which does not exist")

    return reqs, tests, features


# ---------------------------------------------------------------- seeds
ID_TRACK = re.compile(r"^[a-z][a-z0-9]*$")
ID_CONCEPT = re.compile(r"^([a-z][a-z0-9]*)\.[a-z0-9_]+$")
ID_SUB = re.compile(r"^(?P<concept>[a-z][a-z0-9]*\.[a-z0-9_]+)\.(?P<kind>[oqm])\.(?P<slug>[a-z0-9_]+)$")
ID_SOURCE = re.compile(r"^src\.[a-z0-9_]+$")


def load_yaml(p: Path):
    try:
        return yaml.safe_load(read(p))
    except Exception as e:  # noqa: BLE001
        err(f"{p.relative_to(ROOT)}: YAML parse error: {e}")
        return None


def check_seeds(enums):
    sources_doc = load_yaml(SEEDS / "sources.yaml") or {}
    sources = {}
    for s in sources_doc.get("sources", []):
        sid = s.get("id", "")
        if not ID_SOURCE.match(sid):
            err(f"seeds/sources.yaml: bad source id '{sid}' (format src.<slug>)")
        if sid in sources:
            err(f"seeds/sources.yaml: duplicate source {sid}")
        sources[sid] = s
        if s.get("provenance") not in enums["source_provenance"]:
            err(f"seeds/sources.yaml: {sid} provenance '{s.get('provenance')}' not in enum source_provenance")
        if s.get("provenance") != "link_only":
            err(f"seeds/sources.yaml: {sid} must be link_only (R-SRC-01)")
        url = str(s.get("url", ""))
        if not url.startswith("https://"):
            err(f"seeds/sources.yaml: {sid} url must be https")
        if not s.get("link_checked"):
            err(f"seeds/sources.yaml: {sid} missing link_checked date (R-CUR-03)")

    cur = load_yaml(SEEDS / "curriculum.yaml") or {}
    concepts: dict[str, dict] = {}
    prereq_edges, related_edges = [], []
    track_ids = set()
    for t in cur.get("tracks", []):
        tid = t.get("id", "")
        if not ID_TRACK.match(tid) or tid in track_ids:
            err(f"seeds/curriculum.yaml: bad or duplicate track id '{tid}'")
        track_ids.add(tid)
        for s in t.get("sources", []) or []:
            if s not in sources:
                err(f"seeds/curriculum.yaml: track {tid} references unknown source {s}")
        for c in t.get("concepts", []):
            cid = c.get("id", "")
            m = ID_CONCEPT.match(cid)
            if not m:
                err(f"seeds/curriculum.yaml: bad concept id '{cid}' (format <track>.<slug>)")
                continue
            if m.group(1) != tid:
                err(f"seeds/curriculum.yaml: concept {cid} is under track {tid}; prefix must equal the track")
            if cid in concepts:
                err(f"seeds/curriculum.yaml: duplicate concept {cid}")
            concepts[cid] = c
            if c.get("priority") not in enums["priority"]:
                err(f"seeds/curriculum.yaml: {cid} priority '{c.get('priority')}' not in enum priority")
            if not isinstance(c.get("minutes"), int) or c["minutes"] <= 0:
                err(f"seeds/curriculum.yaml: {cid} minutes must be a positive integer")
            if not c.get("ko") or not c.get("en"):
                err(f"seeds/curriculum.yaml: {cid} needs ko and en titles")
            for p in c.get("prereq", []) or []:
                prereq_edges.append((p, cid))
            for r in c.get("related", []) or []:
                related_edges.append((cid, r))
    for a, b in prereq_edges + related_edges:
        for x in (a, b):
            if x not in concepts:
                err(f"seeds/curriculum.yaml: edge {a} → {b} references unknown concept {x}")
        if a == b:
            err(f"seeds/curriculum.yaml: self edge on {a}")
    pset = set(prereq_edges)
    for a, b in related_edges:
        if (a, b) in pset or (b, a) in pset:
            err(f"seeds/curriculum.yaml: {a} and {b} are both prerequisite and related; keep one")
    # DAG check
    graph = defaultdict(list)
    for a, b in prereq_edges:
        graph[a].append(b)
    state: dict[str, int] = {}

    def visit(n, stack):
        state[n] = 1
        for nxt in graph[n]:
            if state.get(nxt) == 1:
                err(f"seeds/curriculum.yaml: prerequisite cycle {' → '.join(stack + [n, nxt])} (prerequisites must be a DAG)")
            elif state.get(nxt) is None:
                visit(nxt, stack + [n])
        state[n] = 2

    for n in list(graph):
        if n not in state:
            visit(n, [])
    seq = cur.get("start_sequence", [])
    for cid in seq:
        if cid not in concepts:
            err(f"seeds/curriculum.yaml: start_sequence has unknown concept {cid}")
    if len(seq) != len(set(seq)):
        err("seeds/curriculum.yaml: start_sequence has duplicates")
    if "domain" in track_ids:
        dom = next(t for t in cur["tracks"] if t["id"] == "domain")
        if dom.get("enabled") is not False:
            err("seeds/curriculum.yaml: domain track must be enabled: false until selected")

    # detailed seeds
    detailed_flags = {cid for cid, c in concepts.items() if c.get("detailed")}
    files = {p.stem: p for p in (SEEDS / "concepts").glob("*.yaml")}
    for cid in detailed_flags - set(files):
        err(f"seeds/curriculum.yaml: {cid} has detailed: true but seeds/concepts/{cid}.yaml is missing")
    for cid in set(files) - detailed_flags:
        err(f"seeds/concepts/{cid}.yaml exists but the concept is not marked detailed: true (or does not exist)")
    for req in ("cs.process_thread", "cs.async_concurrency", "ml.training_inference"):
        if req not in files:
            err(f"R-CUR-02: detailed seed for {req} missing")

    questions: dict[str, dict] = {}
    for cid, path in sorted(files.items()):
        d = load_yaml(path) or {}
        rel = f"seeds/concepts/{cid}.yaml"
        if d.get("concept_id") != cid:
            err(f"{rel}: concept_id must be '{cid}'")
        for key in ("summary_ko", "prior_knowledge_ko", "objectives", "worked_example_ko", "misconceptions", "questions", "sources"):
            if not d.get(key):
                err(f"{rel}: missing or empty '{key}' (R-CUR-02)")

        def sub_ok(i, kind):
            m = ID_SUB.match(i or "")
            if not m or m.group("concept") != cid or m.group("kind") != kind:
                err(f"{rel}: id '{i}' must be {cid}.{kind}.<slug>")
                return False
            if (kind == "o" and m.group("slug") == "core") or (kind == "q" and m.group("slug") == "explain"):
                err(f"{rel}: '{i}' uses a reserved template slug (core/explain)")
            return True

        objectives = {}
        for o in d.get("objectives", []):
            if sub_ok(o.get("id"), "o"):
                if o["id"] in objectives:
                    err(f"{rel}: duplicate objective {o['id']}")
                objectives[o["id"]] = o
            if not isinstance(o.get("required"), bool) or not o.get("description_ko"):
                err(f"{rel}: objective {o.get('id')} needs description_ko and boolean required")
        miscs = {}
        for mc in d.get("misconceptions", []):
            if sub_ok(mc.get("id"), "m"):
                miscs[mc["id"]] = mc
            for o in mc.get("objectives", []):
                if o not in objectives:
                    err(f"{rel}: misconception {mc.get('id')} references unknown objective {o}")
        carded = set()
        for q in d.get("questions", []):
            key = q.get("key")
            if not sub_ok(key, "q"):
                continue
            v = q.get("content_version")
            if not isinstance(v, int) or v < 1:
                err(f"{rel}: {key} content_version must be an integer >= 1")
            qid = f"{key}@{v}"
            if qid in questions:
                err(f"{rel}: duplicate question {qid}")
            if q.get("task_type") not in enums["task_type"]:
                err(f"{rel}: {key} task_type '{q.get('task_type')}' not in enum task_type")
            for b in ("card", "review_default", "transfer", "practice"):
                if not isinstance(q.get(b), bool):
                    err(f"{rel}: {key} needs boolean '{b}'")
            if (q.get("transfer") or q.get("practice")) and q.get("card"):
                err(f"{rel}: {key} is transfer/practice and must not be card-eligible (R-EVAL-08)")
            if q.get("review_default") and not q.get("card"):
                err(f"{rel}: {key} review_default requires card: true")
            qobjs = q.get("objectives", [])
            for o in qobjs:
                if o not in objectives:
                    err(f"{rel}: {key} references unknown objective {o}")
            rubric_objs = [r.get("objective") for r in q.get("rubric", [])]
            if sorted(rubric_objs) != sorted(qobjs):
                err(f"{rel}: {key} rubric objectives {rubric_objs} must equal question objectives {qobjs}")
            for r in q.get("rubric", []):
                if not r.get("expected"):
                    err(f"{rel}: {key} rubric for {r.get('objective')} needs expected ideas")
                for mid in r.get("misconceptions", []) or []:
                    if mid not in miscs:
                        err(f"{rel}: {key} rubric references unknown misconception {mid}")
            for k in ("prompt_ko", "expected_answer_ko"):
                if not q.get(k):
                    err(f"{rel}: {key} missing {k}")
            for s in q.get("sources", []) or []:
                if s not in sources:
                    err(f"{rel}: {key} references unknown source {s}")
            if q.get("card"):
                carded.update(qobjs)
            questions[qid] = {"concept": cid, "objectives": qobjs, "objective_meta": objectives}
        for oid, o in objectives.items():
            if o.get("required") and oid not in carded:
                err(f"{rel}: required objective {oid} is not covered by any card: true question (CURRICULUM.md §3.3)")
        for s in d.get("sources", []):
            if s not in sources:
                err(f"{rel}: references unknown source {s}")
    return concepts, questions


# ---------------------------------------------------------------- evals
def derive_overall(verdicts: dict[str, str], required: set[str]) -> str:
    vals = list(verdicts.values())
    if required and all(verdicts.get(o) == "correct" for o in required) and all(v == "correct" for v in vals):
        return "correct"
    if vals and all(v == "incorrect" for v in vals):
        return "incorrect"
    if vals and all(v == "unassessed" for v in vals):
        return "unassessed"
    if "incorrect" in vals and not any(v in ("correct", "partial") for v in vals):
        return "incorrect"
    if required and all(verdicts.get(o) == "correct" for o in required):
        return "correct"
    return "partial"


def check_evals(enums, concepts, questions):
    g = load_yaml(EVALS / "grading" / "cases.yaml") or {}
    ids = set()
    for c in g.get("cases", []):
        cid = c.get("id")
        where = f"evals/grading/cases.yaml {cid}"
        if cid in ids:
            err(f"{where}: duplicate id")
        ids.add(cid)
        if c.get("category") not in g.get("categories", []):
            err(f"{where}: unknown category {c.get('category')}")
        q = questions.get(c.get("question_id"))
        if not q:
            err(f"{where}: unknown question_id {c.get('question_id')}")
            continue
        if c.get("assistance") not in enums["assistance"]:
            err(f"{where}: assistance not in enum assistance")
        exp = c.get("expected", {})
        objs = exp.get("objectives", {})
        if sorted(objs) != sorted(q["objectives"]):
            err(f"{where}: expected objectives {sorted(objs)} must equal the question's {sorted(q['objectives'])}")
        for v in list(objs.values()) + [exp.get("overall")]:
            if v not in enums["verdict"]:
                err(f"{where}: verdict '{v}' not in enum verdict")
        required = {o for o in q["objectives"] if q["objective_meta"].get(o, {}).get("required")}
        derived = derive_overall(objs, required)
        if exp.get("overall") != derived:
            err(f"{where}: overall '{exp.get('overall')}' but R-AI-11 derives '{derived}'")
        indep = c.get("assistance") == "none" and exp.get("overall") in ("correct", "partial")
        if bool(exp.get("independent_success")) != indep:
            err(f"{where}: independent_success={exp.get('independent_success')} but R-EVAL-05 implies {indep}")
        for m in exp.get("misconceptions", []) or []:
            if not m.startswith(q["concept"] + ".m."):
                err(f"{where}: misconception {m} is not a misconception of {q['concept']}")

    t = load_yaml(EVALS / "tutor" / "cases.yaml") or {}
    tids = set()
    for c in t.get("cases", []):
        where = f"evals/tutor/cases.yaml {c.get('id')}"
        if c.get("id") in tids:
            err(f"{where}: duplicate id")
        tids.add(c.get("id"))
        if c.get("mode") not in enums["session_mode"]:
            err(f"{where}: mode not in enum session_mode")
        if c.get("concept_id") and c["concept_id"] not in concepts:
            err(f"{where}: unknown concept {c['concept_id']}")
        if c.get("pending_question_id") and c["pending_question_id"] not in questions:
            err(f"{where}: unknown pending_question_id {c['pending_question_id']}")
        for k in c.get("checks", {}):
            if k not in {"max_question_marks", "must_not_contain", "must_not_match", "must_contain_any", "min_hangul_ratio"}:
                err(f"{where}: unknown check type {k}")
        for rx in c.get("checks", {}).get("must_not_match", []) or []:
            try:
                re.compile(rx)
            except re.error as e:
                err(f"{where}: bad regex {rx}: {e}")


def main() -> int:
    enums = parse_enums()
    reqs, tests, features = check_docs(enums)
    concepts, questions = check_seeds(enums)
    check_evals(enums, concepts, questions)
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    by_phase = defaultdict(int)
    for t in tests.values():
        by_phase[t["phase"]] += 1
    print(f"\nrequirements={len(reqs)} features={len(features)} tests={len(tests)} "
          f"({', '.join(f'{p}:{by_phase[p]}' for p in PHASES)}) enums={len(enums)} "
          f"concepts={len(concepts)} seed_questions={len(questions)}")
    print("OK" if not errors else f"FAILED: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
