"""Run with: python -m unittest discover -s tests -v   (from the repo root)"""
import os
import subprocess
import unittest

from src.inference import prompts
from src.inference.parallel import output_name
from src.inference.taxonomy import build_prompt, extract_json_dict, parse_prediction, valid_labels

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = prompts.kmetty2026()
LABELS = valid_labels(TEMPLATE)


class TestPrompt(unittest.TestCase):
    def test_nineteen_labels_of_the_codebook_of_9_december(self):
        from src.inference.taxonomy import label_list
        labels = label_list(TEMPLATE)
        self.assertEqual((len(labels), len(LABELS)), (19, 19))
        self.assertIn("Login data", LABELS)
        self.assertEqual(labels[5:7], ["Extended profile: settings", "Extended profile: optional personal information"])
        self.assertEqual(labels[11:13], ["Passive consumption and exposure: platform-chosen content", "Passive consumption and exposure: followed content"])
        self.assertEqual([labels[13], labels[-1]], ["Unshared content: structured data", "Unshared content: free text and media"])
        self.assertNotIn("Extended profile (settings)", LABELS)
        self.assertIn("Only the 19 numbered labels", TEMPLATE)

    def test_five_valid_examples(self):
        import json, re
        from src.inference.taxonomy import validate_record
        examples = [json.loads(m.group(1)) for m in re.finditer(r"^Output: (.*)$", TEMPLATE, re.M)]
        self.assertEqual(len(examples), 5)
        for rec in examples:
            self.assertEqual(validate_record(rec, LABELS, n=5), [])

    def test_platform_is_given_to_the_model(self):
        self.assertIn("# Platform\n{PLATFORM}\n\n# Path to classify\n{PATH}", TEMPLATE)
        self.assertIn("# Platform\nTikTok\n\n# Path to classify\na/b.json", build_prompt(TEMPLATE, "a/b.json", "TikTok"))

    def test_decision_rules_of_the_new_categories(self):
        self.assertIn("Passive consumption and exposure: platform-chosen content vs. Passive consumption and exposure: followed content", TEMPLATE)
        self.assertIn("Unshared content: structured data vs. Unshared content: free text and media", TEMPLATE)

    def test_build_prompt_keeps_json_braces(self):
        out = build_prompt(TEMPLATE, "a/b.json")
        self.assertTrue(out.rstrip().endswith("a/b.json"))
        self.assertNotIn("{PATH}", out.split("# Path to classify")[1])


class TestParse(unittest.TestCase):
    GOOD = '{"path": "a", "predictions": [{"label": "Login data", "confidence": 90}], "rationale": "r"}'

    def test_plain(self):
        self.assertIsNotNone(parse_prediction(self.GOOD, LABELS))

    def test_text_and_think_around(self):
        self.assertIsNotNone(parse_prediction("reasoning {x} </think> sure: " + self.GOOD + " bye", LABELS))

    def test_unknown_label(self):
        self.assertIsNone(parse_prediction('{"predictions": [{"label": "Foo"}]}', LABELS))

    def test_not_json_or_not_str(self):
        self.assertIsNone(parse_prediction("nothing", LABELS))
        self.assertIsNone(parse_prediction(None, LABELS))
        self.assertIsNone(parse_prediction('{"predictions": []}', LABELS))


class TestExtract(unittest.TestCase):
    def test_object_inside_array(self):
        raw = 'think </think> [\n{"estimated_path": "a/b"}\n]'
        self.assertEqual(extract_json_dict(raw), {"estimated_path": "a/b"})

    def test_none(self):
        self.assertIsNone(extract_json_dict("no json"))
        self.assertIsNone(extract_json_dict(None))


class TestOutputName(unittest.TestCase):
    PATTERNS = [
        "{platform}_{n}_class_ids_kmetty2026_ES_NL_gpt-oss-20b_tp1x4tp.json",
        "{platform}_{n}_std_ids_ES_NL_gpt-oss-20b_tp1x4tp.json",
        "{stem}_out.json",
    ]
    FILE = "facebook_merged_structures_12.csv"

    def test_python(self):
        self.assertEqual(output_name(self.PATTERNS[0], "facebook", self.FILE),
                         "facebook_12_class_ids_kmetty2026_ES_NL_gpt-oss-20b_tp1x4tp.json")
        self.assertEqual(output_name(self.PATTERNS[2], "facebook", self.FILE), "facebook_merged_structures_12_out.json")

    def test_launcher_matches_python(self):
        """Extract output_name() from parallel_llm.sh and run it, so the two cannot drift apart."""
        launcher = os.path.join(ROOT, "launchers", "parallel_llm.sh")
        for pattern in self.PATTERNS:
            script = (
                'src=$(sed -n "/^output_name() {/,/^}/p" ' + launcher + ');'
                'OUTPUT_PATTERN="$1";'
                'eval "$src"; output_name facebook ' + self.FILE
            )
            out = subprocess.run(["bash", "-c", script, "_", pattern], capture_output=True, text=True, check=True).stdout.strip()
            self.assertEqual(out, output_name(pattern, "facebook", self.FILE))


class TestRunBucketLayout(unittest.TestCase):
    def test_platform_subfolders(self):
        """A job over several platforms (INPUT_GLOB='*/*.csv') writes <output>/<platform>/<name>."""
        import tempfile
        from src.inference.parallel import run_bucket

        with tempfile.TemporaryDirectory() as out:
            run_bucket(["facebook/facebook_smoke_5.csv", "x/x_smoke_5.csv"], "/src/smoke", out, "gpu0",
                       lambda src, dst: open(dst, "w").write("[]"), "{platform}_{n}_out.json")
            self.assertTrue(os.path.exists(os.path.join(out, "facebook", "facebook_5_out.json")))
            self.assertTrue(os.path.exists(os.path.join(out, "x", "x_5_out.json")))

    def test_flat_folder_uses_source_folder_name(self):
        import tempfile
        from src.inference.parallel import run_bucket

        with tempfile.TemporaryDirectory() as out:
            run_bucket(["facebook_merged_structures_3.csv"], "/src/facebook", out, "gpu0",
                       lambda src, dst: open(dst, "w").write("[]"), "{platform}_{n}_out.json")
            self.assertTrue(os.path.exists(os.path.join(out, "facebook_3_out.json")))


if __name__ == "__main__":
    unittest.main()
