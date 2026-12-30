"""Prueba de punta a punta sobre datos SINTÉTICOS. Correr: python3 tests/test_pipeline.py"""
import copy
import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests/fixtures"
HASH = hashlib.sha256((ROOT / "prompts/extract_study_v1.md").read_bytes()).hexdigest()
BASE = json.loads((FIX / "extractions/batch_01.json").read_text(encoding="utf-8"))


def run(script, *args):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / script), *map(str, args)], capture_output=True, text=True, timeout=60)


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmpdir = tempfile.TemporaryDirectory()
        cls.tmp = Path(cls.tmpdir.name)
        cls.prep = run("03_prepare_batches.py", "--log", FIX / "screening_log.csv", "--fulltext", FIX / "fulltext",
                       "--out", cls.tmp / "batches", "--batch-size", 2, "--expect", 3)

    @classmethod
    def tearDownClass(cls):
        cls.tmpdir.cleanup()

    def validate(self, mutate=None, prompt_hash=HASH):
        doc = copy.deepcopy(BASE)
        doc["prompt_hash"] = prompt_hash
        if mutate:
            mutate(doc["results"])
        work = Path(tempfile.mkdtemp(dir=self.tmp))
        (work / "ext").mkdir()
        (work / "ext/batch_01.json").write_text(json.dumps(doc), encoding="utf-8")
        proc = run("04_validate_extraction.py", "--batches", self.tmp / "batches", "--extractions", work / "ext", "--out", work, "--report", work / "r.json")
        self.assertIn(proc.returncode, (0, 1), proc.stderr)
        self.assertEqual(proc.stderr, "")
        return proc, read(work / "studies_audit.csv"), read(work / "study_arms_outcomes.csv"), json.loads((work / "r.json").read_text(encoding="utf-8"))

    def test_batches(self):
        self.assertEqual(self.prep.returncode, 0, self.prep.stdout + self.prep.stderr)
        docs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((self.tmp / "batches").glob("*.json"))]
        self.assertEqual([len(d["items"]) for d in docs], [2, 1])
        items = [i for d in docs for i in d["items"]]
        self.assertEqual([i["study_id"] for i in items], ["S001", "S002", "S003"])
        for i in items:
            self.assertLessEqual(len(i["snippet"].encode()), 24_000)
            self.assertNotIn("Valve Index", i["snippet"])  # la bibliografía queda afuera
        self.assertIn("Meta Quest 2 | 23.4 | 18.7", items[0]["snippet"])
        self.assertGreater((FIX / "fulltext/10.0000_synthetic.c.txt").stat().st_size, 40_000)
        self.assertIn("median SSQ score was 12.5", items[2]["snippet"])
        self.assertGreater(items[2]["coverage"]["rep_optics_eye_relief_fov"]["fulltext"], 0)

    def test_expect_mismatch_writes_nothing(self):
        proc = run("03_prepare_batches.py", "--log", FIX / "screening_log.csv", "--fulltext", FIX / "fulltext", "--out", self.tmp / "no", "--expect", 332)
        self.assertEqual(proc.returncode, 1)
        self.assertFalse((self.tmp / "no").exists())

    def test_compile(self):
        proc, studies, arms, report = self.validate()
        self.assertEqual(proc.returncode, 1)  # hay una fila en cuarentena
        s = {r["study_id"]: r for r in studies}
        self.assertEqual(set(s), {"S001", "S002", "S003"})
        # Calculado a mano. S001 (Quest 2 + Vive): 3 de 7. S002 (Rift CV1): 1 de 4. S003 (Oculus Go): 0 de 4.
        self.assertEqual([s[k]["rci_pct"] for k in sorted(s)], ["42.86", "25.0", "0.0"])
        na = lambda r: {k for k, v in r.items() if v == "NA"}
        self.assertEqual(na(s["S001"]), set())
        self.assertEqual(na(s["S002"]), {"rep_execution_mode", "rep_display_mode_vr_mr", "rep_refresh_configured"})
        self.assertEqual(na(s["S003"]), {"rep_execution_mode", "rep_display_mode_vr_mr", "rep_ipd_handling"})
        # Verifica poda de citas cuando un indicador pasa a NA
        _, studies_na, _, _ = self.validate(lambda r: (
            r[1]["study"].update(rep_execution_mode=1),
            r[1]["study"]["quote_reporting_evidence"].update(rep_execution_mode="Participants wore an Oculus Rift CV1.")
        ))
        s2_na = next(r for r in studies_na if r["study_id"] == "S002")
        self.assertEqual(s2_na["rep_execution_mode"], "NA")
        self.assertNotIn("rep_execution_mode", json.loads(s2_na["quote_reporting_evidence"]))
        a = {(r["study_id"], r["arm_id"]): r for r in arms}
        self.assertEqual(set(a), {("S001", "A1"), ("S001", "A2"), ("S002", "A1"), ("S003", "A1")})
        self.assertEqual((a["S002", "A1"]["score_sd"], a["S002", "A1"]["sd_converted_from_se"]), ("10.0", "true"))  # 2.5 * sqrt(16)
        self.assertEqual((a["S003", "A1"]["score_iqr"], a["S003", "A1"]["score_mean"]), ("16.0", "NR"))  # 21 - 5
        held = report["studies"]["S002"]["quarantined_arms"]
        self.assertEqual([(h["arm_id"], h["score_mean"]) for h in held], [("A2", 250.0)])
        self.assertEqual([s[k]["human_audit_sample"] for k in sorted(s)], ["not_sampled", "targeted_outlier", "targeted_outlier"])

    def test_barriers(self):
        arm = lambda **kw: lambda r: r[0]["arms"][0].update(kw)
        study = lambda **kw: lambda r: r[0]["study"].update(kw)
        cases = {
            "QUOTE_NOT_FOUND": arm(quote_hardware="We used a Meta Quest 2 at full resolution."),
            "SCORE_NOT_IN_QUOTE": arm(score_mean=24.4),
            "HMD_NOT_IN_DATASET_A": arm(hmd_id="NR"),
            "REP_WITHOUT_QUOTE": study(rep_optics_eye_relief_fov=1),
            "QUOTE_WITHOUT_REP": study(rep_ipd_handling=0),
            "ARM_VS_REP": lambda r: (r[0]["study"].update(rep_refresh_configured=0), r[0]["study"]["quote_reporting_evidence"].pop("rep_refresh_configured")),
            "FORMULA_VS_INSTRUMENT": arm(scale_formula_enum="VRSQ_kim_0_100"),
            "DUPLICATE_ARM_ROW": lambda r: r[0]["arms"][1].update(arm_id="A1"),
            "SCORE_FROM_FIGURE": arm(score_source_location="figure_only_unextractable"),
            "UNKNOWN_STUDY": study(study_id="S999"),
            "DUPLICATE_STUDY": lambda r: r.insert(0, copy.deepcopy(r[0])),
        }
        for bad in ({"rep_execution_mode": "NA"}, {"rci_pct": 50}, {"n_total_analyzed": None}, {"design_type": "crossover"}):
            cases["SCHEMA " + next(iter(bad))] = study(**bad)
        for name, mutate in cases.items():
            with self.subTest(name):
                _, studies, _, report = self.validate(mutate)
                self.assertIn("error:" + name.split()[0], report["summary"]["codes"])
                if name != "DUPLICATE_STUDY":
                    self.assertNotIn("S001", [s["study_id"] for s in studies])

    def test_mr04(self):
        for kw in (dict(scale_formula_enum="SSQ_item_mean_0_3"), dict(scale_formula_enum="SSQ_raw_sum_0_48", score_sd=27.1, quote_outcome="Meta Quest 2 | 23.4 | 18.7\nHTC Vive | 27.1")):
            _, studies, _, report = self.validate(lambda r: r[0]["arms"][0].update(kw))
            self.assertIn("quarantine:MR04_OUT_OF_BOUNDS", report["summary"]["codes"])
            self.assertIn("quarantined_arms", report["studies"]["S001"])
            self.assertIn("S001", [s["study_id"] for s in studies])  # sigue contando para RQ2

    def test_v1_1_corrections(self):
        """Los datos publicados ya tienen las correcciones: volver a aplicarlas no cambia nada, y un valor inesperado frena."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("fix", ROOT / "scripts/07_apply_v1_1_corrections.py")
        fix = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fix)
        corrections = read(ROOT / "audit/v1_1_corrections.csv")
        studies, arms = read(fix.STUDIES), read(fix.ARMS)
        before = copy.deepcopy((studies, arms))
        after_studies, after_arms, changed = fix.apply(studies, arms, corrections)
        self.assertEqual(changed, 0)
        self.assertEqual((after_studies, after_arms), before)
        self.assertNotIn("S106", {s["study_id"] for s in after_studies} | {a["study_id"] for a in after_arms})
        self.assertTrue(all(c["evidence_quote"] or c["note"] for c in corrections))
        next(s for s in studies if s["study_id"] == "S014")["n_total_analyzed"] = "61"
        with self.assertRaises(SystemExit):
            fix.apply(studies, arms, corrections)

    def test_prompt_hash(self):
        _, studies, _, report = self.validate(prompt_hash="0" * 64)
        self.assertEqual(studies, [])
        self.assertEqual(report["summary"]["codes"], {"error:PROMPT_HASH_MISMATCH": 3})

    def test_no_commercial_hmd_audit(self):
        out = self.tmp / "audit.csv"
        proc = run("audit_no_commercial_hmd.py", "--log", FIX / "screening_log.csv", "--fulltext", FIX / "fulltext", "--out", out)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual({r["doi"][-1]: r["class"] for r in read(out)}, {"d": "a_alias_missing", "e": "b_model_omitted", "f": "c_other_display"})

    def test_audit_patterns(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from audit_no_commercial_hmd import BRAND_RX, MODEL_RX
        found = lambda t: [m.group() for m in re.finditer(MODEL_RX, t, re.I)]
        for t in ("upon request 2 were removed", "un caso típico 4", "Super Mario Odyssey", "foveated rendering of the fovea", "a request pro forma", "a meta-analysis", "the VIVE was used"):
            self.assertEqual(found(t), [], t)
        for t in ("Meta Quest", "Oculus Quest-2", "Quest2", "Rift DK2", "Rift S", "HTC Vive Pro Eye", "HTC VIVE", "Pico Neo 3 Pro", "HP Reverb G2", "Varjo's XR-3", "HoloLens 2", "PSVR 2", "Samsung Odyssey+", "Magic Leap 2", "Valve Index"):
            self.assertEqual(found(f"We used the {t} here."), [t])
        self.assertEqual(re.findall(BRAND_RX, "a Meta-analysis, a meta-analysis, Meta regression"), [])

    def test_clean_batch_exits_zero(self):
        proc, studies, arms, report = self.validate(lambda r: r[1]["arms"].pop())  # sin la fila imposible
        self.assertEqual((proc.returncode, len(studies), len(arms)), (0, 3, 4), proc.stdout)
        self.assertFalse([c for c in report["summary"]["codes"] if not c.startswith("warning:")])

    def test_dataset_a(self):
        specs = read(ROOT / "data/hmd_specs_2020_2026.csv")
        prov = {(r["hmd_id"], r["field"]): r for r in read(ROOT / "data/hmd_specs_provenance.csv")}
        self.assertEqual(len({r["hmd_id"] for r in specs}), len(specs))
        derived = {"hmd_id", "is_refresh_configurable", "ppd_geom_h_calc", "secondary_source_url", "verified_date"}
        for r in specs:
            for field, value in r.items():
                if field in derived or value == "NR" or (field == "weight_g_external_pack" and value == "0"):
                    continue
                self.assertEqual(prov[r["hmd_id"], field]["value"], value)
            if r["fov_h_rendered_hmdq_deg"] != "NR":
                self.assertIn("hmdgdb", prov[r["hmd_id"], "fov_h_rendered_hmdq_deg"]["source_url"])


class InterraterTest(unittest.TestCase):
    """El veredicto Stop/Go exige la planilla humana completa."""

    def evaluate(self, change):
        import contextlib
        import importlib.util
        import io

        spec = importlib.util.spec_from_file_location("interrater", ROOT / "scripts/06_compute_interrater.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with (ROOT / "audit/human_audit_sample_20pct.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            for ai, human in mod.CAT_FIELDS + mod.NUM_FIELDS:
                r[human] = r[ai]
        change(rows)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.csv"
            with p.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            with contextlib.redirect_stdout(io.StringIO()):
                return mod.evaluate_audit(p, None)

    def test_blank_or_partial_sheet_never_passes(self):
        def blank(rows):
            for r in rows:
                r.update({k: "" for k in r if k.startswith("human_")})

        self.assertEqual(self.evaluate(blank), 2)
        self.assertEqual(self.evaluate(lambda rows: rows[0].update(human_design_type="")), 2)

    def test_complete_sheet_gets_a_verdict(self):
        self.assertEqual(self.evaluate(lambda rows: None), 0)

        def disagree(rows):
            for r in rows[:20]:
                r["human_n_total_analyzed"] = "99999"

        self.assertEqual(self.evaluate(disagree), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
