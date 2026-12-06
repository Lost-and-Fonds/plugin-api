# Input acquisition and durable custody

This document is normative for `stashd:plugin@0.20.0`. It uses the existing
[RPC v1](rpc-v1.md) call model and [staged writer](staging.md). It does not
specify a scheduler, storage backend, archive layout, or database.

## Identity and authority

Core binds `acquire` to one canonical Item, authorised producer namespace,
source selection, logical acquisition and capture scope. The invocation
determines that binding; no callback can select another Item, namespace or
scope. A producer namespace is a durable Core-controlled binding to the
producer's key conventions and applicable upstream identity domain. It does
not change with an Input configuration or package build that preserves those
semantics. Where upstream identity or representation differs by service
instance or account, the binding MUST distinguish those domains. Sharing an
Asset identity does not grant access to another source's acquisition state or
bytes. Only an explicitly authorised mapping may reconcile keys across
namespaces or key conventions.

An `asset-key` names a versionable representation relative to that Item and
namespace. A `component-key` within an Asset names one independently
checkpointable constituent file. Keys MUST retain their meanings across
captures, Attempts and compatible upgrades. Filenames in the source, delivery
URLs, digests, list offsets and Attempt IDs are not substitutes for semantic
identity. A changed representation can be a new version of the same Asset;
different representations MUST NOT share a key. Core assigns the durable
`asset-id`. Key strings are case-sensitive and compared exactly: each has
1–255 ASCII bytes, consisting of slash-separated segments of one or more
letters, digits, `.`, `_` or `-`, with no `.` or `..` segment. Keys do not
grant access to a path. The host MUST preserve their distinctness through any
storage encoding, or reject an unsupported mapping before acceptance.

A capture scope belongs to one logical acquisition. Its source observation
and intended selection determine the meaning of its expectations. The
idempotency slot is `(capture scope, Asset, component)`. Different capture
scopes can produce different versions of the same Asset. A fresh invocation,
reservation or RPC ID does not change the slot.

## Progressive expectations

`declare-asset` supplies a key and an `expected-size`:

- `exact(N)` commits to the total preserved component bytes for the declared
  representation if it is completely obtained. Zero is valid.
- `estimated(N)` is a defensible forecast, not a fixity claim, capacity
  allowance or completeness check.
- `unknown(diagnostic)` explains why a defensible forecast is unavailable.
  It does not imply zero bytes or grant additional capacity.

`declare-component` supplies the existing Asset key, a component key and an
optional exact byte count. `revise-size` changes a forecast or refines unknown
while the Asset set is open. An exact claim cannot be changed within the same
scope; a changed exact claim requires a new observation and scope. A second
identical declaration is harmless; an incompatible declaration at the same
key conflicts. Components MUST be declared before reservation. A write
exceeding a component's exact count MUST fail; a finished size mismatch
prevents checkpoint acceptance. An Asset's exact total is checked for
completeness, so an aggregate mismatch does not discard its already accepted
components.

`seal-asset` closes that Asset's constituent set; `seal-scope` closes the
Item-relative Asset set and requires every declared Asset set to be sealed.
An empty set can be deliberately sealed complete. An identical observation
of an already recorded declaration or seal does not change it. Any other
attempt to modify a sealed set is refused. `complete` on a seal asserts enumeration within
the intended boundary, `partial` identifies known gaps, and `indeterminate`
reports uncertainty. None of these seals assert custody. A known component
can be acquired after its set is sealed. Omitting an earlier key does not
withdraw it. Every `partial` has at least one [deficiency](input-preservation.md).

An `update-expectations` call applies all changes in list order or none. It
requires the current `base-revision` and at most the advertised positive
`maximum-changes-per-update`. A non-null `capture-basis` sets a previously
absent basis or must match the existing one exactly. A basis is opaque,
nonempty, bounded, credential-free source evidence or an opaque reference to
it. The producer MUST NOT reuse it for an incompatible source observation.
A null leaves the basis unchanged. A valid update must include a change, a
basis or a continuation transition other than `keep`. Each accepted update
advances the scope revision, including a continuation-only update. An exact
replay of an earlier accepted update returns its original position without
reapplying it; an incompatible update at a stale revision returns `conflict`.
After conflict, read the current position before constructing a new update.
Revision values never wrap.

