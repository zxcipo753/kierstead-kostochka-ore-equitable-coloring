#!/usr/bin/env python3
"""Audit the KKOre Lean 4 source and replay closed proof terms in independent kernels."""

from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
PACKAGE = "KKOre"
AUDIT = PACKAGE + ".Audit"
VERSION = "4.35.0"
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN = re.compile(r"\b(?:sorry|admit|axiom|native_decide|sorryAx|unsafe|implemented_by|extern)\b|\bset_option\s+linter\.")
PRINT = re.compile(r"^#print axioms ([.\w]+)$", re.MULTILINE)
AXIOMS = re.compile(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]")
EMPTY = re.compile(r"'([^']+)' does not depend on any axioms")
TOOLS = ("lean", "leanexport", "leanchecker", "leanchecker-paranoid", "nanoda_bin")

HEADLINES = (
    "kierstead_kostochka_ore",
    "chen_lih_wu",
    "kierstead_kostochka_2008_thm1",
    "disconnected_exact_criterion",
    "equal_coloring_iff_kr_factor_ge_6",
    "prescribed_monochromatic_edges",
    "set_aside_hall_allocation",
    "degree_sequence_clique_criterion",
    "clsw_conjecture_sufficient",
    "clsw_conjecture_r3",
    "one_vertex_exact_obstruction",
    "one_vertex_tightness_k1_2r_sub_1",
    "one_vertex_tightness_k3_2r_sub_3",
)
MAIN_TARGETS = ([f"KKOre.{n}" for n in HEADLINES] +
                [f"KKOre.Audit.spec_gate_{n}" for n in HEADLINES] +
                ["KKOre.Audit.verified_bundle"])
