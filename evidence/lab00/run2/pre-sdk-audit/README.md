# Preliminary tuned capture before the transport audit

This is an archived intermediate result, not the final paired run 2. It contains
300 tuned items, 249 correct, one invalid final answer after bounded label retries,
and 382 saved successful completion responses. No paired base run was available
when this capture was made ([saved result](tuned.json), [responses](tuned-responses.json.gz)).

Independent review found that SDK retries could hide a server-side output-parser
failure inside a completion call. The first job used two SDK retries; its resumed
job used five. Those internal HTTP attempts were not logged. The original run 1
also used SDK retries. Neither record can establish the absence of hidden
generation attempts or their unreported token use. Saved completion counts are
not proven total HTTP or generation counts ([operation history](operation-events.json)).

The final run 2 re-queries all 300 items for both models with SDK retries disabled
and explicit transport receipts. This change follows a review finding about
auditability, not a choice based on accuracy. The request body, frozen prompt,
label list and first-valid-label policy remain unchanged. The preliminary result
is preserved so the extra calls and change of method remain visible
([frozen output policy](policy.json), [runner](../../../../labs/lab00/evaluate_run2.py)).

Sources: [saved result](tuned.json), [full captured responses](tuned-responses.json.gz),
[operation history](operation-events.json), [original run 1](../../run1/README.md).
