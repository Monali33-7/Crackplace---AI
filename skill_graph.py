from pathlib import Path
import re

from rdflib import Graph, Namespace, RDFS

EX = Namespace("http://crackplace.example/skills#")
ONTOLOGY_PATH = Path(__file__).parent / "ontology" / "skills.ttl"


def load_graph(path: Path = ONTOLOGY_PATH) -> Graph:
    g = Graph()
    g.parse(path, format="turtle")
    return g


def _key(name: str) -> str:
    return name.strip().lower()


def canonical_name(g: Graph, name: str) -> str:
    """Map a skill name or alias (e.g. 'Model Context Protocol') to its label ('MCP')."""
    wanted = _key(name)
    for skill, label in g.subject_objects(RDFS.label):
        if _key(str(label)) == wanted:
            return str(label)
    for skill, alias in g.subject_objects(EX.alsoCalled):
        if _key(str(alias)) == wanted:
            return str(g.value(skill, RDFS.label))
    return name.strip()


def prerequisites(g: Graph, name: str) -> list[str]:
    """All skills needed before this one, including prerequisites of prerequisites."""
    label = canonical_name(g, name)
    skill = next((s for s, l in g.subject_objects(RDFS.label) if str(l) == label), None)
    if skill is None:
        return []
    query = """
        SELECT DISTINCT ?label WHERE {
            ?skill ex:requires+ ?req .
            ?req rdfs:label ?label .
        }
    """
    rows = g.query(
        "PREFIX ex: <http://crackplace.example/skills#> "
        "PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> "
        + query.replace("?skill", f"<{skill}>"),
    )
    return sorted(str(r.label) for r in rows)


def learning_order(g: Graph, skills: list[str]) -> list[str]:
    """Sort skills so the ones with fewer prerequisites come first."""
    return sorted(skills, key=lambda s: (len(prerequisites(g, s)), s.lower()))


def skills_mentioned(g: Graph, text: str) -> list[str]:
    """Ontology skills whose name or alias appears as a whole word in the text."""
    found = []
    names = [(str(label), str(label)) for _, label in g.subject_objects(RDFS.label)]
    names += [(str(alias), str(g.value(skill, RDFS.label))) for skill, alias in g.subject_objects(EX.alsoCalled)]
    for term, label in names:
        pattern = r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])"
        if re.search(pattern, text, flags=re.IGNORECASE) and label not in found:
            found.append(label)
    return sorted(found)