PINS = {
    "lean-toolchain": "ca5f1f601d34c49079e38d7e7041eb0f2a9c227fbc1df0f404820069a052330c",
    "lakefile.toml": "8b81ea2fc8b701fece5ea320ec04c736227bcf3f3b3675d6e3ecf48e4339d3bf",
    "lake-manifest.json": "49e193a1d7cb7b333872157e57c562e181362cd545073d5f49f4e075293ad51d",
}
ORIGINAL_DECLARATIONS = (
    "ffa39e28a38eac90c07c7535fb4f9d82a884f09c19a36107e0175fc1da35d2e2",
    "0c7855a4c797b0ed92077f9e50b4c12bca58a2faf0a5130d9f67deaa671a7dcd",
    "46eecd51f91ec10b6e8a2c312425891cd4f2ce7850d461c71587e20f3c11ae6c",
    "9f3c5d96d70da86d144a6f082521abd3cbd091a22d8b26d4f40aa5f0bb8461d8",
    "c04ccab723d08f3baeeecc7198206f79d2e2adb7ec0b1a9e45aae8b18689e45c",
    "12191894388c90e8600f9414710790e71ca621dcf6e3eb162b2947dae308f41d",
    "aac1796bbb0f8853ebd1304b967e9b656a7c0e415d88191ff4123f14269ac985",
    "32e7240af0e3601453c919a30c9f4408d5f6ec4a4934f380caa72d3d1777d806",
    "186fafbb1e8ceced26fd363d385e54833a4cb60f63fcd8b2350d556aa62cb8f9",
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def checked(cmd, env, *, stdin=None):
    proc = subprocess.run(cmd, cwd=ROOT, env=env, input=stdin, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    require(proc.returncode == 0, f"{cmd[0]} exited {proc.returncode}:\n{proc.stdout[-7000:]}")
    return proc.stdout


def expanded_statement(body):
    """Expand the two abbreviations used in the additional statements for a source comparison."""
    for graph, bound in (
        ("G", "2 * r"), ("H", "2 * b"), ("H", "0"), ("H", "2 * r - 1"), ("H", "2 * r - 2"),
        ("(G.induce (Zᶜ : Set V))", "2 * (r - Z.card)"),
        ("(G.induce ({x}ᶜ : Set V))", "2 * r - 2"),
    ):
        body = body.replace(f"HasOreDegreeLe {graph} ({bound})",
                            f"(∀ u v, {graph}.Adj u v → {graph}.degree u + {graph}.degree v ≤ ({bound}))")
    for r in ("r", "3"):
        body = body.replace(f"IsEquitableColoring G {r} c",
                            f"((∀ u v, G.Adj u v → c u ≠ c v) ∧ ∀ i j : Fin {r}, "
                            "(Finset.univ.filter (fun v => c v = i)).card ≤ "
                            "(Finset.univ.filter (fun v => c v = j)).card + 1)")
    return "(" + " ".join(body.split()) + ")"


def inventory():
    for name, expected in PINS.items():
        require(sha256(ROOT / name) == expected, f"Changed pinned file: {name}")
    spec, main, audit = ((ROOT / PACKAGE / name).read_text(encoding="utf-8")
                         for name in ("SpecGate.lean", "Main.lean", "Audit.lean"))
    require(Counter(PRINT.findall(audit)) == Counter(MAIN_TARGETS),
            "Missing, duplicated or unexpected audit targets")
    bundle = audit.split("theorem verified_bundle.{u} :", 1)[1].split("end KKOre.Audit")[0]
    for name in HEADLINES:
        target = name if "_tightness_" in name else name + ".{u}"
        require(spec.count(f"def {target} : Prop :=") == 1, f"Missing statement: {name}")
        require(main.count(f"theorem {target} : KKOre.SpecGate.{target} :=") == 1,
                f"Missing exact export: {name}")
        heading = f"theorem spec_gate_{target} :"
        require(audit.count(heading) == 1, f"Missing or duplicated gate: {name}")
        gate = audit.split(heading, 1)[1].split("\n\n", 1)[0]
        lhs, rhs = gate.strip().split(" =", 1)
        require(lhs == f"KKOre.SpecGate.{target}" and "KKOre." not in rhs
                and "SpecGate." not in rhs and "HasOreDegreeLe" not in rhs
                and "IsEquitableColoring" not in rhs and re.search(r":=\s*rfl\s*$", rhs),
                f"Expected expanded definitional check: {name}")
        if name in HEADLINES[3:]:
            body = spec.split(f"def {target} : Prop :=", 1)[1].split("\n\n", 1)[0]
            require(expanded_statement(body) == " ".join(rhs.rsplit(":=", 1)[0].split()),
                    f"Expanded source mismatch: {name}")
        for key in (f"KKOre.SpecGate.{target}", f"KKOre.{target}"):
            require(bundle.count(key) == 1, f"Missing bundle entry: {key}")
    for i, (content, prefix) in enumerate(((spec, "def "), (main, "theorem "),
                                           (audit, "theorem spec_gate_"))):
        for j, name in enumerate(HEADLINES[:3]):
            decl = content[content.index(prefix + name + ".{u}"):].split("\n\n", 1)[0]
            require(hashlib.sha256(decl.encode()).hexdigest() == ORIGINAL_DECLARATIONS[3*i+j],
                    f"Original declaration changed: {prefix}{name}")


def check_delimiters(name, lines):
    """Check the bracket pairs used in these sources, skipping comments and strings."""
    closing = dict(zip("([{⟨", ")]}⟩"))
    stack = []
    block_depth = 0
    for number, line in enumerate(lines, 1):
        pos = 0
        while pos < len(line):
            pair = line[pos:pos + 2]
            if pair == "/-":
                block_depth += 1
                pos += 2
                continue
            if block_depth:
                if pair == "-/":
                    block_depth -= 1
                    pos += 2
                else:
                    pos += 1
                continue
            if pair == "--":
                break
            ch = line[pos]
            pos += 1
            if ch == '"':
                while pos < len(line) and line[pos] != '"':
                    pos += 2 if line[pos] == "\\" else 1
                pos += 1
            elif ch in closing:
                stack.append((closing[ch], number))
            elif ch in closing.values():
                require(stack and stack[-1][0] == ch, f"{name}:{number}: unexpected {ch}")
                stack.pop()
    require(not stack, f"{name}: unmatched brackets (expected closer, opening line): {stack}")
    require(not block_depth, f"{name}: unterminated comment")


def source_audit():
    files = sorted(p for p in ROOT.rglob("*.lean")
                   if not {".lake", ".git"}.intersection(p.relative_to(ROOT).parts))
    counts, digests, findings = {}, {}, []
    for path in files:
        lines = path.read_text(encoding="utf-8").splitlines()
        name = str(path.relative_to(ROOT))
        require(lines and lines[0] == "module" and
                any(line.startswith("public import ") for line in lines) and
                "@[expose] public section" in lines, f"Bad module header: {name}")
        counts[name] = len(lines)
        digests[name] = sha256(path)
        check_delimiters(name, lines)
        for number, line in enumerate(lines, 1):
            # Ignore pure comments when scanning for forbidden keywords, except still scan code lines strictly
            code_part = line.split("--", 1)[0]
            if FORBIDDEN.search(code_part):
                findings.append(f"{name}:{number}: {line.strip()}")
    require(not findings, "\n".join(findings))
    inventory()
    require((ROOT / "lean-toolchain").read_text().strip() == "leanprover/lean4:v" + VERSION,
            "Unexpected Lean toolchain pin")
    return {
        "file_count": len(files),
        "total_lines": sum(counts.values()),
        "per_file_lines": counts,
        "source_sha256": digests,
        "forbidden_constructs": 0,
    }


def check_axioms(lake, env):
    lean = [lake, "env", "lean", "--stdin"]
    audit_text = (ROOT / PACKAGE / "Audit.lean").read_text(encoding="utf-8")
    explicit = sorted(set(PRINT.findall(audit_text)))
    for req in MAIN_TARGETS:
        require(req in explicit, f"Missing #print axioms for {req} in Audit.lean")
    query = f"import {PACKAGE}\n" + "".join(f"#print axioms {t}\n" for t in explicit)
    output = checked(lean, env, stdin=query)
    found = {n: [] for n in EMPTY.findall(output)}
    for n, raw in AXIOMS.findall(output):
        found[n] = sorted(v.strip() for v in raw.split(",") if v.strip())
    require(set(explicit) == set(found), f"Axiom output mismatch: missing={set(explicit)-set(found)}")
    for name, values in found.items():
        require(set(values) <= ALLOWED, f"Unpermitted axioms for {name}: {values}")
    return explicit, found, output


def inspect_export(path: Path, targets: set[str]):
    names, found, assumptions = {0: ""}, set(), set()
    counts = Counter()
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        header = stream.readline()
        digest.update(header)
        meta = json.loads(header)["meta"]
        require(meta["lean"]["version"] == VERSION, "Wrong compiler version in proof export")
        lines = 1
        for raw in stream:
            lines += 1
            digest.update(raw)
            row = json.loads(raw)
            if "in" in row:
                part = row.get("str") or row["num"]
                atom = part["str"] if "str" in part else str(part["i"])
                parent = names[part["pre"]]
                names[row["in"]] = f"{parent}.{atom}" if parent else atom
            elif "inductive" in row:
                for key in ("types", "ctors", "recs"):
                    counts[key] += len(row["inductive"][key])
            elif "il" not in row and "ie" not in row:
                kind, decl = next(iter(row.items()))
                require(kind in ("def", "thm", "axiom", "opaque", "quot"),
                        f"Unknown declaration category {kind}")
                counts[kind] += 1
                name = names[decl["name"]]
                if kind == "axiom":
                    require(name in ALLOWED, "Unpermitted export assumption " + name)
                    assumptions.add(name)
                if name in targets:
                    require(kind == "thm" and "type" in decl and "value" in decl,
                            f"{name} is missing an exported theorem type or proof")
                    found.add(name)
    require(found == targets, f"Missing exported proofs: {sorted(targets - found)}")
    return {
        "lean_version": VERSION,
        "lean_githash": meta["lean"]["githash"],
        "exporter": meta["exporter"],
        "format": meta["format"],
        "bytes": path.stat().st_size,
        "lines": lines,
        "sha256": digest.hexdigest(),
        "axioms": sorted(assumptions),
        "targets": sorted(found),
        "decl_counts": dict(counts),
        "total_exported_decls": sum(counts.values()),
    }


def elapsed(t):
    return round(time.monotonic() - t, 2)


def replay(label, cmd, env):
    print(f"Replaying {label} ...", flush=True)
    started = time.monotonic()
    output = checked(cmd, env)
    print(f"  PASS ({elapsed(started):.2f}s)", flush=True)
    return {"exit_code": 0, "seconds": elapsed(started), "output": output.strip()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--static-only", action="store_true",
                        help="Check only source, pins and declaration inventory without invoking Lean or Lake.")
    parser.add_argument("--fresh", action="store_true", help="Also recheck Audit from scratch with leanchecker --fresh.")
    parser.add_argument("--threads", type=int, default=4, help="Rust nanoda_bin checker threads.")
    parser.add_argument("--json-out", type=Path, default=ROOT / "audit_report.json")
    parser.add_argument("--nanoda-out", type=Path, default=ROOT / "nanoda_report.txt")
    parser.add_argument("--axioms-out", type=Path, default=ROOT / "axioms_report.txt")
    parser.add_argument("--archive", type=Path, help="Optionally retain the replayed NDJSON as gzip.")
    args = parser.parse_args()
    require(args.threads > 0, "Thread count must be positive")
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    started = time.monotonic()
    report = source_audit()
    print(f"Source audit passed for {report['file_count']} files, {report['total_lines']} lines.")
    print(f"{len(HEADLINES)} headlines, {len(HEADLINES)} rfl gates, "
          f"{len(MAIN_TARGETS)} targets, {report['forbidden_constructs']} forbidden constructs.")
    if args.static_only:
        print("Static only. No compilation, proof export, axiom inspection or kernel replay.")
        return
    env = dict(os.environ)
    elan = Path(env.get("ELAN_HOME") or Path.home() / ".elan")
    env["PATH"] = str(elan / "bin") + os.pathsep + env.get("PATH", "")
    env["LEAN_NUM_THREADS"] = str(args.threads)
    lake = shutil.which("lake", path=env["PATH"])
    require(lake, "Lake was not found")
    bins = {}
    for name in TOOLS:
        resolved = checked([lake, "env", "sh", "-c", 'command -v "$1"', "sh", name], env).strip()
        require(resolved and Path(resolved).is_file(), "Missing binary " + name)
        bins[name] = resolved

    t = time.monotonic()
    checked([lake, "--wfail", "build", PACKAGE], env)
    report["build"] = {"exit_code": 0, "warnings": 0, "seconds": elapsed(t)}
    targets, axioms, axioms_text = check_axioms(lake, env)
    args.axioms_out.write_text(axioms_text, encoding="utf-8")
    report.update(axioms=axioms, explicit_audit_targets=targets)
    print(f"Build and theorem axiom checks passed for {len(targets)} audit targets.", flush=True)

    with tempfile.TemporaryDirectory(prefix="kkore-audit-") as tmp:
        export = Path(tmp) / "certificates.ndjson"
        t = time.monotonic()
        with export.open("wb") as out:
            subprocess.run([lake, "env", bins["leanexport"], AUDIT, "--", *targets],
                           cwd=ROOT, env=env, stdout=out, check=True)
        report["export"] = inspect_export(export, set(targets))
        report["export"]["seconds"] = elapsed(t)
        print(f"Checked proof export {report['export']['sha256']} ({report['export']['total_exported_decls']} decls).", flush=True)
        for binary in ("leanchecker", "leanchecker-paranoid"):
            report[binary + "_from_export"] = replay(
                binary + " --from-export",
                [bins[binary], "--from-export", str(export)],
                env,
            )
        if args.fresh:
            report["leanchecker_fresh"] = replay(
                "lake env leanchecker --fresh " + AUDIT,
                [lake, "env", "leanchecker", "--fresh", AUDIT],
                env,
            )
        config = Path(tmp) / "nanoda.json"
        config.write_text(json.dumps({
            "export_file_path": str(export),
            "permitted_axioms": sorted(ALLOWED),
            "unpermitted_axiom_hard_error": True,
            "nat_extension": True,
            "string_extension": True,
            "pp_to_stdout": True,
            "print_success_message": True,
            "num_threads": args.threads,
        }))
        nanoda = replay("Rust nanoda_bin", [bins["nanoda_bin"], str(config)], env)
        match = re.search(r"^Checked (\d+) declarations with no errors\s*$", nanoda["output"], re.MULTILINE)
        require(match, "Rust checker did not report its successful declaration count")
        count = int(match[1])
        require(count == report["export"]["total_exported_decls"],
                f"Rust declaration count {count} disagrees with NDJSON inventory {report['export']['total_exported_decls']}")
        nanoda.update(declarations=count, errors=0, threads=args.threads)
        report["nanoda_bin"] = nanoda
        args.nanoda_out.write_text(
            f"KKOre Quadruple-Kernel & nanoda_bin Verification Report\n"
            f"=======================================================\n"
            f"Lean version: {VERSION}\n"
            f"Export SHA-256: {report['export']['sha256']}\n"
            f"Exported targets: {', '.join(targets)}\n"
            f"Exported axioms: {', '.join(report['export']['axioms'])}\n"
            f"Total exported declarations: {count}\n"
            f"leanchecker --from-export: PASS ({report['leanchecker_from_export']['seconds']}s)\n"
            f"leanchecker-paranoid --from-export: PASS ({report['leanchecker-paranoid_from_export']['seconds']}s)\n"
            f"nanoda_bin: PASS ({nanoda['seconds']}s) — {nanoda['output']}\n",
            encoding="utf-8",
        )
        if args.archive:
            args.archive.parent.mkdir(parents=True, exist_ok=True)
            with export.open("rb") as src, args.archive.open("wb") as dest:
                with gzip.GzipFile(filename="", mode="wb", fileobj=dest, mtime=0) as compressed:
                    shutil.copyfileobj(src, compressed)
            report["archive_sha256"] = sha256(args.archive)

    report["elapsed_seconds"] = elapsed(started)
    args.json_out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"All requested checks passed. Rust checked {count} declarations with zero errors.", flush=True)


if __name__ == "__main__":
    main()
