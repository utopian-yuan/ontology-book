"""Reproduce the two short file-based book exercises in disposable directories."""
import argparse
import csv
import io
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from rdflib import Graph
from rdflib.namespace import SH


HERE = Path(__file__).resolve().parent


def call(cwd, module, args, code=0):
    proc = subprocess.run(
        [sys.executable, "-m", module, *args], cwd=cwd,
        text=True, capture_output=True, encoding="utf-8",
    )
    if proc.returncode != code:
        raise ValueError((module, proc.returncode, proc.stdout, proc.stderr))
    return proc.stdout


def check():
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp) / "query"
        s = Path(tmp) / "shape"
        shutil.copytree(HERE / "ch13-sparql/first-query", q)
        shutil.copytree(HERE / "ch14-validation/first-check", s)
        source = (q / "list.rq").read_text(encoding="utf-8")
        graph = Graph().parse(q / "inventory.ttl")
        remarks = [str(obj) for _, pred, obj in graph if str(pred).endswith("/note")]
        if remarks != ["借入"] or len(graph) != 7:
            raise ValueError("Check the input, including spaces inside the quoted note")

        def query(text):
            (q / "list.rq").write_text(text, encoding="utf-8")
            out = call(q, "rdflib.tools.sparqlquery",
                       ["inventory.ttl", "-qf", "list.rq", "-f", "csv"])
            return [row for row in csv.reader(io.StringIO(out)) if row]

        rows = query(source)
        count = query("SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }")
        no_matches = query(source.replace("/inventory/", "/inventory-v2/"))
        expected = [["item", "id"]] + [
            ["https://example.org/inventory/" + k, k[1:]] for k in ("a17", "b17", "a18")
        ]
        if rows != expected or count != [["n"], ["7"]] or no_matches != expected[:1]:
            raise ValueError((rows, count, no_matches))
        if query(source) != expected:
            raise ValueError("Restored query must return the original three rows")
        args = ["-s", "shapes.ttl", "-i", "none", "-f", "human", "dates.ttl"]
        first = call(s, "pyshacl", args)
        args[3] = "rdfs"
        second = call(s, "pyshacl", args, 1)
        args[5] = "turtle"
        report = Graph().parse(data=call(s, "pyshacl", args, 1), format="turtle")
        issues = [(str(report.value(r, SH.focusNode)),
                   str(report.value(r, SH.resultPath)),
                   str(report.value(r, SH.sourceConstraintComponent)))
                  for r in report.objects(None, SH.result)]
        ns = "https://example.org/editions/"
        if issues != [(ns+"v", ns+"end", str(SH.MaxCountConstraintComponent))]:
            raise ValueError(issues)
        path = s / "dates.ttl"
        old = path.read_text(encoding="utf-8")
        path.write_text(old.replace(', "2026-03-10"^^xsd:date', ''), encoding="utf-8")
        args[5] = "human"
        third = call(s, "pyshacl", args)
        flags = ["Conforms: True" in x for x in (first, second, third)]
        if flags != [True, False, True] or "Conforms: False" not in second:
            raise ValueError([first, second, third])
        return {"rows": rows[1:], "count": int(count[1][0]), "other_namespace": no_matches,
                "conforms": flags, "exit_codes": [0, 1, 0], "issues": issues}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="run and verify all variants")
    parser.parse_args()
    print(json.dumps(check(), indent=2, ensure_ascii=False))
