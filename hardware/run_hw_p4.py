"""Runner for HW-P4 (owner runs; no token handling).

  python -m hardware.run_hw_p4 --label A                      # dry run, no network
  python -m hardware.run_hw_p4 --label A --submit --account acctA --backend ibm_marrakesh --max-qpu-seconds 560

Per-pair 2-bit marginal counts are stored; the rightmost character of each key
is logical qubit 0 = pair[0]. Requires docs/decisions/HW-P4-approval.json.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import random
import sys
import time

from hardware.approval import ApprovalError, verify_pilot_approval
from hardware.hw_p4_design import PLANS_P4, SEED, decision_specs, transfer_specs
from hardware.run_hw_p2 import circuit_digest, usage_seconds, utc_now
from hardware.run_hw_p3 import MAX_PUBS_PER_JOB, marginals, parallel_circuit, readout_parallel, verify_parallel
from src.qiskit_adapter import fractional_target, rzz_duration_seconds, to_isa

REPO = Path(__file__).resolve().parents[1]
APPROVAL = REPO / "docs" / "decisions" / "HW-P4-approval.json"
MATCHING = REPO / "results" / "hw_p3" / "matching.json"


def load_pairs():
    return [tuple(p) for p in json.loads(MATCHING.read_text(encoding="utf-8"))["pairs"]]


def decision_circuit(spec: dict, npairs: int):
    from qiskit import QuantumCircuit

    n = 2 * npairs
    circuit = QuantumCircuit(n, n, name=f"deep_{spec['candidate']}_p{spec['layers']}_{spec['implementation']}")
    circuit.h(range(n))
    for _ in range(spec["layers"]):
        for p in range(npairs):
            a, b = 2 * p, 2 * p + 1
            if spec["implementation"] == "native-rzz":
                circuit.rzz(spec["theta"], a, b)
            else:
                circuit.cx(a, b)
                circuit.rz(spec["theta"], b)
                circuit.cx(a, b)
        circuit.rx(2.0 * spec["beta"], range(n))
    circuit.measure(range(n), range(n))
    return circuit


def transfer_circuit(spec: dict, npairs: int, seconds: float):
    from qiskit import QuantumCircuit

    n = 2 * npairs
    circuit = QuantumCircuit(n, n, name=f"transfer_{spec['prepared']}_{spec['kind']}_k{spec['k']}"
                                     f"{'_x' if spec.get('final_x') else ''}")
    for p in range(npairs):
        for bit in (0, 1):
            if spec["prepared"][1 - bit] == "1":
                circuit.x(2 * p + bit)
    circuit.barrier()
    for _ in range(spec["k"]) if spec["kind"] == "rzz" else ():
        for p in range(npairs):
            circuit.rzz(spec["theta"], 2 * p, 2 * p + 1)
    if spec["kind"] == "delay":
        for q in range(n):
            circuit.delay(spec["k"] * seconds, q, unit="s")
    circuit.barrier()
    if spec.get("final_x"):
        circuit.x(range(n))
    circuit.measure(range(n), range(n))
    return circuit


def count_rzz(isa, pairs) -> dict:
    per_pair = {tuple(sorted(p)): 0 for p in pairs}
    for inst in isa.data:
        if inst.operation.name == "rzz":
            qs = tuple(sorted(isa.find_bit(q).index for q in inst.qubits))
            if qs not in per_pair:
                raise RuntimeError(f"rzz on unexpected pair {qs}")
            per_pair[qs] += 1
        elif inst.operation.name not in {"rz", "sx", "x", "rx", "rzz", "cz", "barrier", "measure", "delay"}:
            raise RuntimeError(f"unexpected ISA operation {inst.operation.name}")
    return per_pair


def build(block, target, pairs):
    layout = tuple(q for pair in pairs for q in pair)
    seconds = max(rzz_duration_seconds(target, p) for p in pairs)
    items = []
    if block.kind == "probe":
        for key in block.keys:
            isa = to_isa(parallel_circuit(key, pairs, seconds), target, layout)
            verify_parallel(isa, key, pairs)
            items.append(({"type": "probe", **{**asdict(key), "circuit_kind": key.circuit_kind.value},
                           "rzz_seconds": seconds}, isa))
    elif block.kind == "decision":
        for spec in decision_specs(block.layers):
            isa = to_isa(decision_circuit(spec, len(pairs)), target, layout)
            counts = count_rzz(isa, pairs)
            expected = spec["layers"] if spec["implementation"] == "native-rzz" else 0
            if any(c != expected for c in counts.values()):
                raise RuntimeError(f"rzz count per pair != {expected} for {spec}")
            items.append((spec, isa))
    elif block.kind == "transfer":
        for spec in transfer_specs(block.thetas):
            isa = to_isa(transfer_circuit(spec, len(pairs), seconds), target, layout)
            counts = count_rzz(isa, pairs)
            expected = spec["k"] if spec["kind"] == "rzz" else 0
            if any(c != expected for c in counts.values()):
                raise RuntimeError(f"rzz count per pair != {expected} for {spec}")
            for inst in isa.data:
                if inst.operation.name == "rzz" and abs(float(inst.operation.params[0]) - spec["theta"]) > 1e-12:
                    raise RuntimeError("rzz angle changed by the transpiler")
            items.append(({**spec, "rzz_seconds": seconds}, isa))
    else:
        raise ValueError(block.kind)
    for meta, circuit in readout_parallel(pairs):
        items.append((meta, to_isa(circuit, target, layout)))
    order = list(range(len(items)))
    random.Random(SEED + sum(map(ord, block.name))).shuffle(order)
    return [items[i] for i in order]


def dry_run(label: str) -> Path:
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh

    target = fractional_target(FakeMarrakesh().target, with_rx=True)  # mirrors use_fractional_gates=True
    pairs = load_pairs()
    out = REPO / "hardware" / "dry_run" / f"P4{label}"
    out.mkdir(parents=True, exist_ok=True)
    summary = {"label": label, "backend": "fake_marrakesh+fractional[fake-backend]", "pairs": pairs,
               "qubits_used": 2 * len(pairs), "blocks": []}
    for block in PLANS_P4[label]:
        items = build(block, target, pairs)
        depth = max(c.depth() for _, c in items)
        summary["blocks"].append({"block": block.name, "kind": block.kind, "circuits": len(items),
                                  "shots": block.shots, "max_isa_depth": depth,
                                  "estimated_qpu_s": round(2.8e-4 * len(items) * block.shots, 1)})
    path = out / "dry_run_summary.json"
    path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    return path


def submit(label, account, backend_name, max_seconds, only):
    try:
        approval = verify_pilot_approval(REPO, APPROVAL, Path(__file__))
    except ApprovalError as error:
        raise SystemExit(f"refusing to submit: {error}")
    if backend_name not in approval["backends"]:
        raise SystemExit(f"backend {backend_name} is not named in the approval")
    from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

    backend = QiskitRuntimeService(name=account).backend(backend_name, use_fractional_gates=True)
    target = backend.target
    if "rzz" not in target.operation_names:
        raise SystemExit("backend has no rzz with use_fractional_gates=True")
    pairs = load_pairs()
    missing = [p for p in pairs if (p not in target["rzz"] and p[::-1] not in target["rzz"])]
    if missing:
        raise SystemExit(f"pairs without native rzz today: {missing}")
    results = REPO / "results" / "hw_p4" / label
    private = REPO / "hardware" / "private"
    results.mkdir(parents=True, exist_ok=True)
    private.mkdir(parents=True, exist_ok=True)
    used, rate = 0.0, None
    log_path = private / f"P4{label}_jobs.json"
    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
    for block in PLANS_P4[label]:
        if only and block.name not in only:
            continue
        out = results / f"{block.name}.json"
        if out.exists():
            print(f"skip {block.name}: already recorded")
            continue
        items = build(block, target, pairs)
        shots_total = len(items) * block.shots
        estimate = (rate or 2.8e-4) * shots_total
        if used + estimate > max_seconds:
            print(f"stop before {block.name}: estimated {estimate:.0f}s exceeds remaining cap")
            break
        sampler = SamplerV2(mode=backend)
        sampler.options.dynamical_decoupling.enable = False
        sampler.options.twirling.enable_gates = False
        sampler.options.twirling.enable_measure = False
        records, seconds, ids = [], 0.0, []
        submitted = utc_now()
        for start in range(0, len(items), MAX_PUBS_PER_JOB):
            chunk = items[start:start + MAX_PUBS_PER_JOB]
            job = sampler.run([(c,) for _, c in chunk], shots=block.shots)
            ids.append(job.job_id())
            print(f"submitted {block.name}: {len(chunk)} circuits on {2 * len(pairs)} qubits x {block.shots} shots")
            result = job.result()
            for (meta, circuit), pub in zip(chunk, result):
                bits = getattr(pub.data, circuit.cregs[0].name)
                records.append({"meta": meta, "pair_counts": marginals(bits, len(pairs)),
                                "isa_sha256": circuit_digest(circuit)})
            seconds += usage_seconds(job) or 0.0
        used += seconds
        rate = seconds / shots_total if seconds else rate
        payload = {"schema": "hw-p4-block-v1", "evidence": "[hardware-locked, exploratory pilot HW-P4]",
                   "label": label, "block": block.name, "kind": block.kind, "purpose": block.purpose,
                   "backend": backend.name, "pairs": pairs, "shots": block.shots, "submitted_utc": submitted,
                   "finished_utc": utc_now(), "quantum_seconds": seconds, "approval_commit": approval["commit"],
                   "records": records}
        out.write_text(json.dumps(payload) + "\n", encoding="utf-8", newline="\n")
        log.append({"block": block.name, "job_ids": ids, "quantum_seconds": seconds})
        log_path.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"finished {block.name}: {seconds} s; cumulative {used:.1f} of {max_seconds:.0f} s")
        time.sleep(1)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--label", choices=sorted(PLANS_P4), required=True)
    parser.add_argument("--submit", action="store_true")
    parser.add_argument("--account")
    parser.add_argument("--backend", default="ibm_marrakesh")
    parser.add_argument("--max-qpu-seconds", type=float, default=560.0)
    parser.add_argument("--only", nargs="*")
    args = parser.parse_args(argv)
    if not args.submit:
        print(dry_run(args.label))
        return
    if not args.account:
        raise SystemExit("--account is required with --submit")
    submit(args.label, args.account, args.backend, args.max_qpu_seconds, set(args.only) if args.only else None)


if __name__ == "__main__":
    main(sys.argv[1:])
