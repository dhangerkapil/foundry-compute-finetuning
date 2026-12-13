# Evidence storage and customer packaging

Completed Lab 0, Lab 1 and Lab 2 raw captures are stored as `.json.gz`.
[The compression manifest](compression.json) records each logical path,
stored path, stored-byte SHA-256 and decompressed-content SHA-256.
The readers accept both explicit gzip paths and historical `.json` paths.

Twenty raw files occupied 166,335,183 bytes before packaging. Their current
gzip files occupy 12,545,019 bytes. Historical raw files from the previous
scorer identity are also retained, using 11,911,091 bytes. Original manifests
and audit documents have separate small archives.

The pattern evaluator binds its complete source. Adding storage readers and
writers changed that identity. Offline rescoring verified every response,
prediction, metric, cost and other value against the baseline; only the
recorded scorer identity changed. The original raw bytes and their old hashes
remain in `originals/`. A later writer correction also verified that the
scoring and comparison function syntax trees were unchanged. The manifest
records both operations.

Historical audit checks resolve an old hash only through an exact logical-path
and original-hash entry in this manifest. The archive must remain within this
folder and pass its content and stored-byte checks. Current payload hashes
are never silently treated as historical hashes.

New gzip files use level 9, time zero and no filename header. Recompression
tests confirm their stored bytes. Compression does not change model outputs,
gold labels, metrics or confidence intervals.