Discovery may supply expectation changes for a source Item and basis through
the existing batch callback (see [Discovery](input-discovery.md)). Core maps
them to the same Item-relative expectation model, preserving the order and
evidence of committed observations and deduplicating replay. While the
Discovery contribution for the bound Item and basis is open, the host MUST
refuse an acquisition-side `seal-asset` or `seal-scope` that would newly close
a set (`conflict`). This does not refuse an identical observation of an
existing seal. For example, Discovery can declare an Asset and its first
component, let acquisition checkpoint that component, and then declare another
component. An acquisition-side Asset seal between those declarations MUST
conflict. The host considers that contribution finished only when it has
imported through the Item-relative seal or through the terminal Discovery
batch. Apply a Discovery seal against the combined
expectations, including additions already made by acquisition. Input-wide
terminal coverage does not by itself close any Item-relative scope. An
acquisition need not wait for Input-wide enumeration to end before accepting
components. An incompatible observation cannot silently modify the scope.

## Start, reconcile and Resume

The request position is a durable launch snapshot. `new` starts an independent
acquisition (including Re-acquire); `retry-missing` starts an independent
follow-up scoped to known component gaps of an earlier acquisition. Core
preloads those declarations and the earlier acquisition's saved non-null
basis before launching `retry-missing`, and MUST NOT accept unrelated
components in that scope. Neither intent inherits custody credit implicitly.
`resume`
continues the same acquisition under a new execution. Core MUST recover
accepted state before issuing that request,
including a saved non-null basis. A lost acknowledgement means the outcome
is unknown to the sender, not that it failed. Core determines the answer from
durable state.

`acquisition-state` returns bounded pages of expectations and durable
receipts from the bound scope. A null cursor starts a snapshot. The host
supplies an opaque invocation-scoped `next` cursor for more entries; null
means EOF for that snapshot. A non-null cursor belongs to its snapshot and
cannot be used in another invocation or scope. Pages MUST NOT mix versions
of a snapshot, omit entries silently, or return an empty nonterminal page.
The position is the same across its pages. A positive `maximum` is bounded
by `maximum-entries-per-page`, also positive. The frame size applies
independently: a page may contain fewer entries, and an indivisible reply
that cannot fit is rejected without sending an oversized frame. A host may
invalidate a paged snapshot with `conflict`, in which case start again at
null. This query grants no preserved byte access and creates no retention
or write right.

For both `resume` and `retry-missing`, the producer MUST use
`confirm-resume` to compare the saved basis with the currently observed
source. `compatible(diagnostic)` attests that the selected work can continue
coherently against that basis, including any custody that would be counted.
`changed(diagnostic)` and `unverifiable(diagnostic)` reject the match. Core
verifies the exact saved basis and active grant for the invocation's scope;
it does not interpret provider evidence. `confirm-resume` is invalid for
`new`. Echoing the basis in `update-expectations` does not affirm it.

Before affirmation, the plugin may query `acquisition-state` (including
receipts), use independently authorised invocation capabilities to inspect
the source or stage temporary bytes, and fail or release its resources.
Core MUST refuse acquisition mutations with `resume-required`, including
expectation or continuation updates, reservation, reservation extensions
and writer creation, checkpoints, and successful settlement. No
reservation handle is issued before affirmation. Compatibility is checked
before looking up a reservation; a refusal discloses no resource state
and does not advance the revision or affect custody. Once authorised,
an invalid handle remains a protocol failure. Core MUST NOT use existing
receipts as coverage of the current observation without compatibility.

