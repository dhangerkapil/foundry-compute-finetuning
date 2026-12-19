# Evidence storage and customer packaging

## Current delivery

The [export command](../../README.md#produce-a-customer-copy) creates a core
and an offline evidence and data supplement. The core contains the guides,
setup files, notebooks and selected reports. You can restore a reading copy
from the core alone. **Every lab needs all supplement volumes to run.**
Keep them together and use the restore command in the core README.

**Core below 40 MB. Complete workshop = core + 2 supplement volumes,
74,353,306 bytes combined.** Two exports of the 17 December 2026 snapshot
matched byte for byte across all 13 files. The [validation record](validation-split.json)
identifies the snapshot as `e3842941d81138bb03d18beb098b854998f6e6fc`.
The record was added separately after the export. For another build, check
the revision, sizes and ordered hashes in its own `core/WORKSHOP.json`.

| Part | Bytes |
|---|---:|
| Entire core, including indexes, scripts and setup | 20,177,086 |
| `evidence.tar.xz.001` | 39,000,000 |
| `evidence.tar.xz.002` | 15,176,220 |
| Complete packed delivery | 74,353,306 |
| Restored workshop, 16,738 files before Python setup | 877,819,100 |

The original whole-folder target was **not met**. The earlier
[single-folder trial](f1105-stage2.json) measured 86,786,113 bytes. A
[separate trial by category](f1105-sizes.json) measured 67,833,608 bytes
before adding the index and restore tools. That was 27,833,609 bytes above
the largest permitted whole folder of 39,999,999 bytes. To keep every public
round and all 211 original PNGs, the project lead changed the limit to
less than 40,000,000 bytes for the entire core and each volume individually.

The [split exporter](../../scripts/customer_delivery.py) compresses additional
large raw runs at export time. The source repository keeps its frozen paths.
The restored `evidence/packaging/delivery-runs.json` lists logical file
names, original sizes and hashes, Git object IDs, storage names and compressed
sizes and hashes. The restore verifies the compressed bytes and the decoded
results. Historical builders use a separate verified copy with the original
file names. This export compressed 33 more raw runs above 1,000,000 bytes.
They used 152,862,189 bytes before compression and 22,258,878 bytes after.
These include 21 round 2 and 11 round 3 JSON files and one JSONL file.
The validation also checked the earlier stored files. In all, it checked
75 gzip containers and 99 rendered artifact hashes.

### Restore and execution

The [restore command](../../README.md#prepare-the-delivered-folder)
verified all 16,738 files. A second restore changed nothing. The restore
refused a missing supplement, a missing volume, an extra file, corruption,
exchanged volume contents and a reordered manifest. Each refusal left the
destination absent. All 19 reading-copy notebooks stopped with a message
naming the first required volume. They made no service calls.

| Check | Result on the exported copy |
|---|---|
| Windows restore | Python 3.14.8 ARM64 and Python 3.12.10 ARM64 and x64 verified every file. The x64 process ran on an ARM64 host. |
| Clean environments | A fresh Python 3.14 ARM64 environment and a separate x64 Programmed Training environment used local wheels. No cloud credentials were copied. No new model calls were made. |
| Tests | 28 folders. 7,200 tests collected, 7,193 passed, seven skipped and zero failures. Each folder collected tests and exited successfully. |
| Notebooks | All 19 passed in 21 offline executions with 178 code cells. Labs 1 and 2 ran on both tracks. Every original workshop file kept its hash. |
| Site | 6,873 internal links across 124 built pages. Two links to unavailable build plans became plain text. The rendered confidentiality scan passed. |

Two Lab 6 recipe tests skipped in the main environment passed in a
separate x64 run. The other five skips cover three operating system
restrictions on symbolic links, one unavailable private snapshot and one
missing example in the validation split. The table keeps the original
counts. Restoring this packet with x64 Python 3.14, Linux or macOS is
UNVERIFIED. The offline execution did not repeat paid training or serving.

### Rebuilding evidence

The [validation record](validation-split.json) lists each test folder,
notebook execution, report group and pack. The checks distinguish
regenerated outputs from preserved evidence.

| Check | Result |
|---|---|
| 13 original packs, at a fixed time | 211 files generated and four compared in place. Of 215 comparisons, 208 were byte-identical. The seven verified differences were four presentation changes and three hashes of changed inputs. |
| Preserved files | Two Lab 3D source manifests and the Lab 4 examples and cost report were compared as stored. |
| Supporting reports | Both training reports matched all ten files. Restoring 400 captured inputs reproduced 200 validation records and all nine amendment files. |
| 26 additional report groups | 87 of 98 files matched exactly. Eleven matched in every value except generation time. |
| Private source replay | Five aggregate files matched the source, rebuilt output, delivery manifest and restored files. The underlying sealed rows stay outside the delivery. |

The two [workshop commands](../../docs/concepts/m1-hill-climbing-machine.md)
also passed offline. The split check verified four public splits and
reported the sealed final split as unavailable. The history command
rebuilt five files for each of A-extract and B-code, with seven attempts
per track. The six compressed links in each gates report matched both
the stored and decoded hashes.

The historical complexity check reconstructed an intermediate generator
from two commits. Eight split hash prefixes matched the original logs.
The first round 3 replay reproduced the table and JSON but left out the
hand-written deviations section. The corrected replay supplied only that
section from its original commit. The generated table and preamble
(4,262 bytes), one line break and the verified appendix (5,482 bytes)
reproduced the full Markdown file. Both attempts are recorded. The
separate private replay also passed 1,361 round 3 tests.

The source audit found no unresolved references to delivered files. It
separately recorded 13,136 absent private references, 612 other unresolved
references and two historical code differences. Those entries remain
unverified.

Scope matters when reading the results. The
[round 3 outcome](../round3/RESULTS-R3.md) still lacks a completed
paired A-code held-out result. The [adapter slot outcomes](../v2/hc4/slot-outcomes.md)
remain time-boxed. Replaying reports does not add measurements.

### Historical copies

Of 86 extra historical file copies, 52 uncited copies contain internal names
or build notes. The export omits those 52 duplicates. Their reports, results,
charts and experiment rounds remain in the workshop. The provenance section
of `core/files.json.gz` records each source hash, delivered hash, changes and
omission reason. The contents index also reports the omission count.
All 34 retained copies keep their original bytes, including 29 cited by other
evidence files. The additional plain-text check found zero matches. Both
exports passed the confidentiality scans of the reading copy, full tree
and nested records. The sealed-data checks compared 15,031 files and
428 nested files against 2,400 reference rows from 24 sources. They found
zero matches and detected all three planted controls.

The repository link checks covered 5,605 links in the reading copy and
5,680 in the full tree. They separately reported one and 76 references
to unavailable destinations in hash-bound historical files. The offline
document checks covered 5,978 relative links before the rebuild and 6,083
after it. Their separate historical lists contain 43 and 31 references,
including two original relative paths. The remaining references point to
excluded build notes. These checks cover local links only.

The validator compares the raw reports at a fixed time. It verifies each
published label change and its affected file hashes against the original
bytes. It then makes separate reading copies of reports that link to the
omitted build plan's evidence section. The visible link text stays in place
with the label `(internal build note omitted)`. The validator records both
hashes and the substitution count, then checks the reading copies' links.
The [reading record](rebuild-reading.json) lists 71 documents. There were
44 single substitutions, including four in reports written by notebooks.
The other 27 documents needed no reading copy.

Fifty raw hashes appear directly and 21 use existing records so they
create no new citations to earlier versions. For the 17 core references,
read `source_sha256` at the matching path in `provenance.changed` in
`core/files.json.gz`. For the other four, use the same field in the
matching `files` entry in the restored `PUBLISHED-COPY.json`.

Run the [reading record check](../../scripts/check_reading_receipt.py)
from the checkout containing these receipts. Supply the delivery folder
and its restored workshop. Replace the two example paths with yours.

```powershell
python -B scripts/check_reading_receipt.py --packet outputs/customer-copy --workshop outputs/workshop
```

The check verifies the manifest, file index and publication record before
resolving the references. It checks all 71 pairs and the SHA-256 of the
complete table. A mismatch stops the check. Use the delivery revision
listed above and its matching restore.

The original reports remain intact. Lab 3 saves your rule checks in
`notebook-oracle` folders. Labs 3A and 3B also save your examples separately
as `notebook-examples.md`.

### Site dependencies

The [package table](site-dependencies.json) covers the 118 dependency
versions checked on 17 December 2026. Subresource Integrity (SRI) is the
digest stored in the lockfile. We hashed the downloaded files and compared
each one with its original SRI value. We normalized 118 download URLs
to the public npm registry format. All versions and SRI values are unchanged.
The [download recheck](site-url-check.json) verifies the saved archives.

| Check | Result |
|---|---|
| Download through the configured npm mirror | 118 of 118 matched the lockfile. Of these, 73 used SHA-1 and 45 used SHA-512. |
| Cached public registry metadata | 60 of 118 had a matching public URL and SHA-512 digest. |
| Public metadata unavailable | 58 of 118 are **UNVERIFIED-public**, identity-verified-by-SRI. The cache lacked 54 requested versions and four metadata requests failed during TLS setup. |
| Separate public package download check | 59 of the 60 confirmed metadata entries also passed the download check. One additional download failed during TLS setup. |

For older entries with only SHA-1, the mirror did not supply a separate
`dist.integrity` value. Their mirror identity check uses the original
SHA-1 value. A SHA-512 calculated from the download alone does not establish
an independent public match.

The shared lock needs registry access for customer and CI installs. An
offline install with that lock alone failed with `ENOTCACHED`. The
[offline site build](site-offline.json) used a disposable lock derived
from the same graph.
It filled only missing download URLs and integrity fields on 1,293 entries
for 1,168 distinct archives. The checker matched 246 against the cached
SHA-512 integrity value. For the 922 records with no integrity field it
required an exact SHA-1 match against `dist.shasum`. It recomputed SHA-512
for every archive. A malformed or mismatched integrity field stops the check.

The [archive table](site-cache-archives.json) records both digests.
This run used Node.js 26.13.0 with network permission denied and an
unreachable npm registry. Both installs reported the same 1,285 distinct
package names paired with their versions in `npm ls --all --json`. The
reference listing's SHA-256 was
`0a414c7eb64602c523ad50ca5f991b0cdfcb37d1a662958c7e9f983d636056ed`.
The cache, reference tree and derived lock stay outside the delivery.
The [validation steps](../../README.md#validate-a-build-offline) require
that reference listing. A different platform or cache may need new checks.

## Earlier storage changes and single-folder checks

The following entries describe earlier versions. Their outstanding steps
and size rules applied at the time of each trial. The measured split build
above replaces the single-folder design and its experimental PNG encoding.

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

The first design put data, evidence and program files into a single lossless
archive. It applied the 40,000,000-byte limit to the entire delivery.
The expanded workspace and Python environment were outside that measurement.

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

- [Split delivery, independent export and execution checks](validation-split.json)
- [Raw and reading-copy digests](rebuild-reading.json)
- [Offline site verification](site-offline.json)
- [Cached archive checks](site-cache-archives.json)
- [Download and registry checks](site-url-check.json)
- [Grouped size measurement](f1105-sizes.json)
- [Single-folder size measurement](f1105-stage2.json)
- [Compression and provenance manifest](compression.json)
- [Site dependency integrity results](site-dependencies.json)
- [Storage readers and integrity checks](../../harness/fsi_ft/artifacts.py)
- [Offline migration and equality checks](../../scripts/compress_evidence.py)
- [Split export and restore utility](../../scripts/customer_delivery.py)
- [Storage and transformation helpers](../../scripts/customer_copy.py)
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
