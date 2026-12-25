#!/usr/bin/env python3
"""Compare the README and docs/ with the source, pyproject.toml and the tests.

Standard library only. The package is never imported.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (ROOT / "ovos_utterance_corrections_transformer" / "__init__.py").read_text(encoding="utf-8")
PAGES = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
         for p in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]}
FILES = {"corrections.json": "db", "word_corrections.json": "words_db", "regex_corrections.json": "regex_db"}

errors = []


def check(what, found, expected):
    if found != expected:
        errors.append(f"{what}: docs have {found!r}, code has {expected!r}")


def source_facts():
    tree = ast.parse(SOURCE)
    facts = {"config": {}, "files": set()}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "__init__":
            names = [a.arg for a in node.args.args][-len(node.args.defaults):]
            facts.update({n: ast.literal_eval(d) for n, d in zip(names, node.args.defaults)})
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
            facts["config"][node.args[0].value] = node.args[1].value
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.endswith(".json"):
            facts["files"].add(node.value.rsplit("/", 1)[-1])
        if isinstance(node, ast.Compare) and ast.unparse(node.left) == "len(pattern)":
            facts["max_pattern"] = node.comparators[0].value
        if isinstance(node, ast.Attribute) and ast.unparse(node.value) == "MatchStrategy":
            facts["strategy"] = node.attr
    return facts


def test_cases():
    """(tables set by the test, input list, asserted output list) per test method."""
    tree = ast.parse((ROOT / "tests" / "test_plug.py").read_text(encoding="utf-8"))
    cases = []
    for func in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")):
        if func.decorator_list:  # a mocked test is not an example
            continue
        tables, given, expected = {}, None, None
        for node in ast.walk(func):
            if isinstance(node, ast.Assign):
                target = ast.unparse(node.targets[0])
                # a computed table (the oversized pattern test) is not an example
                if target.startswith("self.plugin.") and target.endswith("db") \
                        and not any(isinstance(n, ast.BinOp) for n in ast.walk(node.value)):
                    tables[target.rsplit(".", 1)[-1]] = ast.literal_eval(node.value)
                if target == "utterances":
                    given = ast.literal_eval(node.value)
            if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.assertEqual" \
                    and ast.unparse(node.args[0]) == "transformed":
                expected = ast.literal_eval(node.args[1])
        cases.append((tables, given, expected))
    return cases


facts = source_facts()
cases = test_cases()
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
(entry_name,) = project["entry-points"]["opm.transformer.text"]
settings_name = facts["name"]
readme = PAGES["README.md"]

check("package name in install line",
      f"uv pip install {project['name'].replace('_', '-')}\n" in readme, True)

rows = dict(re.findall(r"^\| `(\w+)` \| `([^`]+)` \|", readme, re.M))
check("README settings table", {k: json.loads(v) for k, v in rows.items()}, facts["config"])
print(f"settings table: {len(rows)} keys")

file_rows = set(re.findall(r"^\| `(\w+\.json)` \|", readme, re.M))
check("README correction file table", file_rows, facts["files"])
check("file to table map of this script", set(FILES), facts["files"])
print(f"file table: {len(file_rows)} files")

blocks = 0
for page, text in PAGES.items():
    for body in re.findall(r"```json\n(.*?)```", text, re.S):
        data = json.loads(body)
        section = data.get("utterance_transformers")
        if section is None:
            continue
        blocks += 1
        known = {entry_name, settings_name, "order"}
        check(f"{page}: unknown keys in utterance_transformers", set(section) - known, set())
        if settings_name in section:
            check(f"{page}: settings block", section[settings_name], facts["config"])
        if "order" in section:
            check(f"{page}: order list has the entry point", entry_name in section["order"], True)
print(f"mycroft.conf blocks: {blocks}")

table = re.findall(r"^\| `(\w+\.json)` \| `(\{.*?\})` \| `(.*?)` \| `(.*?)` \|$",
                   PAGES["docs/corrections.md"], re.M)
check("rows in the example table", len(table), len(FILES))
for filename, content, given, output in table:
    wanted = (json.loads(content), [given], [output])
    found = any((t.get(FILES[filename]), i, o) == wanted for t, i, o in cases)
    check(f"docs/corrections.md example for {filename} is a test case", found, True)
print(f"example table: {len(table)} rows against {len(cases)} tests")

code = re.search(r"```python\n(.*?)```\n\n```text\n(.*?)```", readme, re.S)
tables, given = {}, None
for node in ast.walk(ast.parse(code.group(1))):
    if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]).startswith("plugin."):
        value = ast.literal_eval(node.value)
        if value:
            tables[node.targets[0].attr] = value
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "plugin.transform":
        given = ast.literal_eval(node.args[0])
output = ast.literal_eval(code.group(2).strip())
check("README Python example is a test case", (tables, given, output) in cases, True)
print("README Python example: compared with the tests")

config_page = PAGES["docs/configuration.md"]
call = re.search(r'UtteranceCorrectionsPlugin\(name="([^"]+)", priority=(\d+)\)', config_page)
check("constructor defaults", (call.group(1), int(call.group(2))), (settings_name, facts["priority"]))
check("priority in prose", f"has priority {facts['priority']}." in config_page, True)
check("entry point in prose", f"`{entry_name}` in the entry point group `opm.transformer.text`" in config_page, True)
corrections = PAGES["docs/corrections.md"]
check("pattern limit", f"more than {facts['max_pattern']} characters" in corrections, True)
check("similarity measure", "Damerau-Levenshtein" in corrections, facts["strategy"].startswith("DAMERAU_LEVENSHTEIN"))
print("constructor, priority, entry point, pattern limit, similarity measure: compared")

for error in errors:
    print("FAIL", error)
print(f"pages: {len(PAGES)}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
