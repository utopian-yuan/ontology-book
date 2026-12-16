"""第五章的标签和目录实验。只查询本地 Turtle 文件，不需要外部端点。"""
from collections import Counter

from rdflib import Graph, Literal, Namespace
from rdflib.namespace import DCTERMS, SKOS

from check import HERE, run

EX = Namespace("https://example.org/ch05/")
PREFIXES = {"ex": EX, "skos": SKOS, "dct": DCTERMS}


def original():
    return Graph().parse(HERE / "vocabulary.ttl", format="turtle")


def key(uri):
    return str(uri).removeprefix(str(EX))


def violations(graph):
    """只检查书中两种标签的交集与首选标签数量，不做完整的 SKOS 验证。"""
    found = []
    for subject in sorted(set(graph.subjects(SKOS.prefLabel))):
        names = set(graph.objects(subject, SKOS.prefLabel))
        if names.intersection(graph.objects(subject, SKOS.altLabel)):
            found.append([key(subject), "S13"])
        languages = Counter((name.language or "").lower() for name in names)
        if any(count > 1 for count in languages.values()):
            found.append([key(subject), "S14"])
    return found


def labels():
    graph = original()
    term = Literal("已收货", lang="zh")
    hits = set(graph.subjects(SKOS.altLabel, term)) | set(graph.subjects(SKOS.prefLabel, term))
    display = [[key(s), str(graph.value(s, SKOS.prefLabel)), str(graph.value(s, DCTERMS.source))]
               for s in sorted(hits)]
    first = EX["RCV-01"]
    moved = original()
    moved.remove((first, SKOS.altLabel, term))
    moved.add((first, SKOS.prefLabel, term))
    copied = original()
    copied.add((first, SKOS.altLabel, graph.value(first, SKOS.prefLabel)))
    return {"搜索已收货": display, "原表": violations(graph),
            "移入首选栏": violations(moved), "首选值抄入替代栏": violations(copied)}


def lookup(graph):
    def find(pattern):
        query = "SELECT DISTINCT ?item WHERE { " + pattern + " } ORDER BY ?item"
        return [key(row[0]) for row in graph.query(query, initNs=PREFIXES)]

    return {
        "H 的直接上位": find("ex:H skos:broader ?item"),
        "H 的祖先": find("ex:H skos:broader+ ?item"),
        "只查 W": find("?item dct:subject ex:W"),
        "W 及下位": find("?item dct:subject/skos:broader* ex:W"),
        "D1 的主题": find("ex:D1 dct:subject ?item"),
    }


def topics():
    changed = original()
    changed.remove((EX.S, SKOS.broader, EX.W))
    changed.add((EX.S, SKOS.related, EX.W))
    return {"原目录": lookup(original()), "S 与 W 改为相关": lookup(changed)}


if __name__ == "__main__":
    run({"labels": labels, "topics": topics})