Core records the decision durably against the active invocation and scope
before replying; it does not change the expectation revision or
continuation. With the same active grant, an exact retry returns the same
result; a different confirmation after a durable decision, or any incorrect
basis, returns `conflict` without changing the decision. `changed` and
`unverifiable` return `source-incompatible` with the diagnostic retained in
the decision. Subsequent acquisition mutations in that invocation return
`source-incompatible`. Rejection does not withdraw older receipts or
authorise new coverage, and does not rebind the scope to a different basis.

If the process dies, Core recovers the saved basis and any accepted work.
Before a durable decision the old invocation granted no mutation authority;
after a durable decision a lost reply does not undo the decision or any
checkpoint that already won. A replacement execution of a scope with a saved
basis uses `resume` (including an interrupted Retry Missing scope) and MUST
affirm again against its current source observation. A confirmation does not
carry over to that execution. A producer unable to continue may fail the
invocation; a distinct Re-acquire may establish a different basis. A new
capture without a saved basis is valid but is not eligible for Resume.
Credential material and temporary resource identities MUST NOT be included
in a basis or continuation.

## Reserve, write and checkpoint

For a declared component, `reserve` returns its existing `already-accepted`
receipt, or an owned `acquisition-reservation` and initial `authorised-bytes`.
Core authorises at most one live reservation per slot. A repeat while one is
open returns `busy`; the plugin does not get a second owned handle. The
allowance is a budget for bytes written through that reservation, not an
expected size. The host enforces budgets independently of estimates and
accounts for in-flight and retained storage. `extend` requests a positive
increment and returns the new cumulative allowance or refuses it without
changing the allowance or poisoning an open writer. No wrap or automatic
grant is permitted. `capacity` is a refusal, not permission to write.

`open-writer` creates at most one writer per reservation, using the existing
`staged-writer` semantics and the supplied media type and metadata. A repeat
returns `busy`. Regular
staging can still be used for temporary work, but only a reservation's own
finished artifact may be checkpointed through it. Transferring the writer
to a helper does not change that binding or the allowance. Writes must fit
the remaining allowance and existing frame limits, even through a helper.
A failed write still poisons the writer. Drop a failed reservation and
reserve again if the component has not been accepted. Dropping a reservation
prevents further writes or checkpoints through it and releases unused
capacity. A writer resource still owned by the plugin must be dropped by
its owner or released at invocation teardown. Its existing exact staged
descriptor can still be read under the invocation's staging rules, but
cannot be checkpointed after its reservation is no longer live.

`checkpoint` validates current authority and reservation, resolves the
artifact within the invocation, compares the entire canonical descriptor,
and checks the actual retained bytes and exact component length if any.
An invented, altered, other-invocation or other-reservation staged descriptor
is a protocol violation. One artifact can satisfy only its bound slot.

Before replying `ok`, the host MUST secure immutable, verified bytes and
durably record their acceptance, fixity, provenance, slot, and any dependent
continuation as one recoverable decision. `sha512` is Core-computed over the
accepted bytes, encoded as 128 lower-case hexadecimal digits; `size-bytes`
is Core-observed. The nonempty opaque receipt and Asset IDs grant no access
to bytes or storage addresses. Custody transfers when the decision is
durable, not when the reply arrives. An ACK means both bytes and the decision
survive invocation failure and abrupt host restart with the qualified
storage intact. A host unable to establish that guarantee MUST refuse
before issuing an ACK; process-crash-only safety is insufficient. Archive
publication and remote replication are not prerequisites for the checkpoint.

While an invocation and reservation remain active, an exact replay uses the
same canonical artifact and continuation instruction, and returns the
original receipt without reapplying progress. A different claim for an
already accepted slot conflicts; it never overwrites it. Another invocation
reconciles through `acquisition-state` or `reserve`, after compatibility
confirmation for Resume before it can count previous receipts as coverage.
It cannot replay an old handle or artifact descriptor. The host MUST retain
the receipt and enough evidence for exact reconciliation throughout permitted
retries, including when the bytes are represented by verified archival pins.

## Continuation and control ordering

