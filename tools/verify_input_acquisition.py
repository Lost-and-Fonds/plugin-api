#!/usr/bin/env python3
"""Check WIT encodings and ordered decision traces, independent of any host."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path


def require(condition, message):
    if not condition:
        raise SystemExit(f"E_ACQUISITION: {message}")


schema, vectors = (json.loads(Path(path).read_text()) for path in sys.argv[1:3])
require(vectors["contract"] == schema["package"] == "stashd:plugin@0.20.0", "contract identity")
require(vectors["rpc"] == 1, "transport version")
interfaces = {
    name: interface
    for contract in schema["contracts"]
    for name, interface in contract["interfaces"].items()
}


def matches(owner, shape, value):
    if shape is None:
        return value is None
    kind = shape["kind"]
    if kind == "scalar":
        name = shape["name"]
        if name == "u64":
            return isinstance(value, str) and re.fullmatch(r"0|[1-9][0-9]{0,19}", value) is not None and int(value) < 2**64
        if name in {"u8", "u32"}:
            return type(value) is int and 0 <= value < 2 ** int(name[1:])
        return type(value) is {"string": str, "bool": bool}[name]
    if kind == "option":
        return value is None or matches(owner, shape["value"], value)
    if kind == "list":
        return isinstance(value, list) and all(matches(owner, shape["value"], entry) for entry in value)
    if kind == "result":
        return isinstance(value, dict) and len(value) == 1 and any(
            branch in value and matches(owner, shape[branch], value[branch]) for branch in ("ok", "error")
        )
    require(kind == "named", f"unsupported fixture type {kind}")
    name = shape["name"]
    owner = interfaces[owner]["uses"].get(name, owner)
    interface = interfaces[owner]
    if name in interface["records"]:
        return record_matches(owner, interface["records"][name]["fields"], value)
    if name in interface["enums"]:
        return value in interface["enums"][name]["values"]
    if name in interface["variants"]:
        cases = interface["variants"][name]["values"]
        return any(
            value == case["name"] if case["type"] is None else
            isinstance(value, dict) and set(value) == {"tag", "value"} and
            value["tag"] == case["name"] and matches(owner, case["type"], value["value"])
            for case in cases
        )
    require(any(resource["name"] == name for resource in interface["resources"]), f"missing WIT type {owner}.{name}")
    if not isinstance(value, dict) or set(value) != {"$resource"}:
        return False
    handle = value["$resource"]
    return (isinstance(handle, dict) and set(handle) == {"type", "id"} and
            handle["type"] == f"stashd:plugin/{owner}.{name}" and
            isinstance(handle["id"], str) and bool(handle["id"]))


def record_matches(owner, fields, value):
    return (
        isinstance(value, dict) and set(value) == {field["name"] for field in fields}
        and all(matches(owner, field["type"], value[field["name"]]) for field in fields)
    )


def wire_matches(method, params=None, result=None, *, response=True):
    owner, *path, name = method.split(".")
    interface = interfaces[owner]
    functions = interface["functions"]
    receiver = []
    if path:
        resource = next((item for item in interface["resources"] if item["name"] == path[0]), None)
        require(resource is not None, f"missing resource for {method}")
        functions = resource["functions"]
        receiver = [{"name": "self", "type": {"kind": "named", "name": path[0]}}]
    function = next((item for item in functions if item["name"] == name), None)
    require(function is not None, f"missing method {method}")
    return (
        (params is None or record_matches(owner, receiver + function["arguments"], params))
        and (not response or matches(owner, function["result"], result))
    )


for sample in vectors["wire"]:
    require(wire_matches(sample["method"], sample.get("params"), sample["result"]) == sample.get("valid", True),
            f"unexpected wire validity: {sample}")

rpc_examples = json.loads((Path(__file__).resolve().parents[1] / "protocol/rpc-v1-vectors.json").read_text())
startup = next(example for example in rpc_examples["vectors"] if example["name"] == "hello-first")["frames-in-order"][-1]
require(wire_matches("input-plugin.acquire", startup["params"], response=False), "startup must use exact acquisition request")

wire = {sample["method"]: sample for sample in vectors["wire"] if sample.get("valid", True)}
payload = bytes(wire["io-host.staged-writer.write"]["params"]["bytes"])
artifact = wire["io-host.staged-writer.finish"]["result"]["ok"]
checkpoint = wire["input-host.acquisition-reservation.checkpoint"]
receipt = checkpoint["result"]["ok"]
require(checkpoint["params"]["artifact"] == artifact, "checkpoint must echo the exact finished descriptor")
require(receipt["sha512"] == hashlib.sha512(payload).hexdigest() and receipt["size-bytes"] == str(len(payload)),
        "receipt must measure the example bytes")
require(wire["input-host.reserve"]["result"] == {"ok": {"tag": "already-accepted", "value": receipt}},
        "replacement reservation must expose the same receipt")

legacy = vectors["legacy"]
require(legacy["supported"] == ["stashd:plugin@0.19.0", schema["package"]] and
        legacy["contract"] == legacy["supported"][0], "select exact bindings before launch")
old, new = legacy["legacy-success"], legacy["modern-success"]
require(set(old) == {"ok"} and set(old["ok"]) == {"artifacts", "outcome"} and
        old["ok"]["outcome"] == "complete" and
        matches("io-host", {"kind": "list", "value": {"kind": "named", "name": "staged-artifact"}}, old["ok"]["artifacts"]),
        "legacy result adopts returned staged artifacts")
require(not wire_matches("input-plugin.acquire", result=old) and wire_matches("input-plugin.acquire", result=new),
        "0.19 and 0.20 results are not interchangeable")


class Trace:
    """Small decision oracle: one bound Item, Asset and scope, no host I/O."""

    def __init__(self):
        self.attempt = "A"
        self.authority = "ok"
        self.resume = "ok"
        self.decision = None
        self.retry_gap = None
        self.revision = 0
        self.coverage = None
        self.settled = None
        self.continuation = None
        self.expected = {}
        self.accepted = {}
        self.reserved = {}
        self.written = {}
        self.finished = {}

    def activate(self, attempt):
        if self.settled is not None or self.authority == "cancelled":
            return "closed"
        self.attempt = attempt
        self.resume = "resume-required"
        self.decision = None
        self.authority = "ok"
        self.reserved.clear()
        self.written.clear()
        self.finished.clear()
        return "ok"

    def retry_missing(self, key, size):
        self.retry_gap = key
        self.expected[key] = size
        self.resume = "resume-required"
        return "ok"

    def confirm(self, compatibility, basis="saved"):
        if basis != "saved" or self.decision not in (None, compatibility):
            return "conflict"
        self.decision = compatibility
        self.resume = "ok" if compatibility == "compatible" else "source-incompatible"
        return self.resume

    def cancel(self):
        self.authority = "cancelled"
        return "ok"

    def interrupt(self):
        self.authority = "stale-authority"
        return "interrupted"

    def declare(self, key, size):
        if self.resume != "ok":
            return self.resume
        if self.retry_gap is not None and key != self.retry_gap:
            return "not-declared"
        if not re.fullmatch(r"[A-Za-z0-9._/-]{1,255}", key) or any(part in {"", ".", ".."} for part in key.split("/")):
            return "protocol-failure"
        if key in self.expected:
            return "ok" if self.expected[key] == size else "conflict"
        if self.coverage is not None:
            return "closed"
        self.expected[key] = size
        self.revision += 1
        return "ok"

    def lookup(self, key, namespace="bound"):
        if namespace != "bound":
            return "denied"
        return self.accepted[key][0] if key in self.accepted else "missing"

    def reserve(self, key, allowance):
        if self.resume != "ok":
            return self.resume
        if key not in self.expected:
            return "not-declared"
        if key in self.accepted:
            return self.lookup(key)
        if key in self.reserved:
            return "busy"
        self.reserved[key] = allowance
        self.written[key] = ""
        return "reserved"

    def extend(self, key, increment, capacity):
        proposed = self.reserved[key] + increment
        if proposed > capacity:
            return "capacity"
        self.reserved[key] = proposed
        return "ok"

    def write(self, key, data):
        staged = self.written[key]
        if staged is None:
            return "writer-failed"
        actual = len((staged + data).encode())
        exact = self.expected[key]
        if actual > self.reserved[key] or exact is not None and actual > exact:
            self.written[key] = None
            return "denied"
        self.written[key] = staged + data
        return "ok"

    def finish(self, key, data):
        # `data` is the final write before finish, or empty after prior writes.
        if self.write(key, data) != "ok":
            return "writer-failed"
        self.finished[key] = self.written[key]
        return "staged"

    def checkpoint(self, attempt, key, data, continuation, *, lose_reply=False):
        if attempt != self.attempt:
            return "stale-authority"
        if self.authority != "ok":
            return self.authority
        if self.resume != "ok":
            return self.resume
        if key not in self.finished or self.finished[key] != data:
            return "protocol-failure"
        if key in self.accepted:
            receipt, previous = self.accepted[key]
            return receipt if previous == continuation else "conflict"
        if self.expected[key] not in (None, len(data.encode())):
            return "conflict"
        receipt = f"receipt-{len(self.accepted) + 1}"
        self.accepted[key] = (receipt, continuation)
        self.continuation = continuation
        return "reply-lost" if lose_reply else receipt

    def seal(self, coverage):
        if self.resume != "ok":
            return self.resume
        # Fixtures seal the only Asset and its enclosing scope in one update.
        self.coverage = coverage
        self.revision += 1
        return "ok"

    def set_continuation(self, continuation):
        if self.resume != "ok":
            return self.resume
        self.continuation = continuation
        self.revision += 1
        return "ok"

    def settle(self, attempt, outcome, revision=None, *, lose_reply=False):
        if attempt != self.attempt:
            return "stale-authority"
        if self.authority != "ok":
            return self.authority
        if self.resume != "ok":
            return self.resume
        missing = self.expected.keys() - self.accepted.keys()
        justified = "partial" if missing or self.coverage == "partial" else self.coverage
        if self.coverage is None or outcome != justified or revision not in (None, self.revision):
            return "protocol-failure"
        self.settled = outcome
        self.continuation = None
        return "reply-lost" if lose_reply else outcome


for case in vectors["traces"]:
    trace = Trace()
    for index, (operation, arguments, expected) in enumerate(case["steps"]):
        if operation == "checkpoint-lost":
            actual = trace.checkpoint(*arguments, lose_reply=True)
        elif operation == "confirm-lost":
            require(trace.confirm(*arguments) == "ok", "lost affirmation must be durable")
            actual = "reply-lost"
        elif operation == "settle-lost":
            actual = trace.settle(*arguments, lose_reply=True)
        else:
            method = "set_continuation" if operation == "continuation" else operation.replace("-", "_")
            actual = getattr(trace, method)(*arguments)
        require(actual == expected, f"{case['name']}, step {index + 1}: {actual!r} != {expected!r}")
    final = {"accepted": len(trace.accepted), "revision": trace.revision,
             "continuation": trace.continuation, "settled": trace.settled}
    require(final == case["final"], f"{case['name']}: final state {final}")

print(f"Input acquisition: {len(vectors['wire'])} wire examples, {len(vectors['traces'])} decision traces, legacy isolation passed")
