#!/usr/bin/env python3
"""Check semantic invariants in the generated WIT and package schemas."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


schema_path, package_schema_path = map(Path, sys.argv[1:3])
schema = json.loads(schema_path.read_text(encoding="utf-8"))
package_schema = json.loads(package_schema_path.read_text(encoding="utf-8"))
repo_root = Path(__file__).resolve().parents[1]
execution_path = repo_root / "protocol" / "component-execution.md"
shared_values_path = Path(os.environ.get("STASHD_SHARED_VALUES_SPEC", repo_root / "protocol" / "shared-values.md"))
input_values_path = Path(os.environ.get("STASHD_INPUT_VALUES_SPEC", repo_root / "protocol" / "input-values.md"))
readme_path = Path(os.environ.get("STASHD_README", repo_root / "README.md"))
enrichment_path = Path(os.environ.get("STASHD_ENRICHMENT_SPEC", repo_root / "protocol" / "enrichment-capabilities.md"))
byte_ranges_path = repo_root / "protocol" / "byte-ranges.md"
preserved_asset_grants_path = repo_root / "protocol" / "preserved-asset-grants.md"
collection_export_wit_path = Path(os.environ.get("STASHD_COLLECTION_EXPORT_WIT", repo_root / "wit" / "collection-export.wit"))
if not enrichment_path.is_file():
    raise SystemExit("normative Enrichment capability discovery document is missing")
enrichment_text = enrichment_path.read_text(encoding="utf-8").casefold()
collection_export_wit_text = collection_export_wit_path.read_text(encoding="utf-8").casefold()
collection_export_requirements = (
    ("complete encoded lifecycle request must\n        /// fit the plugin-advertised rpc receive-frame maximum",),
    ("hidden smaller request-message byte ceiling", "entry count has no"),
    ("entry count has no", "separate universal limit"),
    ("host may enforce an explicit collection export artifact", "complete encoded lifecycle response must\n        /// fit the host-advertised rpc receive-frame maximum", "separate hidden encoded-response ceiling"),
    ("explicit collection export", "artifact/domain constraint is exceeded", "rpc frame-size failures are not", "plugins must not return this case"),
    ("receiver's negotiated rpc receive maximum", "transport oversize is not normalized to that lifecycle\n    /// error"),
)
if any(any(term not in collection_export_wit_text for term in group) for group in collection_export_requirements):
    raise SystemExit("Collection Export WIT comments must distinguish negotiated frame maxima from explicit artifact/domain limits")
enrichment_requirements = (
    ("deterministic, local, credentialless discovery",),
    ("must not perform remote service discovery, preflight execution, or an availability check",),
    ("supplied value context plus local installed component/package state",),
    ("must not require or depend on credentials", "http", "remote calls or service health"),
    ("helper execution, staging, progress callbacks, or asset byte reads through `enrichment-host.open-asset`",),
    ("discovery determines applicability from those descriptors and metadata, not by opening or examining asset bytes",),
    ("applicability and attemptability, not guaranteed success",),
    ("execution-time authentication failures", "reported by `enrich`"),
    ("options must not require a live remote lookup",),
    ("capability.id` is the stable, opaque, plugin-owned identity",),
    ("revision must change when the accepted or interpreted caller configuration contract changes semantically",),
    ("presentation-only changes", "do not require a revision change"),
    ("unsupported/stale revision, it must return `plugin-error.unsupported`",),
    ("must return `plugin-error.invalid-configuration`",),
    ("an empty list is an ordinary successful result",),
    ("each `capability.id` must occur at most once", "regardless of revision"),
    ("for caller configuration, each option key may occur at most once",),
    ("an advertised option must have at least one choice",),
    ("`configuration-choice.value` must be unique",),
    ("within one capability, every `configuration-option.key` must be unique",),
    ("require exactly one selection for each required option", "zero or one for each optional option"),
    ("duplicate `configuration-value.key`", "even when values are identical"),
    ("reject unknown keys",),
    ("every supplied value must exactly equal one advertised choice value",),
    ("do not choose first/last, deduplicate, or treat repeated keys as multi-select",),
    ("must not discard, select, rewrite, or convert these producer violations to `plugin-error.invalid-configuration`", "contract/protocol"),
    ("not rpc/protocol failures", "duplicate selections, unknown keys"),
    ("identity comparisons use exact transported string equality", "must not trim, case-fold, unicode-normalize"),
)
if any(any(term not in enrichment_text for term in group) for group in enrichment_requirements):
    raise SystemExit("Enrichment capability discovery specification is missing a required semantic invariant")
if not byte_ranges_path.is_file():
    raise SystemExit("shared host-mediated byte-range specification is missing")
if not preserved_asset_grants_path.is_file():
    raise SystemExit("shared preserved Asset invocation grant specification is missing")
if not execution_path.is_file():
    raise SystemExit("normative component execution document is missing")
execution = execution_path.read_text(encoding="utf-8").lower()
execution_requirements = (
    ("stdin", "host-to-plugin rpc v1 byte channel"),
    ("stdout", "plugin-to-host rpc v1 byte channel", "only valid rpc v1 framed messages", "must not write banners"),
    ("stderr", "ordinary diagnostic channel, not part of rpc v1"),
    ("stdout", "any stdout bytes not forming canonical framing are a protocol failure"),
    ("first stdout frame", "hello"),
    ("only after successful hello", "lifecycle request"),
    ("working directory", "unpacked package root"),
    ("protocol requires no command-line arguments", "must not require core-specific"),
    ("no environment variable is guaranteed", "inherited host environment"),
    ("process reuse across sequential lifecycle invocations is host/runtime policy",),
    ("correctness must not depend on mutable process-local state surviving",),
    ("resources, grants, streams, staged outputs, and references become invalid at invocation end",),
    ("before hello completes, process exit is startup failure",),
    ("process exit or a broken rpc channel before a valid lifecycle response is accepted", "never a successful lifecycle result"),
    ("later process exit must not retroactively change it",),
    ("rpc", "error"),
    ("top-level", "field is invalid in a response envelope"),
    ("typed",),
    ("must not continue processing later frames",),
)
if any(any(term not in execution for term in group) for group in execution_requirements):
    raise SystemExit("component execution specification is missing a required semantic invariant")
if not shared_values_path.is_file() or not input_values_path.is_file():
    raise SystemExit("normative shared-value or Input-value specification is missing")
shared_values_text = shared_values_path.read_text(encoding="utf-8").casefold()
shared_values_requirements = (
    ("receiver-enforceable validation", "producer obligations", "receiver-valid; that does not prove producer conformance"),
    ("json` must be syntactically valid interoperable json", "parsed root is an object"),
    ("objects at every depth must not contain duplicate member names",),
    ("no canonical json/jcs requirement applies", "host must not interpret", "normalize or reconstruct json"),
    ("`schema` must have a string length greater than zero", "receivers must not trim whitespace", "`example`"),
    ("receivers must not trim whitespace", "properties that do not require interpreting plugin-owned schema", "`example`, `example@1`"),
    ("must use a schema identifier it owns/defines", "make it versioned or revision-bearing according to its own identifier scheme", "different schema identity/revision"),
    ("core maintains no universal schema ownership registry", "the generic core/host validator must not infer them by parsing opaque schema names"),
    ("must reject the containing protocol value", "convert the violation to a lifecycle `plugin-error`", "drop only the bad facet"),
    ("must not enforce this by scanning names", "structurally valid metadata remains receiver-valid"),
    ("canonical host does not maintain schema histories", "does not compare old/new json structures", "parse version components", "order revisions"),
    ("a successful non-eof result `ok(some(bytes))` must contain at least one byte", "`ok(some([]))` is invalid"),
    ("`ok(none)` is the only eof representation", "eof is sticky"),
    ("advertised receive-frame maximum", "no separate hidden stream chunk byte ceiling"),
    ("fraction = none` means indeterminate or stage-only", "must not derive a percentage"),
    ("inclusive range `[0.0, 1.0]`", "must be finite"),
    ("must reject it, not clamp it", "no universal monotonicity rule applies"),
)
if any(any(term not in shared_values_text for term in group) for group in shared_values_requirements):
    raise SystemExit("shared-value specification is missing a required metadata, stream, or progress invariant")
input_values_text = input_values_path.read_text(encoding="utf-8").casefold()
input_values_requirements = (
    ("`none` | `false`", "no byte-size value is currently known"),
    ("`some(n)` | `false`", "non-estimated byte-size value"),
    ("`some(n)` | `true`", "estimated byte size"),
    ("| `none` | `true` | invalid:",),
    ("resolved-input` and `discovered-item` use the same", "must reject the containing value"),
    ("later `discover` invocation", "without an undocumented in-memory mapping"),
    ("resolved-input.id`, which the host later supplies as `discovery-request.input-id`", "later `discover` invocation"),
    ("acquire` receives the complete `discovered-item`", "later invocation"),
    ("later invocation", "must not require an undocumented process-local object"),
    ("correctness must not depend on an undocumented mutable process-local mapping",),
    ("continuation` and `discovery-refresh-state`", "self-sufficient across process/invocation boundaries", "no credential material"),
    ("no persistence api or wit fields",),
)
if any(any(term not in input_values_text for term in group) for group in input_values_requirements):
    raise SystemExit("Input value specification is missing a required size or independent-invocation invariant")
if readme_path.is_file():
    readme_text = readme_path.read_text(encoding="utf-8")
    stale_claims = (
        "A `publish-request` contains only the preserved `items` selected",
        "`publication.destination-metadata`",
        "optional staged\nand filesystem publication results",
        "`publication.files` is an inline filesystem result list",
        "`publication.destination-metadata` is an inline final result field",
        "receipts in inline destination metadata",
        "`prepare`, `publish`, `finalize` are current lifecycle calls",
    )
    if any(claim in readme_text for claim in stale_claims):
        raise SystemExit("README retains a contradicted current Broadcast claim")
    collection_export_readme_requirements = (
        ("each encoded stream read/write message must", "peer-advertised rpc receive-frame maximum"),
        ("no separate hidden", "stream-chunk byte ceiling"),
        ("requests and responses must fit the negotiated rpc frame maxima",),
        ("hosts may separately enforce explicit\ncollection export artifact/domain limits", "host-reserved `limit-exceeded` outcome"),
        ("rpc transport oversize itself is not", "normalized to `limit-exceeded`"),
        ("when the goal\nis to generate or publish a large catalogue, use broadcast",),
    )
    if any(any(term not in readme_text.casefold() for term in group) for group in collection_export_readme_requirements):
        raise SystemExit("README must align stream and Collection Export sizing with negotiated RPC frames and explicit artifact/domain limits")
    for required_phrase in (
        "bounded reporter-based",
        "Filesystem-relative file records are reported incrementally through\n`publication-reporter.report-files`",
        "`publication.files` is only the `complete` / `not-applicable` status",
        "non-empty stream",
        "sticky EOF",
        "Input size-estimate/independent-identity semantics",
        "protocol/shared-values.md",
        "protocol/input-values.md",
        "protocol/preserved-asset-grants.md",
        "Broadcast grants follow Item delivery",
        "The reference string alone\nis not authority",
    ):
        if required_phrase not in readme_text:
            raise SystemExit(f"README is missing current shared invariant guidance: {required_phrase}")
input_wit_text = (repo_root / "wit" / "input.wit").read_text(encoding="utf-8").casefold()
if "the complete item, especially stable `id` and opaque `reference`" not in input_wit_text or "later independent acquire" not in input_wit_text or "`id` is the input identity used as `discovery-request.input-id`" not in input_wit_text or "later independent discover calls" not in input_wit_text:
    raise SystemExit("Input WIT guidance must link shared size and cross-invocation identity semantics")
io_wit_text = (repo_root / "wit" / "io.wit").read_text(encoding="utf-8").casefold()
if "protocol/shared-values.md" not in io_wit_text or "some([])` is invalid" not in io_wit_text:
    raise SystemExit("shared WIT value guidance must link metadata, stream, and progress rules")
staging_path = Path(os.environ.get("STASHD_STAGING_SPEC", repo_root / "protocol" / "staging.md"))
if not staging_path.is_file():
    raise SystemExit("normative staged output specification is missing")
staging = staging_path.read_text(encoding="utf-8").lower()
staging_requirements = (
    ("only a successful `staged-writer.finish()` creates and registers an artifact", "exactly one artifact"),
    ("non-empty opaque reference", "must not expose or encode a path", "another invocation"),
    ("a descriptor from an earlier invocation is never resolved", "every staged-artifact lookup is limited to the current invocation registry"),
    ("host computes `size-bytes` from bytes successfully written", "factual host-observed state"),
    ("`media-type` and `metadata` originate in `staging-area.create`", "freezes them into the canonical descriptor"),
    ("compare the entire supplied descriptor", "`reference`", "`media-type`", "`size-bytes`", "`metadata`"),
    ("unknown, fabricated, stale, or other-invocation references return `stream-error.missing`", "known reference with any descriptor-field mismatch returns `stream-error.denied`"),
    ("canonical descriptor may be reopened repeatedly in the same invocation", "new invocation-scoped canonical `byte-stream`"),
    ("**open**", "**poisoned**", "**finished**"),
    ("any typed `finish` failure from open transitions open to poisoned", "returns no descriptor", "registers no completed artifact", "registration is atomic with successful finalization"),
    ("because it returns `staging-error`, transitions open to poisoned", "host's advertised receive-frame maximum", "must not impose a smaller private rpc/chunk byte ceiling"),
    ("subsequent `write` and `finish` calls fail deterministically with `staging-error.failed(...)`", "a poisoned writer cannot recover"),
    ("subsequent `write` and second `finish` calls fail deterministically", "finish does not consume the writer resource"),
    ("dropping an open or poisoned writer discards partial unpublished output", "dropping a finished writer releases only the writer resource handle"),
    ("must validate every staged-artifact descriptor", "reject the entire result", "not partially accept valid descriptors"),
    ("exactly match its canonical host-issued descriptor", "a live writer handle is not required"),
    ("`input-plugin.acquire` returns no staged artifacts", "only `acquisition-reservation.checkpoint` accepts custody"),
    ("enrichment-plugin.enrich", "enrichment-result.assets[].artifact", "each `derived-asset.artifact` is a `staged-artifact`"),
    ("broadcast-plugin.publish", "publication.artifact", "when that optional value is `some`"),
    ("collection export does not use or adopt `staged-artifact`", "output transport remains separate"),
    ("same canonical reference", "must not occur more than once", "reject the whole result"),
    ("completed staged artifacts that were neither checkpointed by input nor returned for adoption", "discarded at invocation end"),
    ("every staged-artifact lookup is limited to the current invocation registry", "no cross-invocation continuation exists"),
)
if any(any(term not in staging for term in group) for group in staging_requirements):
    raise SystemExit("staged output specification is missing a required authority, state, or adoption invariant")
package_document = (repo_root / "protocol" / "plugin-package.md").read_text(encoding="utf-8").lower()
component_identity_requirements = (
    "different worlds sharing an executable are distinguishable through their canonical lifecycle methods",
    "components with the same wit world that share an artifact must not require knowledge of the selected component id for correctness",
    "same-world aliases must not rely on hidden component-selection state",
    "core retains the selected component identity",
    "no component id is added as a universal lifecycle field",
)
if any(term not in package_document for term in component_identity_requirements):
    raise SystemExit("package component identity semantics are missing a required shared-artifact invariant")

contracts = schema["contracts"]
packages = {contract["package"] for contract in contracts}
expected_package = "stashd:plugin@0.20.0"
if len(packages) != 1 or None in packages or packages != {schema["package"]} or schema["package"] != expected_package:
    raise SystemExit("WIT package identity mismatch")

interfaces = {
    name: interface
    for contract in contracts
    for name, interface in contract["interfaces"].items()
}
worlds = {
    name: world
    for contract in contracts
    for name, world in contract["worlds"].items()
}
world_count = sum(len(contract["worlds"]) for contract in contracts)
if len(worlds) != world_count:
    raise SystemExit("WIT world names must be unique across the package")
canonical_worlds = {
    "input-world": ({"io-host", "input-host", "http-host", "progress-host", "plugin-types", "logging-host"}, {"input-plugin"}),
    "broadcast-world": ({"io-host", "broadcast-host", "http-host", "progress-host", "plugin-types", "logging-host"}, {"broadcast-plugin"}),
    "enrichment-world": ({"io-host", "enrichment-host", "http-host", "progress-host", "plugin-types", "logging-host"}, {"enrichment-plugin"}),
    "collection-export-world": ({"plugin-types", "logging-host"}, {"collection-export-plugin"}),
}
if set(worlds) != set(canonical_worlds):
    raise SystemExit("E_WORLD_SET: canonical worlds differ")
for name, (expected_imports, expected_exports) in canonical_worlds.items():
    for direction, expected in (("imports", expected_imports), ("exports", expected_exports)):
        actual = worlds[name][direction]
        if set(actual) != expected or len(actual) != len(expected):
            raise SystemExit(f"E_WORLD_MEMBERS: {name}.{direction}")
if len(interfaces) != sum(len(contract["interfaces"]) for contract in contracts):
    raise SystemExit("E_INTERFACE_DUPLICATE: interface names must be unique")

for name, world in worlds.items():
    imports = world["imports"]
    exports = world["exports"]
    if not imports or not exports:
        raise SystemExit(f"component world {name!r} must keep its own host imports and plugin exports")
    if any(interface not in interfaces for interface in imports + exports):
        raise SystemExit(f"component world {name!r} references an interface outside the WIT package")

if package_schema.get("x-stashd-contract-package") != schema["package"] or package_schema.get("x-stashd-contract-package") != expected_package:
    raise SystemExit("plugin package schema refers to a different WIT package identity")
if package_schema.get("type") != "object" or package_schema.get("additionalProperties") is not False:
    raise SystemExit("E_MANIFEST_ROOT: root must be a closed object")
if set(package_schema.get("properties", {})) != {"id", "version", "contract", "components"}:
    raise SystemExit("E_MANIFEST_FIELDS: root fields differ")
for name in ("id", "version"):
    if package_schema["properties"][name].get("type") != "string" or package_schema["properties"][name].get("minLength") != 1:
        raise SystemExit(f"E_MANIFEST_STRING: {name}")
package_required = set(package_schema.get("required", []))
if package_required != {"id", "version", "contract", "components"}:
    raise SystemExit("plugin package schema must declare its id, version, exact contract identity, and components")
package_contract = package_schema.get("properties", {}).get("contract", {})
if package_contract.get("type") != "string" or package_contract.get("pattern") != r"^stashd:plugin@[0-9]+\.[0-9]+\.[0-9]+$":
    raise SystemExit("plugin package schema must require a well-formed exact WIT contract identity")
package_properties = package_schema.get("properties", {})
if {"role", "kind"} & package_properties.keys():
    raise SystemExit("plugin package schema must not encode a singular role or kind")
components_schema = package_properties.get("components", {})
if components_schema.get("type") != "object":
    raise SystemExit("plugin package components must be an object keyed by component identity")
if components_schema.get("minProperties", 0) < 1:
    raise SystemExit("plugin package must contain at least one component")
if components_schema.get("maxProperties") is not None:
    raise SystemExit("plugin package schema must permit multiple components")
if "properties" in components_schema or components_schema.get("additionalProperties") != {"$ref": "#/$defs/component"}:
    raise SystemExit("plugin package components must be independently identified by object key")
if components_schema.get("propertyNames", {}).get("pattern") != "^[a-z0-9][a-z0-9._-]*$":
    raise SystemExit("component identities must use the stable component-ID pattern")
component_definition = package_schema.get("$defs", {}).get("component", {})
if component_definition.get("type") != "object":
    raise SystemExit("E_MANIFEST_COMPONENT: component must be an object")
if set(component_definition.get("required", [])) != {"world", "artifact"}:
    raise SystemExit("each identified component must declare its WIT world and artifact")
component_properties = component_definition.get("properties", {})
if set(component_properties) != {"world", "artifact", "credential_slots"}:
    raise SystemExit("component declarations must contain world, artifact, and component-scoped credential slots")
credential_slots_schema = component_properties["credential_slots"]
if credential_slots_schema.get("type") != "object" or credential_slots_schema.get("propertyNames", {}).get("pattern") != "^[a-z0-9][a-z0-9._-]*$":
    raise SystemExit("credential slots must be component-local stable identifiers")
slot_schema = package_schema.get("$defs", {}).get("credential-slot", {})
if credential_slots_schema.get("additionalProperties") != {"$ref": "#/$defs/credential-slot"}:
    raise SystemExit("component slot names must map to credential slot declarations")
if slot_schema.get("required") != ["label", "required"] or slot_schema.get("additionalProperties") is not False:
    raise SystemExit("credential slots must contain only presentation label, optional description, and required semantics")
if set(slot_schema.get("properties", {})) != {"label", "required", "description"}:
    raise SystemExit("credential slot declarations must not include credential taxonomy or secret material")
if slot_schema.get("type") != "object" or slot_schema["properties"]["label"].get("type") != "string" or slot_schema["properties"]["label"].get("minLength") != 1 or slot_schema["properties"]["required"].get("type") != "boolean" or slot_schema["properties"]["description"].get("type") != "string":
    raise SystemExit("E_MANIFEST_SLOT: credential slot constraints differ")
if component_properties["world"].get("type") != "string":
    raise SystemExit("E_MANIFEST_WORLD: world must be a string")
slot_text = json.dumps(slot_schema, sort_keys=True).lower()
if any(term in slot_text for term in ("reference", "secret", "provider", "oauth", "token", "password", "scope", "header", "query")):
    raise SystemExit("credential slot schema must not encode credential values or taxonomy")
if component_properties["world"].get("enum") != sorted(worlds):
    raise SystemExit("component world choices must match the canonical WIT worlds exactly")
if component_definition.get("additionalProperties") is not False:
    raise SystemExit("component declarations must reject unspecified fields")
artifact_schema = component_properties.get("artifact", {})
if artifact_schema.get("type") != "string" or artifact_schema.get("minLength") != 1:
    raise SystemExit("component artifacts must be non-empty strings")
if artifact_schema.get("pattern") != r"^[^/\\:\u0000-\u001F\u007F][^\\:\u0000-\u001F\u007F]*$":
    raise SystemExit("component artifacts must use the canonical portable path syntax")
if "protocol/package-artifact.md" not in artifact_schema.get("description", ""):
    raise SystemExit("component artifacts must reference the normative resolution rules")
package_metadata_document = Path(__file__).resolve().parents[1] / "protocol" / "plugin-package.md"
package_metadata_text = package_metadata_document.read_text(encoding="utf-8") if package_metadata_document.is_file() else ""
if not package_metadata_text.startswith("# Plugin package metadata") or "Component credential slots" not in package_metadata_text:
    raise SystemExit("normative component credential-slot semantics must be documented")
for loading_semantic in (
    "`<package-root>/stashd-plugin.json`",
    "unpacked package root representing an immutable package snapshot",
    "UTF-8 encoded JSON",
    "rejecting duplicate JSON object member names at any nesting depth",
    "MUST NOT normalize names or compare them case-insensitively",
    "MUST reject a duplicate-member manifest before schema validation",
    "MUST NOT search directories",
    "malformed JSON",
    "unsupported contract identity",
    "resolve every declared component artifact against this same package root",
    "may begin only after all loading steps succeed",
):
    if loading_semantic.casefold() not in package_metadata_text.casefold():
        raise SystemExit(f"normative package loading semantics are missing: {loading_semantic}")
for semantic in (
    "(package id, component id, slot name)",
    "presentation metadata only",
    "required: true",
    "required: false",
    "MUST NOT silently transfer its binding",
    "MUST correspond to slots declared by that component",
    "input-host.open-credential(reference)",
    "helper capabilities mediate credential use",
):
    if semantic.casefold() not in package_metadata_text.casefold():
        raise SystemExit(f"normative package metadata document is missing: {semantic}")

for semantic in (
    "every valid package declares exactly one such identity",
    "reject unsupported identities",
    "before launching a component process",
    "no semver compatibility is implied",
    "rpc `hello` version negotiation remains separate from wit contract compatibility",
):
    if semantic not in package_document.casefold():
        raise SystemExit(f"normative package contract binding semantics are missing: {semantic}")

package_schema_text = json.dumps(package_schema, sort_keys=True).lower()
implementation_terms = ("php", "composer", "class-name", "entrypoint", "implementation-language")
if any(term in package_schema_text for term in implementation_terms):
    raise SystemExit("plugin package schema must remain language-independent")

input_contract = next(contract for contract in contracts if contract["file"] == "wit/input.wit")
input_host = input_contract["interfaces"]["input-host"]
input_plugin = input_contract["interfaces"]["input-plugin"]
io_contract = next((contract for contract in contracts if contract["file"] == "wit/io.wit"), None)
if io_contract is None:
    raise SystemExit("the shared host-managed I/O contract is missing")
io_host = io_contract["interfaces"].get("io-host", {})
plugin_types = io_contract["interfaces"].get("plugin-types", {})
http_host = io_contract["interfaces"].get("http-host", {})
progress_host = io_contract["interfaces"].get("progress-host", {})
logging_host = io_contract["interfaces"].get("logging-host", {})


def fields(interface: dict, record_name: str) -> dict[str, dict]:
    record = interface.get("records", {}).get(record_name)
    if record is None:
        raise SystemExit(f"E_RECORD_MISSING: {record_name}")
    return {field["name"]: field["type"] for field in record["fields"]}


def contains_named_type(value: object, name: str) -> bool:
    if isinstance(value, dict):
        return (value.get("kind") == "named" and value.get("name") == name) or any(
            contains_named_type(child, name) for child in value.values()
        )
    return isinstance(value, list) and any(contains_named_type(child, name) for child in value)


def require_metadata_facet(interface: dict, record_name: str) -> None:
    if record_name not in interface["records"]:
        raise SystemExit(f"Input record missing: {record_name}")
    record_fields = fields(interface, record_name)
    if "metadata" not in record_fields or not contains_named_type(record_fields["metadata"], "plugin-metadata"):
        raise SystemExit(f"{record_name} must retain extensible plugin metadata")


metadata_fields = fields(io_host, "plugin-metadata")
if not {"schema", "json"} <= metadata_fields.keys():
    raise SystemExit("plugin-metadata must retain its schema identifier and JSON payload")
if set(metadata_fields) != {"schema", "json"} or any(metadata_fields[name] != {"kind": "scalar", "name": "string"} for name in ("schema", "json")):
    raise SystemExit("plugin-metadata must retain exactly the canonical schema and JSON string fields")

require_metadata_facet(input_host, "discovered-item")
require_metadata_facet(input_plugin, "resolved-input")
if input_host["uses"].get("plugin-metadata") != "io-host" or input_plugin["uses"].get("plugin-metadata") != "io-host":
    raise SystemExit("Input metadata facets must reuse the canonical io-host type")
if input_host["uses"].get("staged-artifact") != "io-host" or input_host["uses"].get("staged-writer") != "io-host" or "staged-artifact" in input_plugin["uses"]:
    raise SystemExit("Input checkpoints must reuse the canonical staged artifact and writer")
acquisition_fields = fields(input_plugin, "acquisition-result")
if acquisition_fields != {
    "scope-revision": {"kind": "scalar", "name": "u64"},
    "outcome": {"kind": "named", "name": "scope-coverage"},
}:
    raise SystemExit("Input acquisition must return only the scope revision and coverage")

preservation_cases = {case["name"]: case["type"] for case in input_host["variants"].get("scope-coverage", {}).get("values", [])}
if preservation_cases != {
    "complete": None,
    "partial": {"kind": "list", "value": {"kind": "named", "name": "deficiency"}},
    "indeterminate": {"kind": "named", "name": "outcome-diagnostic"},
} or input_plugin["uses"].get("scope-coverage") != "input-host":
    raise SystemExit("Input coverage requires complete, partial and indeterminate cases")

deficiency_dispositions = input_host.get("enums", {}).get("deficiency-disposition", {}).get("values", [])
if deficiency_dispositions != ["retryable", "terminal", "unknown"]:
    raise SystemExit("Input deficiencies must distinguish retryable, terminal, and unknown dispositions")
diagnostic_fields = fields(input_host, "outcome-diagnostic")
if diagnostic_fields != {"message": {"kind": "scalar", "name": "string"}, "evidence": {"kind": "list", "value": {"kind": "named", "name": "plugin-metadata"}}}:
    raise SystemExit("Input diagnostics must contain a message and canonical plugin metadata evidence")
deficiency_fields = fields(input_host, "deficiency")
if deficiency_fields != {"disposition": {"kind": "named", "name": "deficiency-disposition"}, "diagnostic": {"kind": "named", "name": "outcome-diagnostic"}}:
    raise SystemExit("Input deficiencies must pair a retry disposition with a generic diagnostic")
if {"url", "http-status", "resource-kind", "page-number", "attachment-id", "embed-type", "provider-error", "expected-count"} & (set(diagnostic_fields) | set(deficiency_fields) | set(acquisition_fields)):
    raise SystemExit("Input deficiency primitives must not encode provider/domain-specific fields")
if "retryable" in acquisition_fields:
    raise SystemExit("Input acquisition must not duplicate deficiency dispositions with an overall retryable flag")

input_host_size = fields(input_host, "discovered-item")
input_plugin_size = fields(input_plugin, "resolved-input")
for record_name, record_fields in (("discovered-item", input_host_size), ("resolved-input", input_plugin_size)):
    if record_fields.get("size-bytes") != {"kind": "option", "value": {"kind": "scalar", "name": "u64"}} or record_fields.get("size-estimated") != {"kind": "scalar", "name": "bool"}:
        raise SystemExit(f"Input {record_name} must retain optional byte size and its estimate flag")

broadcast_contract = next(contract for contract in contracts if contract["file"] == "wit/broadcast.wit")
broadcast_plugin = broadcast_contract["interfaces"]["broadcast-plugin"]
broadcast_host = broadcast_contract["interfaces"]["broadcast-host"]
item_fields = fields(broadcast_host, "item")
if not {"id", "assets", "metadata"} <= item_fields.keys():
    raise SystemExit("Broadcast Items must carry stable identity, preserved Assets, and plugin metadata facets")
if item_fields != {
    "id": {"kind": "scalar", "name": "string"},
    "assets": {"kind": "list", "value": {"kind": "named", "name": "preserved-asset"}},
    "metadata": {"kind": "list", "value": {"kind": "named", "name": "plugin-metadata"}},
} or broadcast_host["uses"].get("plugin-metadata") != "io-host":
    raise SystemExit("Broadcast Items must use the canonical io-host.plugin-metadata facets")
if item_fields["assets"] != {"kind": "list", "value": {"kind": "named", "name": "preserved-asset"}}:
    raise SystemExit("Broadcast Items must expose a generic list of preserved Assets")
preserved_asset_grants_text = preserved_asset_grants_path.read_text(encoding="utf-8").casefold()
for semantic in (
    "grant table", "possession, copying, guessing, or global validity of the string grants no authority",
    "item-collection.next(...)".casefold(), "references for items not yet delivered are not granted",
    "grants accumulate", "supplied `item-context.assets`", "capabilities(context)",
    "each grant belongs to exactly one lifecycle invocation", "grants do not transfer between invocations",
    "look up the exact supplied reference in the current invocation's grant table",
    "must not first search all preserved Assets", "if absent, return denied",
    "if that target is no longer available, return missing", "only then apply the shared",
    "fabricated and known-but-ungranted references must have the same authority failure".casefold(),
    "both in-range and out-of-range requests for an ungranted reference return denied",
):
    if semantic.casefold() not in preserved_asset_grants_text:
        raise SystemExit(f"preserved Asset grant semantics are missing: {semantic}")
legacy_item_fields = {"source-reference", "title", "description", "published-at", "duration-seconds", "resources"}
domain_item_fields = {
    "kind", "audio", "video", "author", "artist", "season", "episode", "language", "genre",
    "duration", "thumbnail", "publication-date", "published-date",
}
if (legacy_item_fields | domain_item_fields) & item_fields.keys():
    raise SystemExit("Broadcast Items must keep source/domain fields in plugin-owned metadata facets")
asset_fields = fields(io_host, "preserved-asset")
if broadcast_host["uses"].get("preserved-asset") != "io-host":
    raise SystemExit("Broadcast Items must reuse the canonical io-host.preserved-asset descriptor")
if "asset" in broadcast_plugin.get("records", {}):
    raise SystemExit("Broadcast must not restore its duplicate preserved Asset descriptor")
if item_fields["assets"] != {"kind": "list", "value": {"kind": "named", "name": "preserved-asset"}}:
    raise SystemExit("Broadcast Items must reference the shared preserved Asset record, not an inline copy")
if not {"id", "reference", "media-type", "size-bytes", "metadata"} <= asset_fields.keys():
    raise SystemExit("Broadcast Assets must retain generic identity, opaque reference, media type, size, and metadata")
if asset_fields["id"] != {"kind": "scalar", "name": "string"} or asset_fields["reference"] != {"kind": "scalar", "name": "string"}:
    raise SystemExit("Preserved Asset identity and host locator must remain opaque strings")
if asset_fields["media-type"] != {"kind": "option", "value": {"kind": "scalar", "name": "string"}} or asset_fields["size-bytes"] != {"kind": "scalar", "name": "u64"}:
    raise SystemExit("Broadcast Asset media type and size must remain generic representation facts")
if asset_fields["metadata"] != {"kind": "list", "value": {"kind": "named", "name": "plugin-metadata"}}:
    raise SystemExit("Preserved Assets must use canonical plugin metadata facets")
if asset_fields["size-bytes"] != {"kind": "scalar", "name": "u64"} or asset_fields["media-type"] != {"kind": "option", "value": {"kind": "scalar", "name": "string"}}:
    raise SystemExit("Preserved Asset representation facts must remain generic")
if {"url", "path", "provider-reference"} & asset_fields.keys():
    raise SystemExit("Preserved Asset references must not become domain locators")
if {"kind", "derivation-key", "url"} & asset_fields.keys():
    raise SystemExit("Broadcast Assets must not impose a kind taxonomy, derivation key, or public URL")
request_fields = fields(broadcast_plugin, "publish-request")
if request_fields != {
    "collection": {"kind": "named", "name": "item-collection"},
    "reporter": {"kind": "named", "name": "publication-reporter"},
    "maximum-report-records-per-batch": {"kind": "scalar", "name": "u32"},
}:
    raise SystemExit("Broadcast publish requests must contain invocation-scoped resources and the explicit report maximum")
collection_resources = {resource["name"]: resource for resource in broadcast_host.get("resources", [])}
collection = collection_resources.get("item-collection")
if collection is None or len(collection["functions"]) != 1:
    raise SystemExit("Broadcast host must expose one canonical Item collection resource")
next_function = collection["functions"][0]
if next_function.get("name") != "next" or next_function.get("arguments") != [{"name": "max-items", "type": {"kind": "scalar", "name": "u32"}}] or next_function.get("result") != {
    "kind": "result",
    "ok": {"kind": "option", "value": {"kind": "list", "value": {"kind": "named", "name": "item"}}},
    "error": {"kind": "named", "name": "collection-read-error"},
}:
    raise SystemExit("Broadcast collection reads must be bounded batches with distinct EOF")
collection_errors = {case["name"]: case["type"] for case in broadcast_host.get("variants", {}).get("collection-read-error", {}).get("values", [])}
if collection_errors != {"rejected": None, "limit-exceeded": None, "unavailable": {"kind": "scalar", "name": "string"}, "failed": {"kind": "scalar", "name": "string"}}:
    raise SystemExit("Broadcast collection must retain its small typed read error model")
if broadcast_plugin.get("records", {}).get("item") or "preserved-asset" in broadcast_plugin.get("uses", {}):
    raise SystemExit("Broadcast Item must have one host-boundary representation using canonical preserved Assets")
if "source" in broadcast_plugin.get("records", {}) or {"reference", "settings", "sources"} & request_fields.keys():
    raise SystemExit("Broadcast requests must not contain ambiguous or duplicated source/destination configuration")
configuration_fields = fields(broadcast_plugin, "destination-configuration")
if configuration_fields != {"settings": {"kind": "list", "value": {"kind": "named", "name": "setting"}}}:
    raise SystemExit("Broadcast must define explicit plugin-owned destination configuration")
broadcast_functions = {function["name"]: function for function in broadcast_plugin.get("functions", [])}
if set(broadcast_functions) != {"publish", "operation"}:
    raise SystemExit("Broadcast must expose direct publish and independent operation, without prepare/finalize phases")
publish = broadcast_functions["publish"]
if publish.get("arguments") != [
    {"name": "request", "type": {"kind": "named", "name": "publish-request"}},
    {"name": "configuration", "type": {"kind": "named", "name": "destination-configuration"}},
    {"name": "credentials", "type": {"kind": "list", "value": {"kind": "named", "name": "credential-binding"}}},
] or publish.get("result") != {
    "kind": "result",
    "ok": {"kind": "named", "name": "publication"},
    "error": {"kind": "named", "name": "plugin-error"},
}:
    raise SystemExit("Broadcast publish must accept one request and invocation credentials and return a publication directly")
operation = broadcast_functions["operation"]
if operation.get("arguments") != [
    {"name": "request", "type": {"kind": "named", "name": "operation-request"}},
    {"name": "credentials", "type": {"kind": "list", "value": {"kind": "named", "name": "credential-binding"}}},
] or operation.get("result") != {
    "kind": "result",
    "ok": {"kind": "named", "name": "operation-result"},
    "error": {"kind": "named", "name": "plugin-error"},
}:
    raise SystemExit("Broadcast operation must remain a separate interactive operation with its own request and result")
if {"preparation", "derived-artifact", "finalization-request", "continuation", "resume-state", "checkpoint"} & broadcast_plugin.get("records", {}).keys():
    raise SystemExit("Broadcast must not define cross-invocation preparation, continuation, or finalization state")
collection_text = (Path(__file__).resolve().parents[1] / "protocol" / "broadcast-collection.md").read_text(encoding="utf-8")
for semantic in (
    "fixed for", "at most once", "max-items > 0", "sticky",
    "granted only as each Item is successfully returned by `next(...)`",
    "limit-exceeded", "MUST accept `Ok(publication)` only after the collection has",
    "Remote side effects already performed may remain", "no cross-invocation Broadcast continuation",
    "new Items arriving in Core during publication MUST NOT be added",
    "Selected Items MUST NOT silently disappear due to unrelated state changes",
    "host MUST return every selected Item at most once",
    "A successful response before EOF is a protocol/contract violation",
    "single Item that\ncannot fit within the peer-advertised receive maximum",
):
    if semantic.casefold() not in collection_text.casefold():
        raise SystemExit(f"normative Broadcast collection semantics are missing: {semantic}")

publication_fields = fields(broadcast_plugin, "publication")
publication_artifact = publication_fields.get("artifact")
if publication_artifact != {"kind": "option", "value": {"kind": "named", "name": "staged-artifact"}} or broadcast_plugin["uses"].get("staged-artifact") != "io-host":
    raise SystemExit("Broadcast publication must allow no local artifact or the canonical staged artifact")
if publication_fields.get("files") != {"kind": "named", "name": "file-report-status"} or any(field["name"] == "files" and field["type"].get("kind") == "list" for field in broadcast_plugin["records"]["publication"]["fields"]):
    raise SystemExit("publication must express file completeness without an inline result list")
file_status = {value for value in broadcast_plugin.get("enums", {}).get("file-report-status", {}).get("values", [])}
if file_status != {"not-applicable", "complete"}:
    raise SystemExit("successful file report status must be exactly not-applicable or complete")
if "destination-metadata" in publication_fields:
    raise SystemExit("destination metadata must not be an inline publication list")
request_reporter = request_fields.get("reporter")
if request_reporter != {"kind": "named", "name": "publication-reporter"} or request_fields.get("maximum-report-records-per-batch") != {"kind": "scalar", "name": "u32"}:
    raise SystemExit("publish request must provide a reporter and explicit bounded batch maximum")
reporter = next((resource for resource in broadcast_host.get("resources", []) if resource["name"] == "publication-reporter"), None)
if reporter is None or {function["name"] for function in reporter["functions"]} != {"report-files", "report-destination-metadata"}:
    raise SystemExit("Broadcast must expose only the two bounded publication report calls")
for report in reporter["functions"]:
    if len(report.get("arguments", [])) != 1 or report["arguments"][0]["type"].get("kind") != "list" or report.get("result", {}).get("kind") != "result" or report["result"].get("ok") is not None or report["result"].get("error") != {"kind": "named", "name": "publication-report-error"}:
        raise SystemExit("publication report calls must accept a sequence and return typed atomic errors")
metadata_report = next(function for function in reporter["functions"] if function["name"] == "report-destination-metadata")
if metadata_report["arguments"][0]["type"] != {"kind": "list", "value": {"kind": "named", "name": "plugin-metadata"}}:
    raise SystemExit("destination reports must retain opaque canonical plugin-metadata facets")
if broadcast_plugin["uses"].get("plugin-metadata") != "io-host":
    raise SystemExit("Broadcast reporter must reuse canonical io-host.plugin-metadata")
publication_document = Path(__file__).resolve().parents[1] / "protocol" / "broadcast-publication.md"
publication_text = publication_document.read_text(encoding="utf-8") if publication_document.is_file() else ""
for semantic in (
    "exactly one `broadcast-host.publication-reporter`", "MUST be greater than zero",
    "contains 1 through that maximum records", "Each call is atomic", "accepts every record",
    "any error accepts none", "files: not-applicable", "zero accepted file records",
    "files: complete", "exhaustive canonical filesystem-relative file result",
    "each `relative-path` MUST occur at most once", "call order and then record order",
    "not one facet per remote object", "opaque", "sole commit point",
    "MUST discard all reporter state", "side effects", "There is no reporter finish/finalize phase",
    "There is no publication continuation, cursor, checkpoint",
):
    if semantic.casefold() not in publication_text.casefold():
        raise SystemExit(f"normative Broadcast publication semantics are missing: {semantic}")
published_file_fields = fields(next(contract for contract in contracts if contract["file"] == "wit/broadcast.wit")["interfaces"]["broadcast-host"], "published-file")
if published_file_fields.get("relative-path") != {"kind": "scalar", "name": "string"} or "source-reference" in published_file_fields:
    raise SystemExit("filesystem result paths must stay inside published-file without provider source references")
for value_interface in (broadcast_plugin, broadcast_contract["interfaces"].get("broadcast-host", {})):
    for record_name, record in value_interface.get("records", {}).items():
        if record_name != "published-file" and "relative-path" in {field["name"] for field in record["fields"]}:
            raise SystemExit("filesystem paths must remain scoped to optional published-file results")
if "artifact" in broadcast_plugin.get("records", {}):
    raise SystemExit("Broadcast must not duplicate the shared staged-artifact descriptor")

staged_fields = fields(io_host, "staged-artifact")
if not {"reference", "media-type", "size-bytes", "metadata"} <= staged_fields.keys():
    raise SystemExit("completed staged output must return the canonical generic staged-artifact descriptor")
if not contains_named_type(staged_fields["metadata"], "plugin-metadata"):
    raise SystemExit("staged artifacts must retain plugin-owned metadata")

# Inputs receive configured opaque credential bindings on every lifecycle call.
# The host owns the references and grants access only to the active invocation.
credential_reference = {"kind": "named", "name": "credential-reference"}
credential_binding = {"kind": "named", "name": "credential-binding"}
credential_refs = fields(io_host, "credential-reference")
if set(credential_refs) != {"id"} or credential_refs["id"] != {"kind": "scalar", "name": "string"}:
    raise SystemExit("credential references must remain opaque, language-neutral host identities")
credential_bindings = fields(io_host, "credential-binding")
if set(credential_bindings) != {"name", "reference"} or credential_bindings["name"] != {"kind": "scalar", "name": "string"} or credential_bindings["reference"] != credential_reference:
    raise SystemExit("credential bindings must map a plugin-defined slot to an opaque host reference")

allowed_credential_records = {("io-host", "credential-reference"), ("io-host", "credential-binding")}
for interface_name, interface in interfaces.items():
    for record_name in interface.get("records", {}):
        if "credential" in record_name and (interface_name, record_name) not in allowed_credential_records:
            raise SystemExit("credential selectors and bindings must use the existing canonical io-host records")

secret_field_names = {
    "credential", "credentials", "password", "secret", "token", "access-token",
    "refresh-token", "api-key", "private-key", "bearer",
}

def require_no_embedded_credentials(owner: str, record_set: dict) -> None:
    for record_name, record in record_set.items():
        for field in record["fields"]:
            if field["name"] in secret_field_names:
                raise SystemExit(f"{owner}.{record_name} must not carry credentials or raw secret fields")
            if any(contains_named_type(field["type"], name) for name in ("credential-reference", "credential-binding", "credential-access", "input-credential")):
                raise SystemExit(f"{owner}.{record_name} must keep credentials separate from generic data")

require_no_embedded_credentials("Input", input_host["records"])
require_no_embedded_credentials("plugin metadata", {"plugin-metadata": io_host["records"]["plugin-metadata"]})
credential_error = {"kind": "named", "name": "credential-error"}
credential_access = next((resource for resource in input_host.get("resources", []) if resource["name"] == "credential-access"), None)
credential_read = next((function for function in credential_access.get("functions", []) if function["name"] == "read"), None) if credential_access else None
if credential_read is None or credential_read.get("result") != {
    "kind": "result", "ok": {"kind": "scalar", "name": "string"}, "error": credential_error,
}:
    raise SystemExit("raw credential access must be an explicit, typed, invocation-scoped escape hatch")
open_credential = next((function for function in input_host.get("functions", []) if function["name"] == "open-credential"), None)
if open_credential is None or open_credential.get("arguments") != [
    {"name": "reference", "type": credential_reference},
] or open_credential.get("result") != {
    "kind": "result", "ok": {"kind": "named", "name": "credential-access"}, "error": credential_error,
}:
    raise SystemExit("credential access must resolve an opaque reference through the shared host boundary")
credential_errors = input_host["variants"].get("credential-error", {}).get("values", [])
if {value["name"] for value in credential_errors} != {"denied", "unavailable"}:
    raise SystemExit("credential denial and unavailability must remain distinguishable")
if any(resource["name"] == "credential-access" for resource in io_host.get("resources", [])):
    raise SystemExit("raw credential access must not become a shared host capability")

http_request_fields = fields(http_host, "http-request")
if http_request_fields.get("method") != {"kind": "scalar", "name": "string"}:
    raise SystemExit("shared HTTP methods must remain arbitrary validated token strings")
if "http-method" in http_host.get("enums", {}):
    raise SystemExit("shared HTTP methods must not be a closed enum")
input_http_credential = http_request_fields.get("credential")
if input_http_credential != {"kind": "option", "value": credential_reference}:
    raise SystemExit("shared HTTP must select credentials through the opaque reference model")
http_errors = {value["name"] for value in http_host["variants"].get("http-error", {}).get("values", [])}
if not {"denied", "credential-unavailable", "authentication-rejected"} <= http_errors:
    raise SystemExit("shared HTTP must distinguish access denial, unavailable credentials, and authentication rejection")
source_value_fields = fields(input_host, "source-value")
option_fields = fields(input_plugin, "input-option")
for record_name, record_fields in (("source-value", source_value_fields), ("input-option", option_fields)):
    if any(contains_named_type(value, "input-credential") or contains_named_type(value, "credential-access") for value in record_fields.values()):
        raise SystemExit(f"{record_name} must not carry raw or access-handle credential material")
    credentialish = {"credential", "credentials", "password", "secret", "token", "api-key", "private-key"}
    if credentialish & record_fields.keys():
        raise SystemExit(f"{record_name} must not grow direct credential or secret fields")
metadata_record = io_contract["interfaces"]["io-host"]["records"]["plugin-metadata"]
source_record = input_host["records"]["source"]
for record_name, record in (("plugin-metadata", metadata_record), ("source", source_record)):
    record_names = {field["name"] for field in record["fields"]}
    if credentialish & record_names:
        raise SystemExit(f"{record_name} must not become a credential transport")
if "input-credential" in input_plugin["records"]:
    raise SystemExit("the acquisition-only raw Input credential model must be removed")

def require_credential_bindings(function_name: str, interface: dict = input_plugin) -> None:
    function = next((function for function in interface["functions"] if function["name"] == function_name), None)
    if function is None or not any(
        argument["name"] == "credentials"
        and argument["type"] == {"kind": "list", "value": credential_binding}
        for argument in function["arguments"]
    ):
        raise SystemExit(f"Input {function_name} must receive host-authorized credential bindings")

for lifecycle_phase in ("resolve", "discover"):
    require_credential_bindings(lifecycle_phase)

# Discovery has exactly one delivery path: acknowledged bounded batches.
discovery_functions = {function["name"]: function for function in input_plugin.get("functions", [])}
host_functions = {function["name"]: function for function in input_host.get("functions", [])}
if "report-discovered" in host_functions:
    raise SystemExit("single-Item report-discovered delivery must be removed")
if "commit-discovery-batch" not in host_functions:
    raise SystemExit("Input must expose host-acknowledged batch acceptance")
commit = host_functions["commit-discovery-batch"]
if commit.get("arguments") != [{"name": "batch", "type": {"kind": "named", "name": "discovery-batch"}}] or commit.get("result") != {
    "kind": "result", "ok": None, "error": {"kind": "named", "name": "discovery-commit-error"},
}:
    raise SystemExit("discovery batch acceptance must return a typed acknowledgement error")
discover = discovery_functions.get("discover")
if discover is None or discover.get("arguments") != [
    {"name": "request", "type": {"kind": "named", "name": "discovery-request"}},
    {"name": "credentials", "type": {"kind": "list", "value": credential_binding}},
] or discover.get("result") != {
    "kind": "result", "ok": None, "error": {"kind": "named", "name": "plugin-error"},
}:
    raise SystemExit("discover must accept a resumable request and return no Item list")
discovery_request_fields = fields(input_plugin, "discovery-request")
if discovery_request_fields != {
    "input-id": {"kind": "scalar", "name": "string"},
    "intent": {"kind": "named", "name": "discovery-intent"},
    "options": {"kind": "list", "value": {"kind": "named", "name": "input-option"}},
    "continuation": {"kind": "option", "value": {"kind": "named", "name": "discovery-continuation"}},
    "refresh-state": {"kind": "option", "value": {"kind": "named", "name": "discovery-refresh-state"}},
    "maximum-items-per-batch": {"kind": "scalar", "name": "u32"},
    "maximum-expectation-changes-per-batch": {"kind": "scalar", "name": "u32"},
}:
    raise SystemExit("discovery requests must bind run context, separate opaque states, and a host batch maximum")
for state_name in ("discovery-continuation", "discovery-refresh-state"):
    state_fields = fields(input_host, state_name)
    if set(state_fields) != {"value"} or state_fields["value"] != {"kind": "scalar", "name": "string"}:
        raise SystemExit(f"{state_name} must be a distinct opaque string wrapper")
batch_fields = fields(input_host, "discovery-batch")
if batch_fields != {
    "items": {"kind": "list", "value": {"kind": "named", "name": "discovered-item"}},
    "expectations": {"kind": "list", "value": {"kind": "named", "name": "discovered-expectations"}},
    "progress": {"kind": "named", "name": "discovery-progress"},
}:
    raise SystemExit("discovery batches must combine bounded Items with exactly one progress transition")
progress_cases = input_host["variants"].get("discovery-progress", {}).get("values", [])
progress = {case["name"]: case["type"] for case in progress_cases}
if progress != {
    "more": {"kind": "named", "name": "discovery-continuation"},
    "finished": {"kind": "named", "name": "discovery-finish"},
}:
    raise SystemExit("discovery progress must separate continuation from terminal coverage")
finish_cases = {case["name"]: case["type"] for case in input_host["variants"].get("discovery-finish", {}).get("values", [])}
if finish_cases != {
    "exhaustive": {"kind": "option", "value": {"kind": "named", "name": "discovery-refresh-state"}},
    "partial": {"kind": "list", "value": {"kind": "named", "name": "deficiency"}},
    "indeterminate": {"kind": "named", "name": "outcome-diagnostic"},
}:
    raise SystemExit("terminal discovery must distinguish exhaustive, partial, and indeterminate coverage")
if any("discovered-item" in str(function.get("result")) for function in discovery_functions.values()):
    raise SystemExit("discover must not return Items alongside batch delivery")
discovery_document = Path(__file__).resolve().parents[1] / "protocol" / "input-discovery.md"
discovery_text = discovery_document.read_text(encoding="utf-8") if discovery_document.is_file() else ""
for semantic in (
    "host MUST enforce the active request's `maximum-items-per-batch`",
    "reject a batch exceeding that count",
    "commit outside the active `discover` run",
    "any commit after that run is terminal",
    "every terminal batch's successful acknowledgment is the durable commit point",
    "MUST return successful completion from `discover`",
    "without acknowledgment of a `finished(...)` batch is a protocol violation",
    "MUST NOT roll back or reopen the run",
    "partial and indeterminate outcomes leave it unchanged",
    "Only acknowledged `finished(exhaustive(...))` may replace or clear the completed refresh baseline",
):
    if semantic.casefold() not in discovery_text.casefold():
        raise SystemExit(f"normative Input discovery lifecycle is missing: {semantic}")
preservation_document = Path(__file__).resolve().parents[1] / "protocol" / "input-preservation.md"
preservation_text = preservation_document.read_text(encoding="utf-8") if preservation_document.is_file() else ""
for semantic in (
    "`Err(plugin-error)` reports execution failure",
    "`Ok(result)` means the plugin completed coherently",
    "`partial` MUST contain at least one deficiency",
    "settle the\noutcome and all diagnostics/evidence together against the sealed scope",
    "MUST NOT inspect evidence to decide retry policy",
    "Only `finished(exhaustive(...))` may replace or clear completed refresh state.",
    "plugin-error-detail.retryable` answers whether a failed invocation should be retried",
):
    if semantic.casefold() not in preservation_text.casefold():
        raise SystemExit(f"normative Input preservation semantics are missing: {semantic}")

acquisition_credentials = fields(input_plugin, "acquisition-options").get("credentials")
if acquisition_credentials != {"kind": "list", "value": credential_binding}:
    raise SystemExit("Input acquisition must use the same host-managed credential bindings as other phases")
if input_plugin["variants"].get("plugin-error", {}).get("values") is None:
    raise SystemExit("Input must retain typed lifecycle errors")
error_cases = {value["name"] for value in input_plugin["variants"]["plugin-error"]["values"]}
if "partial" in error_cases or "incomplete" in error_cases or "missing-resource" in error_cases:
    raise SystemExit("partial preservation must remain a successful outcome, not an execution error")
error_detail = fields(plugin_types, "plugin-error-detail")
if error_detail.get("retryable") != {"kind": "scalar", "name": "bool"}:
    raise SystemExit("plugin-error-detail.retryable must remain execution-failure retryability")
if not {"credential-denied", "credential-unavailable", "authentication"} <= error_cases:
    raise SystemExit("Input must preserve credential denial, unavailability, and authentication failure distinctions")

enrichment_contract = next(contract for contract in contracts if contract["file"] == "wit/enrichment.wit")
enrichment_plugin = enrichment_contract["interfaces"]["enrichment-plugin"]
enrichment_functions = {function["name"]: function for function in enrichment_plugin.get("functions", [])}
capabilities = enrichment_functions.get("capabilities")
if capabilities is None or capabilities.get("arguments") != [
    {"name": "context", "type": {"kind": "named", "name": "item-context"}},
] or capabilities.get("result") != {
    "kind": "list", "value": {"kind": "named", "name": "capability"}
}:
    raise SystemExit("Enrichment capabilities must remain credentialless context-only discovery returning a direct capability list")
if contains_named_type(capabilities["result"], "plugin-error") or any(
    argument["name"] in {"credentials", "configuration"} for argument in capabilities["arguments"]
):
    raise SystemExit("Enrichment capability discovery must not add credentials, configuration, or typed errors")
enrich = enrichment_functions.get("enrich")
if enrich is None or enrich.get("arguments") != [
    {"name": "context", "type": {"kind": "named", "name": "item-context"}},
    {"name": "capability-id", "type": {"kind": "scalar", "name": "string"}},
    {"name": "capability-revision", "type": {"kind": "scalar", "name": "string"}},
    {"name": "configuration", "type": {"kind": "list", "value": {"kind": "named", "name": "configuration-value"}}},
    {"name": "credentials", "type": {"kind": "list", "value": credential_binding}},
] or enrich.get("result") != {
    "kind": "result", "ok": {"kind": "named", "name": "enrichment-result"}, "error": {"kind": "named", "name": "plugin-error"},
}:
    raise SystemExit("Enrichment execution must retain ID/revision, selections, credentials, and typed execution outcomes")
enrichment_errors = {case["name"] for case in enrichment_plugin.get("variants", {}).get("plugin-error", {}).get("values", [])}
if enrichment_errors != {"unsupported", "not-found", "authentication", "rate-limited", "unavailable", "invalid-configuration", "invalid-data", "failed"}:
    raise SystemExit("Enrichment must retain its existing typed execution failures")

broadcast_contract = next(contract for contract in contracts if contract["file"] == "wit/broadcast.wit")
broadcast_plugin = broadcast_contract["interfaces"].get("broadcast-plugin", {})
if broadcast_plugin.get("uses", {}).get("credential-binding") != "io-host":
    raise SystemExit("Broadcast must reuse io-host.credential-binding")
for phase in ("publish", "operation"):
    require_credential_bindings(phase, broadcast_plugin)
require_no_embedded_credentials("Broadcast", broadcast_plugin.get("records", {}))
require_no_embedded_credentials("Broadcast host", broadcast_contract["interfaces"].get("broadcast-host", {}).get("records", {}))
if not {"authentication", "unavailable", "failed"} <= {
    value["name"] for value in broadcast_plugin.get("variants", {}).get("plugin-error", {}).get("values", [])
}:
    raise SystemExit("Broadcast must retain authentication and ordinary service failure outcomes")

helper = next((function for function in io_host.get("functions", []) if function["name"] == "start-helper"), None)
helper_credentials = next((argument for argument in helper["arguments"] if argument["name"] == "credentials"), None) if helper else None
if helper_credentials is None or helper_credentials["type"] != {"kind": "list", "value": credential_binding}:
    raise SystemExit("helpers must be able to consume the same credentials through host mediation")
helper_errors = {value["name"] for value in io_host["variants"].get("helper-error", {}).get("values", [])}
if not {"credential-denied", "credential-unavailable"} <= helper_errors:
    raise SystemExit("helper credential denial and unavailability must remain distinguishable")
helper_input = next((argument for argument in helper.get("arguments", []) if argument["name"] == "input"), None) if helper else None
if helper_input is None or helper_input["type"] != {"kind": "option", "value": {"kind": "named", "name": "byte-stream"}}:
    raise SystemExit("helpers must accept explicit streamed stdin through the canonical byte-stream")
if "input-failed" not in helper_errors:
    raise SystemExit("helper stdin read failures must have an explicit typed outcome")

byte_stream = next((resource for resource in io_host.get("resources", []) if resource["name"] == "byte-stream"), None)
if byte_stream is None:
    raise SystemExit("host-managed I/O must expose a bounded byte-stream resource")
stream_read = next((function for function in byte_stream["functions"] if function["name"] == "read"), None)
if stream_read is None or stream_read.get("arguments") != [] or stream_read.get("result") != {
    "kind": "result",
    "ok": {"kind": "option", "value": {"kind": "list", "value": {"kind": "scalar", "name": "u8"}}},
    "error": {"kind": "named", "name": "stream-error"},
}:
    raise SystemExit("byte-stream reads must return optional bounded chunks and typed stream errors")
open_staged = next((function for function in io_host.get("functions", []) if function["name"] == "open-staged-artifact"), None)
if open_staged is None or open_staged.get("result") != {
    "kind": "result", "ok": {"kind": "named", "name": "byte-stream"}, "error": {"kind": "named", "name": "stream-error"},
} or not any(argument["type"] == {"kind": "named", "name": "staged-artifact"} for argument in open_staged["arguments"]):
    raise SystemExit("completed staged artifacts must reopen through the canonical byte-stream")

writer = next((resource for resource in io_host.get("resources", []) if resource["name"] == "staged-writer"), None)
if writer is None:
    raise SystemExit("host-managed I/O must expose a staged output writer")
writer_functions = {function["name"]: function for function in writer["functions"]}
write = writer_functions.get("write")
finish = writer_functions.get("finish")
if write is None or write["arguments"] != [{"name": "bytes", "type": {"kind": "list", "value": {"kind": "scalar", "name": "u8"}}}]:
    raise SystemExit("staged output must accept explicit byte chunks")
if write.get("result") != {
    "kind": "result",
    "ok": None,
    "error": {"kind": "named", "name": "staging-error"},
}:
    raise SystemExit("staged chunk writes must report host staging errors")
if finish is None or finish.get("result") != {
    "kind": "result",
    "ok": {"kind": "named", "name": "staged-artifact"},
    "error": {"kind": "named", "name": "staging-error"},
}:
    raise SystemExit("only successful writer finalization may return a staged-artifact")
staging_area = next((resource for resource in io_host.get("resources", []) if resource["name"] == "staging-area"), None)
create = next((function for function in staging_area["functions"] if function["name"] == "create"), None) if staging_area else None
if create is None or create.get("result") != {
    "kind": "result",
    "ok": {"kind": "named", "name": "staged-writer"},
    "error": {"kind": "named", "name": "staging-error"},
}:
    raise SystemExit("the invocation staging area must explicitly create host-managed staged writers")
if create.get("arguments") != [
    {"name": "media-type", "type": {"kind": "option", "value": {"kind": "scalar", "name": "string"}}},
    {"name": "metadata", "type": {"kind": "list", "value": {"kind": "named", "name": "plugin-metadata"}}},
]:
    raise SystemExit("staged writers must be created with generic media type and metadata, without a path")
open_staging = next((function for function in io_host.get("functions", []) if function["name"] == "open-staging-area"), None)
if open_staging is None or open_staging.get("result") != {"kind": "named", "name": "staging-area"}:
    raise SystemExit("plugins must explicitly open their invocation-scoped staging area")

for filename, world_name in (("wit/input.wit", "input-world"), ("wit/enrichment.wit", "enrichment-world"), ("wit/broadcast.wit", "broadcast-world")):
    contract = next(item for item in contracts if item["file"] == filename)
    world = contract["worlds"].get(world_name, {})
    if "io-host" not in world.get("imports", []):
        raise SystemExit(f"{world_name} must import the shared host-managed I/O interface")

broadcast_contract = next(contract for contract in contracts if contract["file"] == "wit/broadcast.wit")
broadcast_host = broadcast_contract["interfaces"].get("broadcast-host", {})
open_broadcast_asset = next((function for function in broadcast_host.get("functions", []) if function["name"] == "open-asset"), None)
if open_broadcast_asset is None or broadcast_host.get("uses", {}).get("byte-stream") != "io-host" or open_broadcast_asset.get("result") != {
    "kind": "result", "ok": {"kind": "named", "name": "byte-stream"}, "error": {"kind": "named", "name": "stream-error"},
}:
    raise SystemExit("Broadcast must open preserved content as the canonical host-managed byte-stream")
if open_broadcast_asset.get("arguments") != [
    {"name": "reference", "type": {"kind": "scalar", "name": "string"}},
    {"name": "offset", "type": {"kind": "scalar", "name": "u64"}},
    {"name": "length", "type": {"kind": "option", "value": {"kind": "scalar", "name": "u64"}}},
]:
    raise SystemExit("Broadcast Asset reads must use opaque references and explicit bounded ranges")
path_names = {"filesystem-path", "host-path", "vault-path", "filesystem-location", "vault-location"}
for interface in (broadcast_host, http_host, io_host):
    for record in interface.get("records", {}).values():
        if path_names & {field["name"] for field in record["fields"]}:
            raise SystemExit("filesystem and Vault paths must not appear in content transport boundaries")
    for function in interface.get("functions", []):
        if path_names & {argument["name"] for argument in function["arguments"]}:
            raise SystemExit("filesystem and Vault paths must not appear in content transport boundaries")
if any(resource["name"] == "credential-access" for resource in broadcast_host.get("resources", [])):
    raise SystemExit("Broadcast must use mediated credentials rather than raw-secret access")

if fields(http_host, "http-response").get("body") != {"kind": "named", "name": "byte-stream"}:
    raise SystemExit("shared HTTP responses must expose bodies as bounded byte streams")
if fields(http_host, "http-request").get("body") != {"kind": "option", "value": {"kind": "named", "name": "byte-stream"}}:
    raise SystemExit("shared HTTP request bodies must be absent or streamed through the canonical byte-stream")
if http_host.get("uses", {}).get("byte-stream") != "io-host":
    raise SystemExit("shared HTTP request and response bodies must use the canonical host byte stream")
if "body-failed" not in {value["name"] for value in http_host.get("variants", {}).get("http-error", {}).get("values", [])}:
    raise SystemExit("HTTP request-body stream failures must have an explicit typed outcome")
for filename, world_name in (("wit/input.wit", "input-world"), ("wit/broadcast.wit", "broadcast-world")):
    contract = next(item for item in contracts if item["file"] == filename)
    world = contract["worlds"].get(world_name, {})
    if "http-host" not in world.get("imports", []):
        raise SystemExit(f"{world_name} must import the canonical HTTP capability")
    host_interface = contract["interfaces"]["input-host" if world_name == "input-world" else "broadcast-host"]
    if any(name in host_interface.get("records", {}) for name in ("http-request", "http-response", "http-header")):
        raise SystemExit(f"{world_name} must not redeclare shared HTTP value types")
if "http-host" not in worlds["enrichment-world"]["imports"]:
    raise SystemExit("Enrichment must use the canonical shared HTTP capability for authenticated remote services")
if "http-host" in worlds["collection-export-world"]["imports"]:
    raise SystemExit("Collection Export must not gain HTTP solely for symmetry")

# The same invocation progress contract applies to Input, Broadcast, and
# Enrichment. Collection Export intentionally has no progress lifecycle.
progress_fields = fields(progress_host, "progress")
if progress_fields != {
    "stage": {"kind": "scalar", "name": "string"},
    "fraction": {"kind": "option", "value": {"kind": "scalar", "name": "f64"}},
}:
    raise SystemExit("shared progress must use a stage and optional f64 fraction")
if progress_host.get("functions") != [{
    "name": "report-progress",
    "arguments": [{"name": "progress", "type": {"kind": "named", "name": "progress"}}],
    "result": None,
}]:
    raise SystemExit("progress reporting must use the canonical invocation progress value")
for world_name in ("input-world", "broadcast-world", "enrichment-world"):
    if "progress-host" not in worlds[world_name]["imports"]:
        raise SystemExit(f"{world_name} must import the shared progress capability")
if "progress-host" in worlds["collection-export-world"]["imports"]:
    raise SystemExit("Collection Export must not gain progress solely for symmetry")

# Collection Export is deliberately inline and bounded by host RPC message
# limits; large catalogue publication belongs to Broadcast's streaming path.
collection_export = interfaces["collection-export-plugin"]
collection_fields = fields(collection_export, "collection")
if collection_fields != {
    "title": {"kind": "option", "value": {"kind": "scalar", "name": "string"}},
    "entries": {"kind": "list", "value": {"kind": "named", "name": "collection-entry"}},
}:
    raise SystemExit("Collection Export collection must have only optional presentation title and inline entries")
entry_fields = fields(collection_export, "collection-entry")
if entry_fields != {
    "reference": {"kind": "scalar", "name": "string"},
    "title": {"kind": "option", "value": {"kind": "scalar", "name": "string"}},
}:
    raise SystemExit("Collection Export entries must use an opaque required reference and optional display title")
export_function = next(function for function in collection_export["functions"] if function["name"] == "export-collection")
if export_function["arguments"] != [
    {"name": "exporter", "type": {"kind": "scalar", "name": "string"}},
    {"name": "collection", "type": {"kind": "named", "name": "collection"}},
    {"name": "options", "type": {"kind": "list", "value": {"kind": "named", "name": "setting"}}},
]:
    raise SystemExit("Collection Export must select a plugin-defined exporter with caller-owned plugin settings")
artifact_fields = fields(collection_export, "exported-artifact")
if artifact_fields.get("contents") != {
    "kind": "list", "value": {"kind": "scalar", "name": "u8"}
}:
    raise SystemExit("Collection Export output must remain an inline byte list")
limit_error = next(
    (case for case in collection_export["variants"]["plugin-error"]["values"] if case["name"] == "limit-exceeded"),
    None,
)
if limit_error is None or limit_error.get("type") != {"kind": "named", "name": "plugin-error-detail"}:
    raise SystemExit("Collection Export must expose a typed host-enforced limit outcome")
collection_world_imports = set(worlds["collection-export-world"]["imports"])
if collection_world_imports != {"plugin-types", "logging-host"}:
    raise SystemExit("bounded Collection Export must not import streaming, progress, or remote-publication capabilities")

if logging_host.get("functions") != [{
    "name": "log",
    "arguments": [{"name": "message", "type": {"kind": "scalar", "name": "string"}}],
    "result": None,
}]:
    raise SystemExit("plugin diagnostic logging must use one canonical message callback")
for world_name in ("input-world", "broadcast-world", "enrichment-world", "collection-export-world"):
    if "logging-host" not in worlds[world_name]["imports"]:
        raise SystemExit(f"{world_name} must import shared invocation logging")
for interface_name in ("input-host", "broadcast-host", "enrichment-host"):
    if any(function["name"] == "log" for function in interfaces[interface_name].get("functions", [])):
        raise SystemExit(f"{interface_name} must not redeclare shared logging")

# Plugin outcome detail is shared; error variant taxonomies stay with each
# lifecycle and may evolve independently.
error_detail_fields = fields(plugin_types, "plugin-error-detail")
if error_detail_fields != {
    "message": {"kind": "scalar", "name": "string"},
    "retryable": {"kind": "scalar", "name": "bool"},
}:
    raise SystemExit("shared plugin error detail must preserve message and retryability")
for interface_name in ("input-plugin", "broadcast-plugin", "enrichment-plugin", "collection-export-plugin"):
    owner = interfaces[interface_name]
    cases = owner.get("variants", {}).get("plugin-error", {}).get("values", [])
    if not cases or any(case.get("type") != {"kind": "named", "name": "plugin-error-detail"} for case in cases):
        raise SystemExit(f"{interface_name} must use shared detail while owning its plugin-error cases")
    if "error" in owner.get("records", {}):
        raise SystemExit(f"{interface_name} must not duplicate the shared error detail record")
    owning_world = next(world for world, value in worlds.items() if interface_name in value["exports"])
    if "plugin-types" not in worlds[owning_world]["imports"]:
        raise SystemExit(f"{owning_world} must import the shared plugin value types")

helper = next((function for function in io_host.get("functions", []) if function["name"] == "start-helper"), None)
output_argument = next((argument for argument in helper.get("arguments", []) if argument["name"] == "output"), None) if helper else None
if output_argument is None or output_argument["type"] != {
    "kind": "option",
    "value": {"kind": "named", "name": "staged-writer"},
}:
    raise SystemExit("helper output must be an owned staged-writer transfer")
helper_spec = (repo_root / "protocol" / "helper-process.md").read_text(encoding="utf-8")
for phrase in (
    "complete encoded `next-event` response MUST fit the plugin-advertised receive-frame maximum",
    "no smaller hidden helper-output chunk ceiling applies",
    "first-terminal-condition-wins",
    "Counts MUST be monotonic",
    "MUST NOT appear as `output(stdout, ...)`",
    "`stdout-activity` MUST NOT appear",
    "writer is returned in the `exited` terminal payload",
    "it is discarded and not returned",
):
    if phrase not in helper_spec:
        raise SystemExit(f"helper process contract is missing: {phrase}")
helper_resource = next((resource for resource in io_host.get("resources", []) if resource["name"] == "helper-process"), None)
helper_methods = {function["name"]: function for function in helper_resource["functions"]} if helper_resource else {}
if set(helper_methods) != {"next-event", "cancel"}:
    raise SystemExit("helper process must expose event consumption and explicit cancellation")
if helper_methods["next-event"].get("result") != {"kind": "named", "name": "helper-poll-result"} or helper_methods["next-event"].get("arguments") != [{"name": "wait-ms", "type": {"kind": "scalar", "name": "u32"}}]:
    raise SystemExit("helper event consumption must terminate only after terminal event consumption")
start_output = next((argument for argument in helper.get("arguments", []) if argument["name"] == "output"), None) if helper else None
if start_output is None or start_output["type"] != {"kind": "option", "value": {"kind": "named", "name": "staged-writer"}}:
    raise SystemExit("start-helper must transfer an owned staged-writer, not retain a borrow")
if "run-helper" in (repo_root / "README.md").read_text(encoding="utf-8") or "borrow<staged-writer>" in (repo_root / "protocol/rpc-v1.md").read_text(encoding="utf-8"):
    raise SystemExit("current helper documentation retains stale method or borrowed-writer semantics")
exit_payload = next((value for value in io_host.get("variants", {}).get("helper-terminal", {}).get("values", []) if value["name"] == "exited"), {}).get("type")
if exit_payload != {"kind": "named", "name": "helper-exit"} or {field["name"] for field in io_host.get("records", {}).get("helper-exit", {}).get("fields", [])} != {"code", "output"}:
    raise SystemExit("normal helper exit must return the exit code and optional owned writer")
helper_events = {value["name"] for value in io_host.get("variants", {}).get("helper-event", {}).get("values", [])}
if helper_events != {"output", "stdout-activity", "terminal"}:
    raise SystemExit("helper event stream must include output, staged stdout activity, and terminal events")
if next(
    (value for value in io_host.get("variants", {}).get("helper-event", {}).get("values", []) if value["name"] == "stdout-activity"),
    {},
).get("type") != {"kind": "scalar", "name": "u64"}:
    raise SystemExit("staged stdout activity must expose a cumulative byte count")
if {value["name"] for value in io_host.get("variants", {}).get("helper-terminal", {}).get("values", [])} != {"exited", "cancelled", "timed-out", "failed"}:
    raise SystemExit("helper terminal outcomes must distinguish exit, cancellation, timeout, and host failure")
if set(io_host.get("enums", {}).get("helper-output-stream", {}).get("values", [])) != {"stdout", "stderr"}:
    raise SystemExit("helper output events must distinguish stdout and stderr")
for filename in ("wit/io.wit", "wit/input.wit", "wit/enrichment.wit", "wit/broadcast.wit"):
    contract = next(item for item in contracts if item["file"] == filename)
    for interface in contract["interfaces"].values():
        for resource in interface.get("resources", []):
            if resource["name"] == "staging-area" and any(
                argument["name"] in {"path", "relative-path", "filesystem-path", "host-path"}
                for function in resource.get("functions", [])
                for argument in function.get("arguments", [])
            ):
                raise SystemExit("host filesystem paths must not appear in staging operations")

item_fields = fields(input_host, "discovered-item")
if not {"id", "reference"} <= item_fields.keys():
    raise SystemExit("discovered-item must retain its stable identity and opaque reference")
source_type = {"kind": "named", "name": "source"}
if fields(input_host, "source") != {
    "reference": {"kind": "option", "value": {"kind": "scalar", "name": "string"}},
    "values": {"kind": "list", "value": {"kind": "named", "name": "source-value"}},
}:
    raise SystemExit("Input source must contain only an optional opaque reference and plugin-defined values")
if source_value_fields != {
    "key": {"kind": "scalar", "name": "string"},
    "value": {"kind": "named", "name": "option-value"},
}:
    raise SystemExit("source-value must retain plugin-defined typed key/value configuration")
if item_fields.get("source") != {"kind": "option", "value": source_type} or "delegation" in item_fields:
    raise SystemExit("discovered-item must carry an optional canonical source, not a delegation")
for type_name in ("discovered-item", "source", "option-value"):
    if input_plugin["uses"].get(type_name) != "input-host":
        raise SystemExit(f"input-plugin must reuse input-host's canonical {type_name} type")
for interface in (input_host, input_plugin):
    if "input-delegation" in interface["records"] or any(
        function["name"] == "resolve-delegation" for function in interface["functions"]
    ):
        raise SystemExit("the obsolete delegation type and resolution lifecycle must be removed")
if "source" in input_plugin["records"] or "source-value" in input_plugin["records"]:
    raise SystemExit("Input source identity must remain canonical at the discovery boundary")
probe = discovery_functions.get("can-resolve")
source_argument = {"name": "source", "type": source_type}
if probe is None or probe.get("arguments") != [source_argument] or probe.get("result") != {"kind": "scalar", "name": "bool"}:
    raise SystemExit("can-resolve must be a credentialless boolean probe of the canonical source")
resolver = discovery_functions.get("resolve")
if resolver is None or resolver.get("arguments") != [
    source_argument,
    {"name": "credentials", "type": {"kind": "list", "value": credential_binding}},
] or resolver.get("result") != {
    "kind": "result",
    "ok": {"kind": "named", "name": "resolved-input"},
    "error": {"kind": "named", "name": "plugin-error"},
}:
    raise SystemExit("resolve must use the same canonical source and normal Input resolution/error types")
routing_document = repo_root / "protocol" / "input-routing.md"
routing_text = routing_document.read_text(encoding="utf-8")
routing_rules = (
    "It MUST be cheap, deterministic for the same source and immutable plugin configuration/package, and independent of mutable process-local state.",
    "It MUST NOT resolve the source, mutate host/plugin state, perform network discovery or other expensive discovery, require/access credentials, create resources, stage data, call helpers, or perform acquisition.",
    "It MUST NOT call imported host capabilities.",
    "Core MUST NOT run normal resolution as a capability probe.",
    "Core MUST NOT use it to probe/fall through to another Input.",
    "Core MUST pass the same canonical source value unchanged",
    "Core MUST NOT interpret plugin-defined source values or convert references into plugin-specific configuration.",
    "An upstream Input MUST NOT identify a target plugin",
    "The receiving Input MUST NOT require source provenance or a separate delegated-source path.",
    "Core MUST preserve the discovering relationship even if routing fails or the downstream Input already exists.",
    "Provenance MUST remain Core-owned and MUST NOT be injected into B's source or resolution request.",
    "Cycle/repeat detection and hop limits remain Core policy using package/component/Item provenance",
    "RSS discovers an HTTP URL",
    "RSS discovers a YouTube URL",
    "RSS discovers a magnet URI / BitTorrent reference",
    "OPDS discovers an HTTP publication",
    "Generic feed discovers an unknown source",
    "User directly adds the same YouTube URL",
)
if any(rule not in routing_text for rule in routing_rules):
    raise SystemExit("Input routing semantics must preserve cheap capability probing, one source lifecycle, and Core provenance")
if fields(input_host, "discovery-batch").get("items") != {
    "kind": "list", "value": {"kind": "named", "name": "discovered-item"}
}:
    raise SystemExit("Input discovery batches must preserve the canonical discovered-item handoff boundary")

for interface in (input_host, input_plugin):
    symbols = set(interface["records"]) | set(interface["variants"]) | set(interface["enums"])
    for record in interface["records"].values():
        symbols.update(field["name"] for field in record["fields"])
    for enum in interface["enums"].values():
        symbols.update(enum["values"])
    for variant in interface["variants"].values():
        symbols.update(value["name"] for value in variant["values"])
    for function in interface["functions"]:
        symbols.add(function["name"])
        symbols.update(argument["name"] for argument in function["arguments"])
    symbols = {symbol.lower() for symbol in symbols}
    forbidden = {
        "video", "audio", "media-kind", "artifact-role", "role", "requested-roles",
        "unavailable-artifact", "primary", "captions", "caption", "subtitles", "subtitle",
        "artwork", "artwork-reference", "thumbnail", "duration", "duration-seconds",
        "creator", "title", "description", "published-at", "kind", "upstream-state",
    } & symbols
    if forbidden:
        raise SystemExit(f"domain-specific Input concepts returned to the universal contract: {sorted(forbidden)!r}")

enrichment_contract = next(
    (contract for contract in contracts if contract["file"] == "wit/enrichment.wit"),
    None,
)
if enrichment_contract is None:
    raise SystemExit("the canonical Enrichment contract is missing")
enrichment_host = enrichment_contract["interfaces"].get("enrichment-host", {})
enrichment_plugin = enrichment_contract["interfaces"].get("enrichment-plugin", {})
enrichment_world = enrichment_contract["worlds"].get("enrichment-world", {})
if set(enrichment_world.get("imports", [])) != {"io-host", "enrichment-host", "http-host", "progress-host", "plugin-types", "logging-host"} or enrichment_world.get("exports") != ["enrichment-plugin"]:
    raise SystemExit("enrichment-world must import only its own host and the applicable shared interfaces")
if enrichment_plugin.get("uses", {}).get("credential-binding") != "io-host":
    raise SystemExit("Enrichment must reuse io-host.credential-binding")
require_no_embedded_credentials("Enrichment", enrichment_plugin.get("records", {}))
require_no_embedded_credentials("Enrichment context", enrichment_host.get("records", {}))
if any(resource["name"] == "credential-access" for resource in enrichment_host.get("resources", [])):
    raise SystemExit("Enrichment must use mediated credentials rather than raw-secret access")


def require_fields(interface: dict, record_name: str, expected: set[str]) -> dict[str, dict]:
    if record_name not in interface.get("records", {}):
        raise SystemExit(f"Enrichment record missing: {record_name}")
    record_fields = fields(interface, record_name)
    if not expected <= record_fields.keys():
        raise SystemExit(f"Enrichment {record_name} must include {sorted(expected)!r}")
    return record_fields


asset_fields = require_fields(io_host, "preserved-asset", {"id", "reference", "media-type", "size-bytes", "metadata"})
if enrichment_host["uses"].get("preserved-asset") != "io-host":
    raise SystemExit("Enrichment host context must reuse the canonical io-host.preserved-asset descriptor")
if "asset" in enrichment_host.get("records", {}):
    raise SystemExit("Enrichment must not restore its duplicate preserved Asset descriptor")
if enrichment_host["uses"].get("plugin-metadata") != "io-host":
    raise SystemExit("Preserved Asset metadata must use canonical io-host.plugin-metadata facets")
if "assets" not in fields(enrichment_host, "item-context"):
    raise SystemExit("Enrichment context must include the Item's Assets")
context_fields = fields(enrichment_host, "item-context")
if not {"item-id", "assets", "metadata"} <= context_fields.keys():
    raise SystemExit("Enrichment context must expose generic Item identity, Assets, and metadata")
if context_fields["assets"] != {"kind": "list", "value": {"kind": "named", "name": "preserved-asset"}}:
    raise SystemExit("Enrichment context Assets must use io-host.preserved-asset")
if enrichment_host["uses"].get("plugin-metadata") != "io-host" or enrichment_plugin["uses"].get("plugin-metadata") != "io-host":
    raise SystemExit("Enrichment metadata facets must reuse the canonical io-host type")
open_asset = next((function for function in enrichment_host.get("functions", []) if function["name"] == "open-asset"), None)
if open_asset is None or not contains_named_type(open_asset.get("result"), "byte-stream") or enrichment_host["uses"].get("byte-stream") != "io-host":
    raise SystemExit("Enrichment must open bounded streams over existing Asset bytes")
if open_asset.get("arguments") != [
    {"name": "reference", "type": {"kind": "scalar", "name": "string"}},
    {"name": "offset", "type": {"kind": "scalar", "name": "u64"}},
    {"name": "length", "type": {"kind": "option", "value": {"kind": "scalar", "name": "u64"}}},
]:
    raise SystemExit("Enrichment Asset streams must support explicit partial reads by byte range")
if not any(function["name"] == "open-staging-area" for function in io_host.get("functions", [])):
    raise SystemExit("Enrichment must use the shared host-managed staging boundary")

capability_fields = require_fields(enrichment_plugin, "capability", {"id", "revision"})
if (
    capability_fields["id"] != {"kind": "scalar", "name": "string"}
    or capability_fields["revision"] != {"kind": "scalar", "name": "string"}
):
    raise SystemExit("Enrichment capability identity and revision must remain opaque strings")
if capability_fields.get("options") != {
    "kind": "list",
    "value": {"kind": "named", "name": "configuration-option"},
}:
    raise SystemExit("Enrichment capabilities must describe accepted generic configuration options")
option_fields = require_fields(enrichment_plugin, "configuration-option", {"key", "label", "required", "choices"})
if option_fields["choices"] != {
    "kind": "list",
    "value": {"kind": "named", "name": "configuration-choice"},
}:
    raise SystemExit("Enrichment options must describe accepted choices")
choice_fields = require_fields(enrichment_plugin, "configuration-choice", {"value", "label"})
selection_fields = require_fields(enrichment_plugin, "configuration-value", {"key", "value"})
if any(
    field_type != {"kind": "scalar", "name": "string"}
    for field_type in (
        option_fields["key"], option_fields["label"], choice_fields["value"],
        choice_fields["label"], selection_fields["key"], selection_fields["value"],
    )
):
    raise SystemExit("Enrichment configuration keys, labels, and values must be generic strings")
if option_fields["required"] != {"kind": "scalar", "name": "bool"}:
    raise SystemExit("Enrichment options must express whether a selection is required")
if not any(function["name"] == "capabilities" for function in enrichment_plugin.get("functions", [])):
    raise SystemExit("Enrichment must let a plugin declare applicable capabilities for Item/Asset context")
enrich_function = next(
    (function for function in enrichment_plugin.get("functions", []) if function["name"] == "enrich"),
    None,
)
if enrich_function is None or not contains_named_type(enrich_function.get("result"), "enrichment-result"):
    raise SystemExit("Enrichment must run a declared capability and return an enrichment-result")
enrich_arguments = {argument["name"]: argument["type"] for argument in enrich_function.get("arguments", [])}
if enrich_arguments.get("capability-id") != {"kind": "scalar", "name": "string"} or enrich_arguments.get(
    "capability-revision"
) != {"kind": "scalar", "name": "string"}:
    raise SystemExit("Enrichment invocation must receive stable capability identity and revision, not its discovery descriptor")
if "capability" in enrich_arguments:
    raise SystemExit("Enrichment invocation must not receive the discovery-only capability descriptor")
if enrich_arguments.get("configuration") != {
    "kind": "list",
    "value": {"kind": "named", "name": "configuration-value"},
}:
    raise SystemExit("Enrichment invocation must receive caller configuration explicitly")
if enrich_arguments.get("credentials") != {"kind": "list", "value": credential_binding}:
    raise SystemExit("Enrichment execution must receive explicit host-granted credential bindings")
result_fields = require_fields(enrichment_plugin, "enrichment-result", {"metadata", "assets"})
derived_fields = require_fields(
    enrichment_plugin,
    "derived-asset",
    {"artifact", "derived-from", "activity", "activity-version"},
)
if not contains_named_type(result_fields["metadata"], "plugin-metadata"):
    raise SystemExit("Enrichment results must support plugin-owned metadata facets")
if not contains_named_type(result_fields["assets"], "derived-asset"):
    raise SystemExit("Enrichment results must support durable derived Assets")
if enrichment_plugin["uses"].get("staged-artifact") != "io-host":
    raise SystemExit("Enrichment results must return the shared canonical staged-artifact descriptor")
if not contains_named_type(derived_fields["artifact"], "staged-artifact"):
    raise SystemExit("Enrichment derived Assets must reference the completed generic staged artifact")
if not any(
    function["name"] == "enrich" and contains_named_type(function.get("result"), "plugin-error")
    for function in enrichment_plugin.get("functions", [])
):
    raise SystemExit("Enrichment execution must return typed plugin errors")
plugin_errors = enrichment_plugin.get("variants", {}).get("plugin-error", {}).get("values", [])
if not any(case.get("name") == "invalid-configuration" for case in plugin_errors):
    raise SystemExit("Enrichment must report invalid caller selections explicitly")
if not {"authentication", "unavailable", "failed"} <= {case["name"] for case in plugin_errors}:
    raise SystemExit("Enrichment must retain authentication and ordinary service failure outcomes")

# Keep the universal Enrichment symbols domain-neutral. Examples belong in
# architecture and issue documentation, not in the canonical wire contract.
enrichment_symbols = set(enrichment_host.get("records", {})) | set(enrichment_plugin.get("records", {}))
enrichment_symbols |= set(enrichment_host.get("variants", {})) | set(enrichment_plugin.get("variants", {}))
for interface in (enrichment_host, enrichment_plugin):
    for record in interface.get("records", {}).values():
        enrichment_symbols.update(field["name"] for field in record["fields"])
    for function in interface.get("functions", []):
        enrichment_symbols.add(function["name"])
        enrichment_symbols.update(argument["name"] for argument in function["arguments"])
enrichment_symbols = {symbol.lower() for symbol in enrichment_symbols}
enrichment_specific = {
    "transcription", "transcript", "ocr", "translation", "subtitle", "subtitles",
    "chapter", "chapters", "artwork", "cover-art", "identification",
}
if enrichment_specific & enrichment_symbols:
    raise SystemExit(
        f"domain-specific Enrichment concepts returned to the universal contract: {sorted(enrichment_specific & enrichment_symbols)!r}"
    )