Customer export instructions are in the [root README](../../README.md#produce-a-customer-copy).
The export packs data, evidence and program files into a lossless archive.
Create a clean venv and install the pinned restore dependency first, as the
root README shows. Then restore the archive before installing the full workshop
requirements, opening figures or running notebooks.
The delivery-size gate is strictly
below 40,000,000 bytes; the expanded workspace and Python environment are larger.

The current implementation is a packaging milestone. Final delivery waits
until all experiment rounds are stable and a complete clean-copy validation
passes. An over-budget or failed diagnostic snapshot is not an accepted delivery.

The [v4 validation receipt](validation-v4.json) retains a failed checkpoint.
All 13 notebook executions passed, both clean Python runtimes restored the
archive, and all 1,855 protected files stayed unchanged. Three fixture-dependent tests,
two missing producer-file links and one documented privacy-redaction hash
difference prevented acceptance. Its repairs require a new complete validation.

The [pinned v5 export](validation-v5.json) failed at 46,403,970 bytes after
new round-3 and MAI data was included. No clean-runtime, notebook or evidence
rebuild checks started for that snapshot. A lossless compression change and
a new complete validation are required; the failed result is retained.

The [v6 measurement](validation-v6.json) increased the dictionary from
256 MiB to 512 MiB. It still failed at 46,235,342 bytes, saving only 168,628
bytes. That change was not retained as the default. All original content
remains required, and the size gate has not changed.

The next candidate applies a staged archive boundary. It first moves notebooks
and generated reports into the archive, then guides only if needed. A readable
contents index keeps every archived path, title, size and SHA-256 available
before restoration. Its regression suite passed 77 tests, with two Windows
symlink-creation skips. Delivery size and full clean-runtime results remain
pending.

The [regression receipt](staged-archive-tests.json) binds the tested source and
log hashes. [Compression measurements](measurements-v5.json) retain the failed
and completed experiments with their helper sources. One experimental PNG
representation saved 7,321,996 bytes in an isolated comparison and restored
all 146 original PNGs exactly. It has not been adopted: licensing, portable
restore, whole-package size and complete validation remain unresolved.

The separate oversized diagnostic passed 847 tests, link checks and rendered
artifact integrity, then found a stale committed Lab 1 Track A base capture.
The corrected working file already matched both compression-manifest hashes,
but Git's cached file metadata hid its changed scorer identity. The repair
commits those corrected bytes after refreshing the index. The manifest and
all model observations stay unchanged. A fresh immutable export must verify
the committed capture and the evidence rebuild; the failed diagnostic remains
preserved.

The [fresh committed-capture verification](committed-capture-verification.json)
passed after the repair: all 42 gzip containers matched their recorded hashes.
The Lab 1 Track A evidence rebuild matched 10 files exactly, with only the
declared scorer provenance change in its manifest. This targeted check does
not establish the full customer package's size or notebook acceptance.

The [v8 attempt](validation-v8.json) stopped before compression when its guard
found internal role names in newer dataset documentation. The text-only
customer derivative now handles those phrases while preserving reissue history,
limits and sealing rules. Its exporter and validator checks passed 81 tests,
with two Windows symlink skips. A fresh complete export remains required.

The [v9 measurement](validation-v9.json) completed all three existing archive
stages. Their delivered sizes were 49,468,035, 48,162,590 and 44,836,933 bytes.
All failed the unchanged strict limit. The best stage still needs a reduction
of 4,836,934 bytes. Its clean-runtime, notebook and rebuild branches did not
start. Every failed packet and its source, archive and manifest hashes remain
preserved.

An [original-code PNG experiment](png-byte-exact-feasibility.json) reconstructed
all 166 original PNGs exactly. It encoded 117 files and retained 49 verbatim.
The PNG-only XZ comparison saved 5,931,744 bytes. Fresh Windows Python 3.12
and 3.14 reconstructions passed on both ARM64 and x64 Python processes: all
166 PNGs matched their original bytes on each of the four runtimes
([runtime verification](png-runtime-verification.json)). This is not a
whole-package size result. The implemented, opt-in stage 3 uses a
[hash-bound runtime proof matrix](png-runtime-matrix.json), exact staged
restoration and identity fallback. It is tried only after stages 0, 1 and 2
fail the size gate. If it becomes the first passing stage, its packet declares
only those four proven Windows restore runtimes. Linux and macOS restoration
of that encoding is UNVERIFIED and unsupported until separate proof exists.
The [focused regression receipt](png-stage-tests.json) records 115 passing
tests and two Windows symlink-creation skips; it does not establish full
customer-export acceptance.

The [v10 attempt](validation-v10.json) stopped before compression because a
new data-review sentence named an internal author. It produced no delivery
size or clean-runtime result. The exporter now maps that exact author phrase
to a neutral role and retains the rebuild requirement. A fresh immutable
export is required; the failed attempt remains part of the evidence.

The [supporting telemetry proof](telemetry-rebuild-verification.json) rebuilt
both historical pilot reports from their recorded inputs and renderer sources.
All ten artifacts matched byte for byte; the isolated source workspace stayed
unchanged. This focused check is now required by the validator, but it does not
replace a new clean-venv export validation.

The historical amendment's exact captured inputs are now included in a
[gzip bundle with a per-file hash manifest](amendment-inputs-r1-medium-4096.manifest.json).
Its 400 decompressed captures passed confidentiality checks. The
[amendment rebuild verification](amendment-rebuild-verification.json) records
J887 restoring all 400 captures into isolated scratch space and evaluating
200 validation records. All nine amendment artifacts matched byte for byte,
and the published workspace stayed unchanged. The validator now requires
this check alongside both telemetry rebuilds. A complete new export still
needs the size measurement and clean-venv validation, later-round report
builders and the completed-output gzip migration.

The earlier provisional package left about 1.93 MB of headroom. That was
insufficient for the added data and is not current delivery-size evidence.
Before release, inventory every new round, measure compression again and rerun
the strict size gate. If it exceeds the limit, record the measured growth and
resolve the packaging design before delivery. All rounds and original history
must remain represented.

## Sources

- [Compression and provenance manifest](compression.json)
- [Storage readers and integrity checks](../../harness/fsi_ft/artifacts.py)
- [Offline migration and equality checks](../../scripts/compress_evidence.py)
- [Export and restore utility](../../scripts/customer_copy.py)
- [Clean-copy validator](../../scripts/validate_customer_copy.py)
- [Provisional v4 validation receipt](validation-v4.json)
- [Failed pinned v5 size measurement](validation-v5.json)
- [Failed v6 dictionary measurement](validation-v6.json)
- [Staged archive regression receipt](staged-archive-tests.json)
- [Preserved lossless compression measurements](measurements-v5.json)
- [Fresh committed-capture verification](committed-capture-verification.json)
- [Failed v8 documentation guard](validation-v8.json)
- [Failed three-stage v9 measurement](validation-v9.json)
- [Failed v10 document guard](validation-v10.json)
- [Exact PNG feasibility measurement](png-byte-exact-feasibility.json)
- [Proven Windows restore runtime matrix](png-runtime-matrix.json)
- [Windows PNG runtime verification](png-runtime-verification.json)
- [PNG stage regression receipt](png-stage-tests.json)
- [Historical telemetry rebuild verification](telemetry-rebuild-verification.json)
- [Historical amendment capture bundle manifest](amendment-inputs-r1-medium-4096.manifest.json)
- [Historical amendment rebuild verification](amendment-rebuild-verification.json)
