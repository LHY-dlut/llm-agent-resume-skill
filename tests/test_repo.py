"""Deterministic asset checks only. These do not run models or certify resume claims."""
from __future__ import annotations

import json
import re
import statistics
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "llm-agent-resume"
sys.path.insert(0, str(ROOT / "scripts"))
from export_prompt import END, OUTPUT, SOURCE, START, render_prompt  # noqa: E402

README = ROOT / "README.md"
TEMPLATES = {SKILL / "templates" / name for name in (
    "internship-log.md", "project-intake.md", "resume-project.md",
)}
EXAMPLES = {SKILL / "examples" / name for name in (
    "internship-story.md", "rag-before-after.md", "post-training-before-after.md",
)}
REFERENCES = {SKILL / "references" / name for name in (
    "sources.md", "evidence-and-metrics.md", "decisions-and-interviews.md", "resume-review.md",
)}
DEMO = SKILL / "examples/demo-metrics.json"
TRAINING = SKILL / "examples/post-training-before-after.md"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def marked(path: Path, start: str, end: str) -> str:
    text = read(path)
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"Expected one marker pair in {path.name}")
    snippet, sep, _ = text.partition(start)[2].partition(end)
    if not sep or not snippet.strip():
        raise ValueError(f"Empty or reversed markers in {path.name}")
    return snippet.strip()


def local_targets(path: Path) -> set[Path]:
    """Resolve local Markdown links. Skip example code, web URLs and heading anchors."""
    text = re.sub(r"(?ms)^(`{3}|~~~).*?^\1[^\n]*$", "", read(path))
    text = re.sub(r"`[^`\n]*`", "", text)
    targets = set()
    for target in re.findall(r'\]\(\s*(<[^>\n]+>|[^\s)]+)(?:\s+"[^"]*")?\s*\)', text):
        parsed = urlsplit(target.strip("<>"))
        if parsed.scheme == "file" or len(parsed.scheme) == 1:
            raise ValueError(f"Machine-specific path in {path.name}: {target}")
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        relative = unquote(parsed.path)
        if relative.startswith(("/", "\\")):
            raise ValueError(f"Expected a relative link in {path.name}: {target}")
        targets.add((path.parent / relative).resolve())
    return targets


