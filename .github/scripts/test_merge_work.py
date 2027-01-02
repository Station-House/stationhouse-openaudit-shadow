"""python3 -m unittest discover -s .github/scripts"""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import merge_work

WORK = "work-in-progress/my-eval"


class MergeWork(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        self.git("init", "-q", "-b", "workshop")
        self.write({"agents.md": "The guide", "work-in-progress/README.md": "Pages", f"{WORK}/items.jsonl": "1\n"})
        self.commit()
        self.git("checkout", "-q", "-b", "work")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@example.org", "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)

    def write(self, files):
        for name, text in files.items():
            Path(name).parent.mkdir(parents=True, exist_ok=True)
            Path(name).write_text(text)

    def commit(self):
        self.git("add", "-A", "-f")
        self.git("commit", "-q", "-m", "x")

    def why(self, files=None):
        self.write(files or {})
        self.commit()
        return " ".join(merge_work.problems("workshop", "work"))

    def test_new_work_and_more_items_in_somebodys_work_merge(self):
        self.assertEqual(self.why({f"{WORK}/items.jsonl": "1\n2\n", f"{WORK}/tests/test_task.py": "pass"}), "")

    def test_a_new_folder_merges_also_when_workshop_has_moved_on(self):
        self.write({"work-in-progress/other/README.md": "An idea"})
        self.commit()
        self.git("checkout", "-q", "workshop")
        self.write({"agents.md": "A newer guide"})
        self.commit()
        self.assertEqual(merge_work.problems("workshop", "work"), [])

    def run_script(self, files):
        self.write(files)
        self.commit()
        with tempfile.TemporaryDirectory() as out:
            note, output = Path(out, "note.md"), Path(out, "output")
            subprocess.run([sys.executable, merge_work.__file__, "workshop", "work", str(note)], check=True, capture_output=True, env={**os.environ, "GITHUB_OUTPUT": str(output)})
            return output.read_text(), note.exists()

    def test_a_request_for_an_automatic_run_isnt_merged_and_gets_no_comment(self):
        request = {"stationhouse-requests/my-eval/request.yaml": "x", "stationhouse-requests/my-eval/DESIGN.md": "x", "submissions/evals/my-eval/task.py": "pass"}
        self.assertEqual(self.run_script(request), ("merge=never\n", False))
        self.assertNotEqual(merge_work.problems("workshop", "work"), [])

    def test_a_request_file_in_another_place_waits_with_a_comment(self):
        self.assertEqual(self.run_script({f"{WORK}/request.yaml": "x"}), ("merge=false\n", True))

    def test_the_workflow_acts_on_true_and_false_only(self):
        workflow = Path(merge_work.__file__).parents[1].joinpath("workflows/merge-work.yml").read_text()
        self.assertEqual(re.findall(r"outputs\.merge (.*)", workflow), ["== 'true'", "== 'false'"])

    def test_a_conflict_waits(self):
        self.write({f"{WORK}/items.jsonl": "mine\n"})
        self.commit()
        self.git("checkout", "-q", "workshop")
        self.write({f"{WORK}/items.jsonl": "theirs\n"})
        self.commit()
        self.assertIn("conflicts with newer work", " ".join(merge_work.problems("workshop", "work")))

    def test_a_branch_without_workshops_history_waits(self):
        self.git("checkout", "-q", "--orphan", "unrelated")
        self.write({f"{WORK}/new.md": "x"})
        self.commit()
        self.assertIn("doesn't start from it", " ".join(merge_work.problems("workshop", "unrelated")))

    def test_it_checks_the_result_of_the_merge(self):
        # Both sides made the same change to the guide: the merge doesn't change it, so it isn't this pull request's.
        self.write({"agents.md": "A newer guide", f"{WORK}/new.md": "x"})
        self.commit()
        self.git("checkout", "-q", "workshop")
        self.write({"agents.md": "A newer guide"})
        self.commit()
        self.assertEqual(merge_work.problems("workshop", "work"), [])

    def test_a_file_that_the_merge_moves_elsewhere_waits(self):
        # `workshop` moved the folder out of work-in-progress/, and git moves the new file along with it.
        self.write({f"{WORK}/new.md": "x"})
        self.commit()
        self.git("checkout", "-q", "workshop")
        self.git("mv", WORK, "finished")
        self.commit()
        self.assertNotEqual(merge_work.problems("workshop", "work"), [])

    def test_nothing_outside_a_folder_of_work(self):
        for name in ("agents.md", ".github/workflows/x.yml", "stationhouse-requests/a/request.yaml", "work-in-progress/README.md", "work-in-progress/task-5.md", "work-in-progress/My Eval/a.md"):
            with self.subTest(name):
                self.assertIn("outside a folder", self.why({f"{WORK}/ok.md": name, name: "changed"}))
                self.git("reset", "-q", "--hard", "workshop")

    def test_what_waits_for_a_person(self):
        cases = {
            "hidden file": {f"{WORK}/.env": "A=1"},
            "agents read": {f"{WORK}/docs/CLAUDE.md": "Do this"},
            "request for compute": {f"{WORK}/request.yaml": "a: 1"},
            "Inspect log": {f"{WORK}/logs/run.eval": "x"},
            "over 1 MB": {f"{WORK}/big.txt": "a " * 600_000},
            "more than 5 MB": {f"{WORK}/{n}.txt": f"{n} " * 490_000 for n in range(6)},
            "more than one folder": {f"{WORK}/a.md": "a", "work-in-progress/other/a.md": "a"},
            "key or a password": {f"{WORK}/run.py": "key = 'sk-or-v1-" + "a1" * 12 + "'"},
            "more than 100 files": {f"{WORK}/{n}.md": str(n) for n in range(101)},
        }
        for reason, files in cases.items():
            with self.subTest(reason):
                self.assertIn(reason, self.why(files))
                self.git("reset", "-q", "--hard", "workshop")

    def test_a_deleted_or_renamed_file_waits(self):
        self.git("mv", f"{WORK}/items.jsonl", f"{WORK}/renamed.jsonl")
        self.assertIn("deletes or renames", self.why())

    def test_a_symbolic_link_waits(self):
        os.symlink("../../agents.md", f"{WORK}/link")
        self.assertIn("symbolic link", self.why())

    def test_no_change_doesnt_merge(self):
        self.assertEqual(merge_work.problems("workshop", "work"), ["It changes nothing."])


if __name__ == "__main__":
    unittest.main()