`keep` leaves saved continuation unchanged, `set` records a nonempty bounded
opaque restart point, and `clear` removes it. Only an accepted expectation
update or checkpoint may advance continuation during acquisition. A producer
MUST NOT advance it past work unless that work is already durably accounted
for or is accounted for by the same decision. The host stores it unchanged.
Checkpoints do not change the expectation revision. A replay never regresses
the current position.

Activation, revocation, cancellation, accepting bytes and terminal settlement
have one authoritative ordering for a scope. Every new mutation must still
have authority at that boundary. If acceptance wins cancellation or takeover,
its durable receipt survives; if revocation wins, the old invocation cannot
accept, advance continuation or settle. Losing transport or cleanup does not
roll back an earlier accepted decision. If an acceptance outcome is uncertain
the host MUST reconcile it before claiming a definite refusal or repeating
the effect; it may fail the channel so a replacement can reconcile.

### Refusals

| Result | Meaning |
|---|---|
| `stale-authority`, `cancelled` | The invocation is no longer authorised to mutate; the host may end it instead of replying. |
| `conflict` | Incompatible claim, revision or snapshot, or a valid artifact with a conflicting exact length. Nothing new was accepted by the refused call. |
| `closed` | A valid operation would change a sealed set or settled acquisition. |
| `limit-exceeded` | A declared count, value or response bound prevents the operation. Oversized incoming RPC frames remain transport failures. |
| `capacity`, `busy` | Storage/admission allowance unavailable, or the reservation/writer has already been issued. |
| `not-declared` | The requested slot does not exist in the authorised scope. |
| `resume-required`, `source-incompatible` | Safe reuse must first be confirmed, or cannot be confirmed for this invocation. |
| `failed(diagnostic)` | A definite operational failure without new acceptance. |

Malformed values, forbidden callbacks and invalid handles or staging
authority are protocol failures. Check active grant and lifecycle before
looking up protected values. Authorization failures must not reveal whether
another scope, reservation or receipt exists. The host applies explicit
limits to resources, metadata, tokens, records and outstanding work; it does
not introduce a smaller hidden RPC chunk-size limit.

## Terminal settlement

A successful `acquire` response carries only `scope-revision` and `outcome`.
Core MUST validate and durably settle it against the exact sealed scope
revision and the accepted component set. There is no second artifact adoption
path and no extra terminal RPC handshake. A component still in staging
cannot count toward coverage. The coherent outcomes are:

- `complete`: every declared Asset set and the scope are sealed complete,
  every expected component is accepted, and all exact size claims match.
- `partial(deficiencies)`: there is at least one known gap or discrepancy,
  with a nonempty deficiency list. Known gaps MUST NOT be hidden by scope
  uncertainty.
- `indeterminate(diagnostic)`: there is no substantiated completeness claim
  and no known gap sufficient for `partial`.

An invalid, cancelled, interrupted or error invocation leaves no new terminal
settlement. It can leave every known component accepted. An open scope with
all known components accepted is still open. A durable settlement remains
authoritative if its notification is lost; replay cannot reopen it. On
settlement the saved continuation is no longer usable. An interrupted
acquisition can be snapshotted for preservation without closing its
expectations. Later captures or continuations add history, never rewrite
the partial or interrupted snapshot. Attempt outcome, material coverage,
terminal settlement and preservation publication are distinct facts.

For a single file: declare one Asset and one component, reserve, stream through
the writer, finish and checkpoint, seal both sets and return the outcome and
revision. For a compound Asset, repeat that loop as constituents are found.
An authorised Resume can skip accepted components and settle without fetching
their bytes again. See the [conformance vectors](input-acquisition-vectors.json).

The vectors include standalone RPC v1 parameter/result examples and ordered
decision traces. In a trace, `finish` supplies any final fixture bytes and
finishes staging, `seal` closes the fixture's one Asset and enclosing scope,
and the `-lost` actions suppress delivery after a successful decision.
Attempt and namespace labels are test setup, not callback parameters. These
fixtures exercise protocol decisions; they do not qualify host storage.
