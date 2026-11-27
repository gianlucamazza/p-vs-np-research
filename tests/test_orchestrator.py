"""Verify job budgets, dependency edges and deterministic outcome propagation."""
import hashlib
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from orchestrator import run


def job(key, code="print('ok')", deps=(), timeout=5):
    return {"id": key, "argv": ["@python", "-c", code], "timeout_seconds": timeout,
            "requires": list(deps)}


class ScheduleTest(unittest.TestCase):
    def test_failed_predecessor_blocks_only_its_descendants(self):
        jobs = [job("z-producer", "raise SystemExit(17)"),
                job("m-child", deps=["z-producer"]),
                job("a-grandchild", deps=["m-child"]), job("separate")]
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            result = {r["id"]: r for r in run.schedule(jobs, workers=2)}
        self.assertEqual({k:v["status"] for k,v in result.items()},
                         {"z-producer": "FAIL", "m-child": "BLOCKED",
                          "a-grandchild": "BLOCKED", "separate": "PASS"})
        self.assertEqual(result["z-producer"]["exit_code"], 17)
        self.assertEqual(result["separate"]["stdout_sha256"], hashlib.sha256(b"ok\n").hexdigest())

    def test_invalid_ids_and_missing_dependencies(self):
        for invalid in ([job("a"), job("a")], [job("a", deps=["absent"])]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                run.schedule(invalid, workers=1)

    def test_cycle_checked_before_any_job_executes(self):
        cyclic = [job("a-failure", "raise SystemExit(17)"),
                  job("b", deps=["a-failure", "c"]), job("c", deps=["b"])]
        with patch.object(run, "execute", side_effect=AssertionError("job started before DAG check")):
            with self.assertRaises(ValueError):
                run.schedule(cyclic, workers=1)

    def test_wall_budget_terminates_a_job_and_blocks_child(self):
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            result = run.schedule([job("a", "import time; time.sleep(5)", timeout=0.05),
                                   job("b", deps=["a"])], workers=1)
        self.assertEqual([r["status"] for r in result], ["FAIL", "BLOCKED"])
        self.assertIn("timed out", result[0]["diagnostic"])
