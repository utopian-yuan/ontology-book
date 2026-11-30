"""Show why a version IRI alone does not pin imported document bytes."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from rdflib import URIRef

from verify_imports import ASSET_TYPE, BASE, CATALOG, ENTRY, load_document, load_import_closure, reasoned


HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
LOCK = HERE / "catalog-lock.json"
SAVED = HERE / "lock-results.json"
CORE_VERSION = URIRef(BASE + "core/2026-09-23")


def verify_lock(catalog: dict = CATALOG) -> int:
    manifest = json.loads(LOCK.read_text(encoding="utf-8"))
    entries = manifest["documents"]
    indexed = {URIRef(item["version_iri"]): item for item in entries}
    if manifest["synthetic"] is not True or len(indexed) != len(entries) or set(indexed) != set(catalog):
        raise ValueError("Import lock does not match the local version-IRI catalog")
    for version_iri, (ontology_iri, path) in catalog.items():
        item = indexed[version_iri]
        if item["ontology_iri"] != str(ontology_iri) or item["file"] != path.name:
            raise ValueError(f"Import lock points to the wrong document: {version_iri}")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != item["sha256"]:
            raise ValueError(f"Import content changed under the same version IRI: {version_iri}")
    return len(indexed)


def check() -> dict:
    pinned_documents = verify_lock()
    baseline_closure, _ = load_import_closure(ENTRY)
    if ASSET_TYPE not in reasoned(baseline_closure):
        raise AssertionError("The locked import closure should entail the Asset type")
    original = HERE / "core.ttl"
    original_bytes = original.read_bytes()
    old_axiom = b"rdfs:subClassOf demo:Asset"
    new_axiom = b"rdfs:subClassOf demo:Spare"
    if original_bytes.count(old_axiom) != 1 or len(old_axiom) != len(new_axiom):
        raise ValueError("The teaching subclass axiom changed")

    with TemporaryDirectory(prefix="ontology-import-drift-") as directory:
        changed = Path(directory) / "core.ttl"
        changed.write_bytes(original_bytes.replace(old_axiom, new_axiom))
        altered_catalog = dict(CATALOG)
        altered_catalog[CORE_VERSION] = (CATALOG[CORE_VERSION][0], changed)

        # The file still has the expected OWL header, size and triple count.
        original_graph = load_document(CORE_VERSION)
        changed_graph = load_document(CORE_VERSION, altered_catalog)
        same_header = (
            set(original_graph.triples((CATALOG[CORE_VERSION][0], None, CORE_VERSION)))
            == set(changed_graph.triples((CATALOG[CORE_VERSION][0], None, CORE_VERSION)))
        )
        same_bytes_length = len(original_bytes) == changed.stat().st_size
        same_triple_count = len(original_graph) == len(changed_graph)
        if not (same_header and same_bytes_length and same_triple_count):
            raise AssertionError("The drift counterexample should evade header, size and count checks")

        altered_closure, _ = load_import_closure(ENTRY, altered_catalog)
        same_closure_triple_count = len(altered_closure) == len(baseline_closure)
        if not same_closure_triple_count:
            raise AssertionError("The changed superclass should preserve the closure triple count")
        asset_after_mutation = ASSET_TYPE in reasoned(altered_closure)
        if asset_after_mutation:
            raise AssertionError("The changed superclass should remove the expected entailment")
        try:
            verify_lock(altered_catalog)
        except ValueError as error:
            if "Import content changed under the same version IRI" not in str(error):
                raise
            changed_content_rejected = True
        else:
            raise AssertionError("The pinned import lock accepted changed bytes")

    return {
        "pinned_documents": pinned_documents,
        "changed_file_kept_version_header": same_header,
        "changed_file_kept_byte_length": same_bytes_length,
        "changed_file_kept_triple_count": same_triple_count,
        "closure_kept_triple_count": same_closure_triple_count,
        "EQ-17_is_Asset_after_content_drift": asset_after_mutation,
        "changed_content_rejected": changed_content_rejected,
        "boundary": "SHA-256 只核对本地文件是否与已审查的锁定记录一致；锁定记录被一同篡改、来源不可信或语义兼容性问题仍须另行处理。",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with saved teaching result")
    parser.add_argument("--write", action="store_true", help="update saved teaching result")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("--check and --write are mutually exclusive")
    result = check()
    if args.check and result != json.loads(SAVED.read_text(encoding="utf-8")):
        raise SystemExit("Import-lock counterexample differs from the saved result")
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.write:
        temporary = SAVED.with_suffix(".json.tmp")
        temporary.write_text(output, encoding="utf-8")
        temporary.replace(SAVED)
    print(output, end="")


if __name__ == "__main__":
    main()
