import unittest
from copy import deepcopy
from algorithms.resolution import check_certificate, proper_binary_clauses, search


class CertificateTests(unittest.TestCase):
    def setUp(self):
        self.formula = proper_binary_clauses(2)
        self.proof = search(2, self.formula, 2)
        self.assertTrue(check_certificate(2, self.formula, self.proof))

    def test_future_reference(self):
        altered = deepcopy(self.proof)
        altered[-1]["parents"][0] = len(self.proof) - 1
        with self.assertRaises(ValueError):
            check_certificate(2, self.formula, altered)

    def test_checker_rejects_invented_empty_clause(self):
        with self.assertRaises(ValueError):
            check_certificate(2, [[1], [1, 2]], [
                {"input": 0, "clause": [1]}, {"input": 1, "clause": [1, 2]},
                {"parents": [0, 1], "pivot": 1, "clause": []}])

    def test_references_and_end(self):
        for bad in ([{"input": -1, "clause": []}], self.proof[:-1],
                    [{"input": True, "clause": self.formula[1]}]):
            with self.assertRaises(ValueError):
                check_certificate(2, self.formula, bad)

    def test_malformed_json(self):
        for value in ({}, "", None):
            with self.assertRaises(ValueError):
                check_certificate(0, [value], [{"input": 0, "clause": value}])

    def test_empty_input_and_width(self):
        self.assertIsNone(search(0, [], 2))
        self.assertTrue(check_certificate(0, [[]], search(0, [[]], 0)))
        self.assertIsNone(search(2, self.formula, 1))
