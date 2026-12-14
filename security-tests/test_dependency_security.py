"""Check dependency floors without installing packages or importing the application."""
from pathlib import Path
import xml.etree.ElementTree as ET
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def version(value):
    match = re.fullmatch(r"[~^]?(\d+(?:\.\d+)*)(?:\.Final|\.RELEASE)?", value)
    if not match:
        raise ValueError(f"Expected a numeric release, got {value!r}")
    return tuple(map(int, match[1].split(".")))


def maven(path, key):
    project = ET.parse(ROOT / path)
    if key.endswith(".version"):
        return [node.text.strip() for node in project.findall(f".//{{*}}properties/{{*}}{key}")]
    return [dep.findtext("{*}version").strip()
            for dep in project.findall(".//{*}dependency")
            if dep.findtext("{*}artifactId") == key and dep.findtext("{*}version")]


class DependencySecurity(unittest.TestCase):
    def test_junit(self):
        values = maven("pom.xml", "junit")
        self.assertTrue(values, "Missing  junit")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.13.2"))


if __name__ == "__main__":
    unittest.main()