class RepositoryTests(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = {
            README, ROOT / "LICENSE", ROOT / "CHANGELOG.md", ROOT / ".gitignore",
            ROOT / ".github/workflows/validate.yml", ROOT / "scripts/export_prompt.py",
            ROOT / "tests/behavior-cases.md", ROOT / "skills/llm_agent_resume_prompt.md",
            SKILL / "SKILL.md", SKILL / "agents/openai.yaml", DEMO,
            *TEMPLATES, *EXAMPLES, *REFERENCES,
        }
        for path in sorted(required):
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.is_file())
                self.assertTrue(read(path).strip())

    def test_frontmatter_and_skill_name(self) -> None:
        text = read(SOURCE)
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text[4:].split("\n---\n", 1)[0]
        name = re.search(r"^name:[ \t]*(.+)$", frontmatter, re.MULTILINE)
        description = re.search(r"^description:[ \t]*(.+)$", frontmatter, re.MULTILINE)
        self.assertIsNotNone(name)
        self.assertIsNotNone(description)
        assert name is not None and description is not None
        value = name.group(1).strip()
        self.assertRegex(value, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertLessEqual(len(value), 64)
        self.assertEqual(value, SKILL.name)
        self.assertIn("$" + value, read(SKILL / "agents/openai.yaml"))
        self.assertTrue(1 <= len(description.group(1).strip()) <= 1024)
        self.assertLess(len(text.splitlines()), 500)

    def test_generated_prompt_is_current_and_standalone(self) -> None:
        prompt = read(OUTPUT)
        self.assertEqual(prompt, render_prompt(read(SOURCE)))
        # The generator credit may name the source. The instructions must stand alone.
        body = re.sub(r"\A<!--[^\n]*-->\n", "", prompt)
        self.assertTrue(body.strip())
        self.assertNotIn("RESOURCE_INDEX_", body)
        self.assertFalse(local_targets(OUTPUT))
        self.assertNotRegex(body, r"(?i)SKILL\.md|(?:skills|templates|references|examples|agents)[/\\]")
        for resource in TEMPLATES | EXAMPLES | REFERENCES | {DEMO}:
            self.assertNotIn(resource.name, body)

    def test_export_preserves_instructions_on_both_sides_of_index(self) -> None:
        source = f"---\nname: temp-skill\n---\nBefore\n{START}\nOptional\n{END}\nAfter"
        output = render_prompt(source.replace("\n", "\r\n"))
        self.assertRegex(output, r"Before\s+After")
        self.assertNotIn("Optional", output)
        self.assertNotIn("temp-skill", output)

    def test_export_check_cli(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/export_prompt.py"), "--check"],
            capture_output=True, text=True, encoding="utf-8", timeout=15, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OK:", result.stdout)

    def test_export_rejects_malformed_source(self) -> None:
        header = "---\nname: x\n---\n"
        for bad in [
            "no metadata", "---\nname: x\n", header + "body", header + START,
            header + END + START, header + START + END + START + END,
        ]:
            with self.subTest(source=bad), self.assertRaises(ValueError):
                render_prompt(bad)

    def test_relative_markdown_links(self) -> None:
        ignored = {".git", ".agents", ".claude", ".venv", "outputs", "private", "evidence-private"}
        for path in ROOT.rglob("*.md"):
            if ignored.intersection(path.relative_to(ROOT).parts):
                continue
            boundary = SKILL if path.is_relative_to(SKILL) else ROOT
            for target in local_targets(path):
                with self.subTest(file=path.relative_to(ROOT), target=target):
                    self.assertTrue(target.is_relative_to(boundary))
                    self.assertTrue(target.exists())

    def test_skill_resources_are_reachable(self) -> None:
        seen = set()
        pending = {SOURCE}
        while pending:
            path = pending.pop()
            self.assertTrue(path.is_relative_to(SKILL), path)
            self.assertTrue(path.is_file(), path)
            seen.add(path)
            if path.suffix == ".md":
                pending.update(local_targets(path) - seen)
        self.assertFalse((TEMPLATES | EXAMPLES | REFERENCES | {DEMO}) - seen)

    def test_five_layer_template_order(self) -> None:
        snippet = marked(SKILL / "templates/resume-project.md", "<!-- TEMPLATE_START -->", "<!-- TEMPLATE_END -->")
        labels = ["- 底盘层：", "- 架构层：", "- 治理层：", "- 评测层：", "项目成果：", "边界说明："]
        positions = [snippet.index(label) for label in labels]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(sum(line.startswith("- ") for line in snippet.splitlines()), 4)

    def test_readme_links_directly_to_examples_templates_and_prompt(self) -> None:
        self.assertFalse((TEMPLATES | EXAMPLES | {OUTPUT, SKILL / "references/resume-review.md"}) - local_targets(README))

    def test_readme_does_not_duplicate_examples_or_template(self) -> None:
        readme = " ".join(read(README).split())
        for path, kind in [
            (SKILL / "examples/rag-before-after.md", "RESUME"),
            (TRAINING, "RESUME"),
            (SKILL / "templates/resume-project.md", "TEMPLATE"),
        ]:
            with self.subTest(path=path.name):
                snippet = marked(path, f"<!-- {kind}_START -->", f"<!-- {kind}_END -->")
                self.assertNotIn(" ".join(snippet.split()), readme)
        story = read(SKILL / "examples/internship-story.md")
        self.assertNotIn(" ".join(story.split()), readme)

    def test_demo_provenance_is_explicit(self) -> None:
        data = json.loads(read(DEMO))
        self.assertIs(data["synthetic"], True)
        self.assertIs(data["training_executed"], False)
        self.assertIs(data["questions_or_model_outputs_provided"], False)
        self.assertIn("DEMO", data["warning"])
        for path in (README, TRAINING, SKILL / "examples/internship-story.md"):
            with self.subTest(path=path.name):
                self.assertRegex(read(path), r"合成|假设|虚构|DEMO")

    def test_demo_arithmetic_and_ranges(self) -> None:
        data = json.loads(read(DEMO))
        configs = data["configs"]
        self.assertEqual(set(configs), {"G0", "G1", "G2", "G3", "G4"})
        self.assertEqual(len(set(data["training_seeds"])), len(data["training_seeds"]))
        table = {}
        for line in read(TRAINING).splitlines():
            if re.match(r"^\|\s*G\d+\s*\|", line):
                name, *cells = (cell.strip() for cell in line.strip().strip("|").split("|"))
                self.assertNotIn(name, table)
                self.assertEqual([cell.endswith("%") for cell in cells], [True, True, False, False])
                table[name] = [float(cell.removesuffix("%")) for cell in cells]
        self.assertEqual(set(table), set(configs))
        keys = ["pass_at_1_pct", "pass_at_8_pct", "dev_threshold_steps", "gpu_hours"]
        for name, rows in configs.items():
            self.assertCountEqual([row["seed"] for row in rows], data["training_seeds"])
            for key, value in zip(keys, table[name]):
                with self.subTest(config=name, metric=key):
                    self.assertAlmostEqual(statistics.mean(row[key] for row in rows), value)
            for row in rows:
                self.assertTrue(0 <= row["pass_at_1_pct"] <= row["pass_at_8_pct"] <= 100)
                self.assertTrue(0 < row["dev_threshold_steps"] <= data["fixed_optimizer_steps"])
                self.assertGreater(row["gpu_hours"], 0)

    def test_behavior_cases_are_complete_and_independent(self) -> None:
        text = read(ROOT / "tests/behavior-cases.md")
        cases = re.split(r"^## (?=B\d+ )", text, flags=re.MULTILINE)[1:]
        self.assertGreaterEqual(len(cases), 38)
        prompts = set()
        for number, case in enumerate(cases, 1):
            title, _, body = case.partition("\n")
            with self.subTest(case=title):
                self.assertTrue(title.startswith(f"B{number:02d} "))
                fields = re.findall(r"^- (输入|续答|期望|禁止)[^\S\n]+(\S.*)$", body, re.MULTILINE)
                self.assertIn([key for key, _ in fields], [
                    ["输入", "期望", "禁止"], ["输入", "续答", "期望", "禁止"],
                ])
                prompt = dict(fields)["输入"]
                self.assertNotIn(prompt, prompts)
                self.assertNotRegex(prompt, r"同上|上一案例|参见\s*B\d+")
                prompts.add(prompt)

    def test_no_input_image_or_private_evidence_is_bundled(self) -> None:
        forbidden_dirs = {"private", "evidence-private", "outputs"}
        for path in ROOT.rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(ROOT)
            self.assertFalse(any(part in forbidden_dirs for part in relative.parts))
            self.assertNotIn(path.suffix.lower(), {".jpg", ".jpeg", ".png", ".pdf", ".docx"})
            self.assertNotEqual(path.name, ".env")


if __name__ == "__main__":
    unittest.main()
