"""T65 host-side instrumentation: fast power sampler, manifest, shuffle, shim timings."""
import json
import os
import socket
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bench_prompts  # noqa: E402
import lg_openai_shim  # noqa: E402
import manifest  # noqa: E402
import power_fast  # noqa: E402


def fake_hwmon(root, label="VDD_IN"):
    h = os.path.join(root, "hwmon3")
    os.makedirs(h)
    files = {"name": "ina3221", "in1_label": label, "in1_input": "19032", "curr1_input": "512",
             "in2_label": "VDD_SOC", "update_interval": "140"}
    for k, v in files.items():
        open(os.path.join(h, k), "w").write(v + "\n")
    return h


class PowerFast(unittest.TestCase):
    def test_finds_vdd_in_and_samples(self):
        with tempfile.TemporaryDirectory() as d:
            h = fake_hwmon(os.path.join(d, "hw"))
            self.assertEqual(power_fast.find_vdd_in(os.path.join(d, "hw"))[2], h)
            out = os.path.join(d, "p.csv")
            power_fast.main(["--out", out, "--hz", "200", "--root", os.path.join(d, "hw"), "--samples", "5"])
            lines = open(out).read().splitlines()
            self.assertIn("update_interval_ms=140", lines[0])
            self.assertEqual(lines[1], "t_ns,mv,ma")
            self.assertEqual(len(lines), 7)
            self.assertTrue(all(l.endswith(",19032,512") for l in lines[2:]))

    def test_no_vdd_in(self):
        with tempfile.TemporaryDirectory() as d:
            fake_hwmon(d, label="VDD_SOC")
            self.assertIsNone(power_fast.find_vdd_in(d))

    def test_distinct_rate_counts_changes_not_polls(self):
        rows = [(0, 1, 1), (int(0.5e9), 1, 1), (int(1e9), 2, 1), (int(2e9), 2, 1)]
        self.assertAlmostEqual(power_fast.distinct_rate(rows), 0.5)


class Manifest(unittest.TestCase):
    def test_sha256_cached_and_correct(self):
        with tempfile.TemporaryDirectory() as d:
            f, cache = os.path.join(d, "m.gguf"), os.path.join(d, "c", "sha.json")
            open(f, "wb").write(b"abc")
            want = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
            self.assertEqual(manifest.sha256(f, cache), want)
            self.assertEqual(len(json.load(open(cache))), 1)
            self.assertEqual(manifest.sha256(f, cache), want)
            self.assertIsNone(manifest.sha256(os.path.join(d, "missing"), cache))

    def test_manifest_keys_and_extra(self):
        m = manifest.manifest(extra=["shuffle_seed=7"])
        for k in ("agentic_edge", "patches", "models", "l4t", "jetpack", "cuda", "nvpmodel", "clocks"):
            self.assertIn(k, m)
        self.assertEqual(m["extra"], {"shuffle_seed": "7"})


class Shuffle(unittest.TestCase):
    def test_off_is_file_order(self):
        self.assertEqual(bench_prompts.order(5, None), [0, 1, 2, 3, 4])

    def test_seeded_is_reproducible_permutation(self):
        a, b = bench_prompts.order(300, 7), bench_prompts.order(300, 7)
        self.assertEqual(a, b)
        self.assertEqual(sorted(a), list(range(300)))
        self.assertNotEqual(a, list(range(300)))
        self.assertNotEqual(a, bench_prompts.order(300, 8))


class ShimTimes(unittest.TestCase):
    def test_ask_records_chunks_only_when_asked(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "s.sock")
            srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            srv.bind(path)
            srv.listen(2)

            def serve():
                for _ in range(2):
                    c, _ = srv.accept()
                    while c.recv(65536):
                        pass
                    c.sendall(b"hello <turn|>")
                    c.close()
            threading.Thread(target=serve, daemon=True).start()
            plain = lg_openai_shim.ask(path, "hi", [], 5)
            times = []
            timed = lg_openai_shim.ask(path, "hi", [], 5, times)
            srv.close()
        self.assertEqual(plain, timed)                     # timing changes nothing returned
        self.assertTrue(times and all(n > 0 for _, n in times))


if __name__ == "__main__":
    unittest.main()


class MmluproPrompts(unittest.TestCase):
    REF = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                       "findings", "runs", "jetson", "mmlupro100-lg-e2b-s1", "samples.jsonl.gz")

    def test_rebuild_has_every_request(self):
        import mmlupro_prompts
        ps = list(mmlupro_prompts.prompts(self.REF))
        self.assertEqual(len(ps), 100)
        self.assertEqual(ps[0]["messages"][0]["role"], "system")
        self.assertEqual(ps[0]["max_tokens"], 2048)

    def test_compare_is_order_free_and_strict(self):
        import gzip
        import mmlupro_prompts
        ref = [json.loads(l) for l in gzip.open(self.REF, "rt")]
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "s.jsonl")
            def write(rows):
                with open(out, "w") as f:
                    for r in rows:
                        f.write(json.dumps({"doc": {"category": r["doc"]["category"], "id": r["doc"]["question_id"]},
                                            "resps": [[r["resps"][0][0]]]}) + "\n")
            write(list(reversed(ref)))
            self.assertEqual(mmlupro_prompts.main(["--compare", self.REF, out]), 0)
            ref[5]["resps"][0][0] += " "
            write(ref)
            self.assertEqual(mmlupro_prompts.main(["--compare", self.REF, out]), 1)
