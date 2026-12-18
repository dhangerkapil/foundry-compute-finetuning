# Workshop resources

T1 creates no cloud resources. The existing comparison deployment is shared and
is not eligible for this task's cleanup. Later CLI mutations append receipts below.
`python -m fsi_ft cleanup` is a dry run. See the [cleanup contract](../docs/HARNESS_API.md).

Lead Q2 assigned `fsi-lab00-oss120b-b77a` cleanup to T13 unless a later lab
explicitly claims it. T9 claimed the fixed prompted appetite comparator on
11 December, through its W5 comparison or 17 December 06:12 UTC at the latest.
T9's earlier claim is retained as history. Lead Q49 assigned lifecycle ownership to T79 after T7's release, T11's approval and T79 calibration job J813; Agent-A accepted in Q52 ([handoff receipt](lab00/oss120b-retention-t13.json)).
T79 now owns deletion after the last current consumer finishes, or an explicit
handoff to T78 or T83 recorded on the bus and in this registry before the unchanged
2026-12-17T06:12:00Z deadline. A later extension needs a lead decision.
This base deployment has no hourly hosting meter in the
[dated rate card](lab00/prices.json). MAI and
Decision were deleted after their results were saved; later labs recreate their
own deployments. The temporary baseline GPU is confirmed absent. The SFT job is
terminal and its two uploaded inputs were deleted after result collection
([cleanup receipt](lab00/training-input-cleanup.json)). The training artifact remains available. T21 confirmed its tuned deployment absent at
2026-12-12T22:21:43+00:00, after T7, T72 and T73 were approved and T7 released its claim.
The original 2026-12-12T03:20:19Z deadline was missed by 19.0233 hours;
no retrospective extension is recorded. T21 also deleted the two exact saved
evaluation runs, their definition and the backed-up remote metrics file
([cleanup receipt](lab00/retention-cleanup.json)). The deployment row now uses the service creation time;
the earlier 03:20:19 entry was its local registration time. The local CSV,
all saved results and the successful training job/model remain retained.
The shared frontier deployment was verified unchanged. Remote report links
are archival; use the saved results and screenshots after cleanup.

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-lab00-oss120b-b77a | deployment | 2026-12-10T23:23:24+00:00 | T79 | 2026-12-17T06:12:00+00:00 | active |
| fsi-lab00-mai-b77a | deployment | 2026-12-10T23:27:03+00:00 | T3 | 2026-12-11T23:27:03+00:00 | deleted |
| file-641f6d6d568048aa99176a82a207c4f5 | file | 2026-12-10T23:29:08+00:00 | T3 | 2026-12-11T23:29:08+00:00 | deleted |
| ftjob-ca52ef0bcf8148288e5007a348e59735 | job | 2026-12-10T23:29:16+00:00 | T3 | 2026-12-11T23:29:16+00:00 | cancelled |
| fsi-lab00-decision-b77a | deployment | 2026-12-10T23:30:32+00:00 | T3 | 2026-12-11T23:30:32+00:00 | deleted |
| fsi-lab00-base-mc77 | managed_compute_deployment | 2026-12-10T23:42:08+00:00 | T3 | 2026-12-11T01:41:29.470124+00:00 | deleted |
| file-91d455e285d74f038ce3c9f0a1793e79 | file | 2026-12-11T00:03:33+00:00 | T3 | 2026-12-12T00:03:33+00:00 | deleted |
| file-81f5a30a4f8f4f6ca46d6d81d38e3fc9 | file | 2026-12-11T00:03:39+00:00 | T3 | 2026-12-12T00:03:39+00:00 | deleted |
| ftjob-95c693a9b1ce4e969a2004f371869fa8 | job | 2026-12-11T00:03:47+00:00 | T3 | 2026-12-12T00:03:47+00:00 | terminal |
| file-bab929a61fe544b49bc444fe816c5eeb | file | 2026-12-11T00:57:27+00:00 | T5 | 2026-12-11T03:57:27+00:00 | deleted |
| file-cc68645787b64d5e9da27979d2f464a2 | file | 2026-12-11T00:57:33+00:00 | T5 | 2026-12-11T03:57:33+00:00 | deleted |
| file-8fbe9e93627c4a92bbf535875fa0652c | file | 2026-12-11T01:04:41+00:00 | T5 | 2026-12-11T04:04:41+00:00 | deleted |
| file-b306f4f46faf420aa0a219dde915ed74 | file | 2026-12-11T01:04:42+00:00 | T5 | 2026-12-11T04:04:42+00:00 | deleted |
| file-c0c2e25a4a0045508fab95b1692c3835 | file | 2026-12-11T01:04:47+00:00 | T5 | 2026-12-11T04:04:47+00:00 | deleted |
| file-c9a74fe079a74088b621f8f963f54f4c | file | 2026-12-11T01:04:49+00:00 | T5 | 2026-12-11T04:04:49+00:00 | deleted |
| file-ad8f0c009e684612a107bcfafa9eb77c | file | 2026-12-11T01:06:57+00:00 | T5 | 2026-12-11T04:06:57+00:00 | deleted |
| file-9c5e866280d846bb9b5e783a0ea58593 | file | 2026-12-11T01:07:02+00:00 | T5 | 2026-12-11T04:07:02+00:00 | deleted |
| file-fd5332fbc2674574a1639a72b0fd0783 | file | 2026-12-11T01:07:04+00:00 | T5 | 2026-12-11T04:07:04+00:00 | deleted |
| file-3337cab4aba54ed595b06f04093f48d2 | file | 2026-12-11T01:07:09+00:00 | T5 | 2026-12-11T04:07:09+00:00 | deleted |
| file-ddd202ac97134c35907377b16c6d9300 | file | 2026-12-11T01:13:39+00:00 | T5 | 2026-12-11T04:13:39+00:00 | deleted |
| file-86ba3ac3cbd94e61ae8a1d4fef6dd8e3 | file | 2026-12-11T01:13:47+00:00 | T5 | 2026-12-11T04:13:47+00:00 | deleted |
| ftjob-ace605991ba1400c938da4d39ae48348 | job | 2026-12-11T01:13:56+00:00 | T5 | 2026-12-11T04:13:56+00:00 | cancelled |
| fsi-lab00-tuned-b77a | deployment | 2026-12-11T03:20:12.5437752Z | T3 | 2026-12-12T03:20:19+00:00 | deleted at 2026-12-12T22:21:43+00:00; T21 |
| eval_e332502779364e87bcf33df744fc0721 | evaluation | 2026-12-11T03:29:35+00:00 | T3 | 2026-12-12T03:20:19Z | deleted at 2026-12-12T22:47:18+00:00; T21 |
| evalrun_d0edf672fac242d398b9daac580caa98 | evaluation_run | 2026-12-11T03:29:40+00:00 | T3 | 2026-12-12T03:20:19Z | deleted at 2026-12-12T22:47:17+00:00; T21 |
| evalrun_3eda2bde5bc74dabad6dc5b249af372e | evaluation_run | 2026-12-11T03:29:45+00:00 | T3 | 2026-12-12T03:20:19Z | deleted at 2026-12-12T22:47:17+00:00; T21 |
| file-a9587aedbb274e438e3f177cd95446a1 | file | 2026-12-11T00:11:24+00:00 | T3 | 2026-12-12T03:20:19Z | deleted at 2026-12-12T22:25:40+00:00; T21 |
| fsi-lab01-base-mc6a | managed_compute_deployment | 2026-12-11T07:36:55+00:00 | T6 | 2026-12-11T09:36:32.159898+00:00 | deleted |
| fsi-lab01-base-mc6b | managed_compute_deployment | 2026-12-11T08:14:51+00:00 | T6 | 2026-12-11T10:14:17.761027+00:00 | deleted |
| fsi-lab01-base-mc6c | managed_compute_deployment | 2026-12-11T10:23:24+00:00 | T6 | 2026-12-11T12:23:10.045092+00:00 | deleted |
| file-8b1d10fd7b5247f7b4b02a38f6563f41 | file | 2026-12-11T11:08:51+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| file-67678b0a26f6412282fcb69b170bf381 | file | 2026-12-11T11:08:58+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| ftjob-4d63dc794f604600bcf5871f126ac20a | job | 2026-12-11T11:09:06+00:00 | T6 | 2026-12-13T13:27:07+00:00 | terminal |
| file-8eea3aa2b7664d0484641371e019365f | file | 2026-12-11T11:09:17+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| file-f81730db40954622b21fa14a866b27f0 | file | 2026-12-11T11:09:23+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| ftjob-19daead453bb447cb7eb132a94034f49 | job | 2026-12-11T11:09:29+00:00 | T6 | 2026-12-13T13:27:07+00:00 | terminal |
| file-678673ce81a4431bb02bce1d88146407 | file | 2026-12-11T11:09:35+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| file-309729be1abd44808cbcecf5bfd4d090 | file | 2026-12-11T11:09:41+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| ftjob-52e2ec6b722a4277ab8a9c2fbfabedee | job | 2026-12-11T11:09:47+00:00 | T6 | 2026-12-13T13:27:07+00:00 | terminal |
| file-89a436ed2e774c6898d60a646650a01c | file | 2026-12-11T11:09:54+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| file-85e2238bec0f4a9aa4dc3e5d0df0e445 | file | 2026-12-11T11:10:01+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| ftjob-dd72bef27ddf4418b98e129bc281833a | job | 2026-12-11T11:10:07+00:00 | T6 | 2026-12-13T13:27:07+00:00 | terminal |
| fsi-lab03-base-mc9a | managed_compute_deployment | 2026-12-11T11:33:41+00:00 | T9 | 2026-12-11T13:33:26.985853+00:00 | deleted |
| eval_cae6358891bc4777bce233e1fd5e1eac | evaluation | 2026-12-11T12:15:53+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| eval_8a03c62bdd1a458687cc4ba88b4f73a5 | evaluation | 2026-12-11T12:15:53+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| evalrun_c6c860ffaa8043a6ba4a236d583268a6 | evaluation_run | 2026-12-11T12:15:54+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| evalrun_d6e0617f0579481fb1818fd32782835b | evaluation_run | 2026-12-11T12:15:54+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| evalrun_8b1dcea1e8c64fbd8847c3493218a1ed | evaluation_run | 2026-12-11T12:15:55+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| evalrun_4240d4a30bba4331a922c470baaf7568 | evaluation_run | 2026-12-11T12:15:55+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| eval_6e7a399b286244628c143d2834405c7c | evaluation | 2026-12-11T12:15:56+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| eval_0416d4927ca04f3a8a6b26fb3d8f9ab9 | evaluation | 2026-12-11T12:15:56+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| evalrun_4693167d4dd54605b8039720c98cb802 | evaluation_run | 2026-12-11T12:15:57+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| evalrun_422e75ef0cf14f4e99de5a973909f150 | evaluation_run | 2026-12-11T12:15:57+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| evalrun_c05816bbec5d4c618c61118eb1800ed9 | evaluation_run | 2026-12-11T12:15:58+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| evalrun_abcbb5772db046f4a1a22e9bf18c8d8f | evaluation_run | 2026-12-11T12:15:58+00:00 | T9 | 2026-12-17T06:12:00Z | active |
| file-94a2b7eea97e4d10b4f9cb706eeedf78 | file | 2026-12-11T13:11:40+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| fsi-lab01-a-extract-6a01 | deployment | 2026-12-11T13:11:43.3012542Z | T35 | 2026-12-13T13:11:43.301254+00:00 | deleted; confirmed 2026-12-13T12:57:01.164984+00:00 |
| file-fcebcbdef7614fbc98d64bd22d5e2724 | file | 2026-12-11T13:15:05+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| fsi-lab02-a-code-6a01 | deployment | 2026-12-11T13:15:10.9020228Z | T35 | 2026-12-13T13:15:10.902022+00:00 | deleted; confirmed 2026-12-13T12:57:01.164984+00:00 |
| file-9a6e196e7c384066a1b8ed0ddf6b80a8 | file | 2026-12-11T13:16:13+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| fsi-lab01-b-extract-6a01 | deployment | 2026-12-11T13:16:18.1176094Z | T35 | 2026-12-13T13:16:18.117609+00:00 | deleted; confirmed 2026-12-13T12:57:01.164984+00:00 |
| file-dfaf2fab0d114a5a98f5b9bced5068aa | file | 2026-12-11T13:24:19+00:00 | T6 | 2026-12-13T13:27:07+00:00 | active |
| fsi-lab02-b-code-6a01 | deployment | 2026-12-11T13:25:22.2908018Z | T35 | 2026-12-13T13:25:22.290801+00:00 | deleted; confirmed 2026-12-13T12:57:01.164984+00:00 |
| eval_6e2d94176b5c491bb46be60b36618908 | evaluation | 2026-12-11T14:11:50+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_ad55f2943ffb4918ae37ce1ef74418f9 | evaluation_run | 2026-12-11T14:11:52+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_9bd6a6a53383465aba19f68ba788e39a | evaluation_run | 2026-12-11T14:11:53+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| eval_213c7462846d4870b466aeb48d6a4d24 | evaluation | 2026-12-11T14:11:55+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_9af149e441eb4071842e0f48a904ff92 | evaluation_run | 2026-12-11T14:11:57+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_f260dd1dd68a42b8ae416d4abb9226e7 | evaluation_run | 2026-12-11T14:11:58+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| eval_3032a849ea764f959a3e340bf4015ecf | evaluation | 2026-12-11T14:14:26+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_dfa9d2582e2d4d18a47a08b2a7b87d82 | evaluation_run | 2026-12-11T14:14:28+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_79bba65e5fc6428c85ea8bfbc1246107 | evaluation_run | 2026-12-11T14:14:33+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| eval_03511f6bfcca4322bab103a08dd99886 | evaluation | 2026-12-11T14:14:35+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_8977ce2721fc4a6cbefb944993639ee9 | evaluation_run | 2026-12-11T14:14:37+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_83db546052c14322bb3cf9f7284c3c14 | evaluation_run | 2026-12-11T14:14:38+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| eval_a418429a76974bec92ffcc3ae57eda16 | evaluation | 2026-12-11T14:14:40+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| eval_bc0b759c6188490fb72cd5dc9563d0e5 | evaluation | 2026-12-11T14:14:41+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_2034060289984819945773ec0ad7c365 | evaluation_run | 2026-12-11T14:14:43+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_1bf85ece10be48cf8e4f2357488f0a7f | evaluation_run | 2026-12-11T14:14:44+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_736688daac0a44aeb9c3ad99cc59d64f | evaluation_run | 2026-12-11T14:14:46+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_d90512b00b134648a9eae0986c890a95 | evaluation_run | 2026-12-11T14:14:47+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| eval_f58ade587d45483d8b3cfc36c60926de | evaluation | 2026-12-11T14:14:48+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| eval_251ea092e6084f8aaeacfdfafc0c2f6a | evaluation | 2026-12-11T14:14:48+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_3fbdafe4d0154beaac101ba45cab0ce2 | evaluation_run | 2026-12-11T14:14:51+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_4c9eb4a17b6742c4a050714e320925ae | evaluation_run | 2026-12-11T14:14:52+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_92641f63e79c45e5847c6d9b10c8c246 | evaluation_run | 2026-12-11T14:14:54+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| evalrun_d724068e82b54c248747d07660a0cc00 | evaluation_run | 2026-12-11T14:14:54+00:00 | T6 | 2026-12-17T06:12:00Z | active |
| file-fd26a291799a499e9fd4b115dda84ecf | file | 2026-12-11T15:11:50+00:00 | T11 | 2026-12-13T15:11:50+00:00 | deleted |
| file-5967d8856b4a4a9c925c068be350ef53 | file | 2026-12-11T15:11:59+00:00 | T11 | 2026-12-13T15:11:59+00:00 | deleted |
| session_a29291a7 | programmed_training_session | 2026-12-11T15:16:02+00:00 | T11 | 2026-12-11T15:16:02.381145+00:00 | deleted |
| file-1ef9554131d04163ac68fa2cfb843a3b | file | 2026-12-11T15:18:45+00:00 | T11 | 2026-12-13T15:18:45+00:00 | deleted |
| file-05dd87c99f47467c919b8c6f41129520 | file | 2026-12-11T15:18:53+00:00 | T11 | 2026-12-13T15:18:53+00:00 | deleted |
| ftjob-8967646cbe604643b98b1453c00b1326 | job | 2026-12-11T15:19:08+00:00 | T11 | 2026-12-11T16:19:08+00:00 | terminal |
| file-868a6c0690164643a199c4df4926e739 | file | 2026-12-11T15:25:22+00:00 | T11 | 2026-12-13T15:25:22+00:00 | deleted |
| file-c0024ad664ab42d68effb80f4dcfac8c | file | 2026-12-11T15:25:30+00:00 | T11 | 2026-12-13T15:25:30+00:00 | deleted |
| ftjob-1263eb36c4ea4ae59b48a17804801bc7 | job | 2026-12-11T15:25:47+00:00 | T11 | 2026-12-11T18:55:47+00:00 | cancelled |
| session_aaca72ba | programmed_training_session | 2026-12-11T15:40:36+00:00 | T11 | 2026-12-11T15:54:53.253923+00:00 | deleted |

T11 RFT handoff, 11 December 2026 UTC: J471 verified the exact live job and fresh readiness before J453/J455 were stopped. The same job now has an 18:40:47 UTC cancellation trigger and 18:55:47 UTC absolute deadline, with USD280 total reserved. No remote training cancellation or resubmission occurred during handoff. [Handoff receipt](lab02/preview/oss120b-user-v2/extensions/d166f183c80946d4a234e12cbe59b762/handoff.json).

Later outcome: that job was cancelled at 15:52:05 UTC after the watcher's status
read timed out. The handoff bounds above are historical. Both input files and
the header-only result file were deleted. Its automatically created validation
evaluation accepted asynchronous deletion; the later GET returned HTTP 404.
No active resource from that attempt remains except the retained terminal job
record. [Input cleanup](lab02/preview/oss120b-user-v2/inputs-cleanup.json) ·
[Generated artifact cleanup](lab02/preview/oss120b-user-v2/generated-artifacts-cleanup.json) ·
[Evaluation absence](lab02/preview/oss120b-user-v2/validation-eval-delete-poll.json).


| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| session_aaca72ba/fsi-native-step-0 | programmed_training_checkpoint | 2026-12-11T15:47:32+00:00 | T11 | 2026-12-11T15:47:32+00:00 | deleted |
| session_aaca72ba/fsi-native-step-1 | programmed_training_checkpoint | 2026-12-11T15:47:32+00:00 | T11 | 2026-12-11T15:47:32+00:00 | deleted |
| session_aaca72ba/fsi-native-step-2 | programmed_training_checkpoint | 2026-12-11T15:47:32+00:00 | T11 | 2026-12-11T15:47:32+00:00 | deleted |
| session_aaca72ba/fsi-native-final | programmed_training_checkpoint | 2026-12-11T15:47:32+00:00 | T11 | 2026-12-11T15:47:32+00:00 | deleted |
| file-a9b94dd6e9654e519432b360819791da | file | 2026-12-11T15:57:12+00:00 | T11 | 2026-12-11T15:57:12+00:00 | deleted |
| eval_28fcd15cec304d4eae183efcbb82eb28 | evaluation | 2026-12-11T15:57:13+00:00 | T11 | 2026-12-11T15:57:13+00:00 | deleted |
| file-784dd3cec59e4c128ca2180472112725 | file | 2026-12-11T16:08:16+00:00 | T11 | 2026-12-13T16:08:16+00:00 | deleted |
| file-442c768a06c6495098d88ed0058e0b8a | file | 2026-12-11T16:08:25+00:00 | T11 | 2026-12-13T16:08:25+00:00 | deleted |
| ftjob-9b660d08df914e2493dfcf646fbbfdac | job | 2026-12-11T16:08:36+00:00 | T11 | 2026-12-11T19:38:35+00:00 | cancelled |
| file-969c78db25ea4016ba7a0c0f72ad158d | file | 2026-12-11T17:28:09+00:00 | T11 | 2026-12-11T17:43:09.823901+00:00 | deleted |
| eval_a7dd65f6dbeb41f7ab35e1a0f922ff57 | evaluation | 2026-12-11T17:28:10+00:00 | T11 | 2026-12-11T17:43:10.558687+00:00 | deleted |
| eval_c0d039f6d18241769c17518710975166 | evaluation | 2026-12-11T17:28:12+00:00 | T11 | 2026-12-11T17:43:12.325771+00:00 | deleted |

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| evalrun_7ab776c2cd754f3d949743af5701f2e3 | evaluation_run | 2026-12-11T17:18:30+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_cdba50f663344acbbe98ceb4f9b7f99f | evaluation_run | 2026-12-11T17:14:24+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_fe5fb578cba04b978042934798abcd0a | evaluation_run | 2026-12-11T17:11:19+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_37531e856943460c9be5c09cc7279d1d | evaluation_run | 2026-12-11T16:40:15+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_2b46e7ad6b48494bbeb2a9c2b75bea17 | evaluation_run | 2026-12-11T16:21:58+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_f4dfa5ada3564488b76735932bdc7d83 | evaluation_run | 2026-12-11T17:22:45+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_8d67bf936bbb493d97b3a0aeaa659d17 | evaluation_run | 2026-12-11T17:22:43+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_8088a1ee19354d239ef256c4ec81ca21 | evaluation_run | 2026-12-11T17:22:41+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_4ed79d151b6f43339833a55dd4227b0d | evaluation_run | 2026-12-11T17:22:41+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_1a0e8de17aef4729af04f856edfb730f | evaluation_run | 2026-12-11T17:09:07+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_66e74dfa44994e8fbd0888ab6e944fb4 | evaluation_run | 2026-12-11T17:05:01+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_0278d791d7ad46b3a19197a353628867 | evaluation_run | 2026-12-11T17:00:54+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_23c065a77a364e2281c7058ae27d359f | evaluation_run | 2026-12-11T17:00:54+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_6268cc6cd938464696ef90ade157399f | evaluation_run | 2026-12-11T17:00:54+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_d18862d9d6bd4c2f8a5d3e343a0e49a1 | evaluation_run | 2026-12-11T17:00:54+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_83837861c9224b849f1184c91e82edd4 | evaluation_run | 2026-12-11T16:59:14+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_a159aa7a19d54dbb851874230f2f8870 | evaluation_run | 2026-12-11T16:59:14+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_464728632aba4f8c88a8a8bd0e6f8a4b | evaluation_run | 2026-12-11T16:59:13+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_7f011c2a72204db2ae14356cc263ab00 | evaluation_run | 2026-12-11T16:59:13+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_b2a63aa957d9462da63be4bb37a0c6c4 | evaluation_run | 2026-12-11T16:57:17+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_ede94984ed6c4341a4b0e54c4c90d239 | evaluation_run | 2026-12-11T16:54:11+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_ac7a6af998f144b59a90a941c93f25ba | evaluation_run | 2026-12-11T16:54:10+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_0c2e8f58ce1f4fd489a54a37dee027e8 | evaluation_run | 2026-12-11T16:54:10+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_f19d73ed8b8c40d787764de9c9a2e534 | evaluation_run | 2026-12-11T16:54:09+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_86a8e2fd2de94081a77b41e35a7c3af2 | evaluation_run | 2026-12-11T16:51:25+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_3835bd7aaf124e91b8b5df64e8e222a3 | evaluation_run | 2026-12-11T16:46:33+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_17b258ff64cc47c892148fefa73902c6 | evaluation_run | 2026-12-11T16:46:19+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_33bcaf794c1546a28b11f20b9c1e4044 | evaluation_run | 2026-12-11T16:46:19+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_a22971edfc014c0ab3035c962636e0bf | evaluation_run | 2026-12-11T16:46:18+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_4d119e7141744762a7b27fccb6f9670e | evaluation_run | 2026-12-11T16:44:30+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_fefe5ab5573b4a4792fda52f161380f4 | evaluation_run | 2026-12-11T16:44:25+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_4fe4b40cf67b4b619b2f3654a3dd7990 | evaluation_run | 2026-12-11T16:44:25+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_6324bf5d875843d89c2a66c0fa6a6a82 | evaluation_run | 2026-12-11T16:44:24+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_245ff2eebe9644cca4d08d0ef24e27e7 | evaluation_run | 2026-12-11T16:38:11+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_61f279cbcb234bc6a72acae688baaae0 | evaluation_run | 2026-12-11T16:38:11+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_1dd69a69441541ec99990535effaec09 | evaluation_run | 2026-12-11T16:38:11+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_77c9cb73b3b04193b49cc48d29e86c4b | evaluation_run | 2026-12-11T16:38:11+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_8e50055f3f83495d8102c27791502368 | evaluation_run | 2026-12-11T16:36:28+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_f6ffa37ee52f41d38765e78277089279 | evaluation_run | 2026-12-11T16:36:28+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_aa59b35026884126b9118611421bc8c5 | evaluation_run | 2026-12-11T16:36:28+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_3769b67233584cfeac900200e1a2f70a | evaluation_run | 2026-12-11T16:36:28+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_ef29e3072bd84098bc2c52ed5bad38da | evaluation_run | 2026-12-11T16:34:42+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_8dad30b58b8f44378e2296532ab97476 | evaluation_run | 2026-12-11T16:34:41+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_ce4a71d152574ac4bc21d1a5ed0257fe | evaluation_run | 2026-12-11T16:34:33+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_208e79ea5ea044e5b63278a91434ad01 | evaluation_run | 2026-12-11T16:34:33+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_3fe9a1e0777248debfece28228a1ae58 | evaluation_run | 2026-12-11T16:32:29+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_28a9012044e843548490d1efcb690bde | evaluation_run | 2026-12-11T16:28:23+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_a9706e9234224f54b08c28592e4b5e8e | evaluation_run | 2026-12-11T16:28:15+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_a68964824c7143179e389a1246b2e6c3 | evaluation_run | 2026-12-11T16:28:15+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_a17b8daeab844bc3b30896d8246f4f36 | evaluation_run | 2026-12-11T16:28:15+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_4701b3e2f48c4b6cac6efcdeb85bce8d | evaluation_run | 2026-12-11T16:26:10+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_77cd32e1374146f5bb4d27702614a8a9 | evaluation_run | 2026-12-11T16:26:10+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_2b75f1292ed64a0795ad80fc4175f716 | evaluation_run | 2026-12-11T16:26:10+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |
| evalrun_d497fea1a26742d9a4b04891638e85da | evaluation_run | 2026-12-11T16:26:10+00:00 | T11 | 2026-12-11T17:36:31+00:00 | deleted |

<!-- t11-pilot-final-cleanup-20261211 -->
T11 pilot cleanup, 11 December 2026: the exact training job was cancelled at
17:24:31 UTC after its guard was lost. The two uploaded files and generated
result file were deleted. Both automatic evaluations accepted deletion and
later returned HTTP 404. A separate read-only verification confirmed all three
files absent and both evaluation metadata and run collections absent. The
54 automatic evaluation-run IDs above are marked deleted through those absent
parent scopes; no individual run DELETE was issued. Their metadata was archived
before deletion. Only the terminal job history remains. No serving resource was
created and no further training is planned for this delivery.
[Input deletion](lab02/preview/oss120b-pilot-v3/inputs-cleanup.json) ·
[Generated artifact deletion](lab02/preview/oss120b-pilot-v3/generated-artifacts-cleanup.json) ·
[Independent absence](lab02/preview/oss120b-pilot-v3/independent-absence.json) ·
[Archived result and run metadata](lab02/preview/oss120b-pilot-v3/terminal-artifacts.json) ·
[Delivery disposition](lab02/preview/oss120b-pilot-v3/delivery-disposition.json).


## T72: Lab 0 paired re-score, 11 December 2026


| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-lab00-base-mc72 | managed_compute_deployment | 2026-12-11T18:07:43+00:00 | T72 | 2026-12-11T20:07:21.417800+00:00 | deleted |

J534 confirmed deletion at **2026-12-11 18:36:54 UTC**, after the 300-item
audited base evaluation J532. The durable lifecycle J519 then closed at
18:37:11 UTC. The resource lease was released. One A100 ran for an observed
0.48948532 hours from create request through deletion, an estimated USD
1.93346701. No T72 GPU remains active
([deletion receipt](lab00/run2/managed-base-deployment.json),
[cost reconciliation](lab00/run2/cost-reconciliation.json),
[operation history](lab00/run2/operation-events.json)). The existing tuned
deployment was retained under T21 at this check and was subsequently deleted
([T21 receipt](lab00/retention-cleanup.json));
T72 required no extension and created no new training job.

## T41: Lab 5 gpt-oss-120b LoRA route, 11 December 2026

T41 created one LoRA target and one adapter deployment, listed in the next table,
and deleted both ([T41 check](CHECKS.md#t41-lab-5-gpt-oss-120b-lora-adapter-route-11-december-2026-utc)).
An earlier version of this entry said the route was blocked; that was wrong. The
adapter flow offers a LoRA-enabled template that the first check missed. The five
LoRA models below were registered by
the service (`managedBy: FineTuning`) from training checkpoints of T11's cancelled
RFT pilot and Programmed Training smoke. No agent created them. They are model
registrations with no hourly GPU charge, and the lead asked to keep them as T41's
adapter source (BuildCoordinator Q31)
([adapter billing](https://learn.microsoft.com/azure/foundry/concepts/adapter-deployment-overview#billing-quota-and-limits),
[registry receipt](lab05/t41-registered-models.json)).

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| model_aaca72ba-fsi-native-step-0 | registered LoRA model (service-registered by FineTuning, not created by an agent) | 2026-12-11T15:40:09Z | T41 | not set: retained per Q31, no hourly charge | retained as T41 adapter source |
| model_aaca72ba-fsi-native-step-1 | registered LoRA model (service-registered by FineTuning, not created by an agent) | 2026-12-11T15:41:20Z | T41 | not set: retained per Q31, no hourly charge | retained as T41 adapter source |
| model_aaca72ba-fsi-native-step-2 | registered LoRA model (service-registered by FineTuning, not created by an agent) | 2026-12-11T15:42:17Z | T41 | not set: retained per Q31, no hourly charge | retained as T41 adapter source |
| model_381d4bf8-5 | registered LoRA model (service-registered by FineTuning, not created by an agent) | 2026-12-11T16:39:51Z | T41 | not set: retained per Q31, no hourly charge | retained as T41 adapter source |
| model_381d4bf8-10 | registered LoRA model (service-registered by FineTuning, not created by an agent) | 2026-12-11T17:11:02Z | T41 | not set: retained per Q31, no hourly charge | retained as T41 adapter source |

Before the run, the V4 recheck at 18:27 UTC listed no T41 or T11 Managed Compute
deployment ([V4 recheck](lab05/t41-v4-recheck.json)).

### T41 live demo resources, logged 2026-12-11T19:04:13+00:00 before creation

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-lab05-lora-41a1 | managed_compute_deployment (LoRA target, 2 x H100) | 2026-12-11T19:06:35+00:00 | T41 | 2026-12-11T20:06:35+00:00 (guard J547) | deleted, absence confirmed 2026-12-11T19:34:20+00:00 |
| fsi-lab05-rftckpt-41a1 | adapter_deployment (source `model_381d4bf8-10`) | 2026-12-11T19:27:49+00:00 | T41 | with its target; deleted first | deleted, absence confirmed 2026-12-11T19:32:31+00:00 |

## T75 planned MAI run resources, 11 December 2026

Logged before creation. Owner: T75. Job and file identifiers are assigned by
the service and will be appended immediately after admission. No deployment
exists at this planning checkpoint.

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-lab04-rft-t75a (submission suffix) | Developer RFT job | pending | T75 | creation + 3 hours; cancel requested at +170 minutes | planned |
| fsi-lab04-train-t75a | training input, 40 tasks | pending | T75 | terminal archival, no later than upload + 4 hours | planned |
| fsi-lab04-validation-t75a | validation input, 10 tasks | pending | T75 | terminal archival, no later than upload + 4 hours | planned |
| fsi-lab04-tuned-t75a-<sku> | tuned deployment | pending | T75 | creation + 1 hour, or immediately after scoring | conditional on usable model |

The independent BuildCoordinator five-minute guard cancels only the exact journalled
job and enforces the owned deployment expiry. A separate continuous durable
watchdog supplements it. Cleanup receipts reconcile each planned row with
actual resources (plan (internal build note omitted)).

## T75 actual resources, 11 December 2026

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-70590caf86b2422da1d93557efe6fe5e | file | 2026-12-11T19:12:21+00:00 | T75 | 2026-12-11T23:12:21.892064+00:00 | deleted |
| file-e3b10075d145416fa52f179afda80f6d | file | 2026-12-11T19:12:29+00:00 | T75 | 2026-12-11T23:12:29.845160+00:00 | deleted |
| ftjob-01027c3d0dd14a3eadbc219497c7cf3a | job | 2026-12-11T19:12:38+00:00 | T75 | 2026-12-11T22:12:37+00:00 | failed at 2026-12-11T19:43:09Z; history retained, no model |


## T75 corrective retry planned resources, Q34

Logged before creation. Owner T75, isolated run `t75-retry1`. First-run inputs are deleted and its terminal history remains.

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-lab04-rft-t75-retry1 (suffix) | Developer RFT job | pending | T75 | creation + 3 hours, cancel requested +170 minutes | authorized once, pending |
| t75-retry1 train and validation uploads | exact run input files | pending | T75 | terminal archive, upload + 4 hours latest | pending |
| fsi-lab04-tuned-t75-retry1a-<sku> | tuned deployment | pending | T75 | creation + 1 hour or immediately after scoring | conditional on final model |
| file-6ee10966e50441148b178af6f9f219e5 | file | 2026-12-11T20:08:32+00:00 | T75 | 2026-12-12T00:08:32.180385+00:00 | deleted |
| file-8e2f24db806e42f1b96f21d717983f66 | file | 2026-12-11T20:08:39+00:00 | T75 | 2026-12-12T00:08:39.154554+00:00 | deleted |
| ftjob-e2c79e98a86149efbf52a1795260b782 | job | 2026-12-11T20:08:48+00:00 | T75 | 2026-12-11T23:08:47+00:00 | succeeded at 2026-12-11T21:54:37Z; terminal history retained |

The rows above record local receipt times; the service creation timestamp for
the retry job is **20:08:47 UTC**. The planned suffix and inputs are fulfilled
by those exact IDs. Cancel at **22:58:47 UTC**, then confirm terminal state by
the absolute bound. Archive before removing these two inputs. No tuned
deployment exists at admission ([submission](lab04/t75-retry1/training-submit.json),
[guards](lab04/t75-retry1/guard-monitor-registration.json)).


| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-lab04-tuned-t75-retry1a-globalstandard | deployment | 2026-12-12T00:03:40+00:00 | T75 | 2026-12-12T01:03:40.326331+00:00 | deleted |


### T75 terminal reconciliation, 12 December 2026 UTC

The corrected job succeeded at 21:54:37 UTC on 11 December, before the
three-hour training bound. Its tuned deployment
`fsi-lab04-tuned-t75-retry1a-globalstandard` was created at 00:03:40 UTC and
confirmed absent by GET plus complete inventory at 00:09:31 UTC on 12 December.
It carried `workshop=fsi-ft` and owner T75. No T75 paid hosting remains
([serving receipt](lab04/t75-retry1/serving-outcome.json)).

Both input uploads were archived, then deleted and confirmed absent at
00:10:49 and 00:10:52 UTC. Their original delete-by times were missed by
136.819615 and 132.845446 seconds respectively after the interrupted J614
finalizer left a stale lock. Those deadlines are preserved, not rewritten.
The stopped workers were checked before the exact stale lock was archived.
J648 completed serving and deletion, then correctly refused to start archival
past its stage deadline. J658 performed only verified archival/deletion and
offline reporting; no training, deployment or inference was replayed
([lock reconciliation](lab04/t75-retry1/finalizer-lock-reconciliation.json),
[preserved J648 journal](lab04/t75-retry1/completion-attempt-J648.json),
[recovery audit](lab04/t75-retry1/recovery-audit.json)).

The service-created result file `file-aeafddd8a1534c4496b6d337eea9781c`
was also archived and deleted, with absence confirmed at 00:10:54 UTC.
Terminal job history, the final model and three checkpoint assets remain:
no verified safe model/checkpoint deletion API is established by this run.
They are retained model assets, with no owned deployment left running
([archive and retention](lab04/t75-retry1/artifact-archive.json),
[exact file cleanup](lab04/t75-retry1/artifact-cleanup.json)).


## T78 round-2 SFT pilots

These are the six initial build-A pilot jobs and their four shared uploads.
T78 owns them. A job's delete-by is its fixed cancellation deadline, measured
from service creation: 24 hours for queueing plus the rounded-up conservative
training-token estimate at 1 million tokens/hour, capped at 48 hours. The
independent guard enforces that deadline. A deadline cancellation is an
operational interruption and blocks selection until disposition; it is not a
failed model candidate ([policy](../labs/round2/training_deadline.py),
[guard](../labs/round2/guard.py)).

Each immutable `round2/training/<candidate>/lifecycle.json` preserves the
prior admission hashes and old eight-hour deadline. Shared input files are
retained until one hour after the latest dependent job deadline. T78 must
archive and verify required evidence, then delete its exact uploaded files
before those deadlines. The training guard does not itself delete files.
Terminal training jobs retain their history rather than being treated as
live paid serving. Temporary pilot deployments have separate two-hour
lifetimes and exact-owned cleanup receipts.

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-1a74e91345ad4a3bad82e13e9d2c492c | file | 2026-12-12T00:19:51+00:00 | T78 | 2026-12-13T15:23:20+00:00 | active |
| file-8d316c1e0c8242d29ef0106dea252466 | file | 2026-12-12T00:19:57+00:00 | T78 | 2026-12-13T15:23:20+00:00 | active |
| ftjob-997672a2b1e443c58da05de6f7f658a0 | job | 2026-12-12T00:20:06+00:00 | T78 | 2026-12-13T05:20:04+00:00 | terminal |
| ftjob-5a6bc7bf8c7241229f5ccb4a73fb7a59 | job | 2026-12-12T00:22:53+00:00 | T78 | 2026-12-13T09:22:52+00:00 | terminal |
| ftjob-f3fc7ad4360b4e7b8a25c8ca9ba41fc9 | job | 2026-12-12T00:23:22+00:00 | T78 | 2026-12-13T14:23:20+00:00 | terminal |
| file-153cb32e2c5a45e1b9eb7dfe86c6b34b | file | 2026-12-12T00:25:13+00:00 | T78 | 2026-12-13T23:29:50+00:00 | active |
| file-faaa2299e7b243e3b7c7ae19b68576f4 | file | 2026-12-12T00:25:20+00:00 | T78 | 2026-12-13T23:29:50+00:00 | active |
| ftjob-73f8b2f55e0f4097a34ff620e52a8537 | job | 2026-12-12T00:25:30+00:00 | T78 | 2026-12-13T08:25:28+00:00 | terminal |
| ftjob-a0a5ea2c53df484788f06950d6d5a005 | job | 2026-12-12T00:27:58+00:00 | T78 | 2026-12-13T15:27:56+00:00 | terminal |
| ftjob-1d4a320648e4448cb208370d0aa8312f | job | 2026-12-12T00:29:52+00:00 | T78 | 2026-12-13T22:29:50+00:00 | terminal |
| fsi-r2-a-extract-e2-78a1 | deployment | 2026-12-12T01:18:51+00:00 | T78 | 2026-12-12T03:18:51.475094+00:00 | deleted |

Worker recovery at 02:00 UTC on 12 December: J690, J691, J702 and J703 were
lost at 01:27:10 UTC. Replacement J704 guards the same admitted training
jobs; J706 checks temporary deployment cleanup; J707 collects existing
training results; J708 resumes A2 validation. No deployment or training
incarnation was recreated by these restarts. The A2 delete-by time above
remains binding. The five-minute `t78-round2-safety` monitor is the separate
fallback. Worker status is time-dependent; inspect current BuildCoordinator job
records and the [safety receipt](round2/scheduled-safety.json) before reuse.

At 02:10 UTC the owner had replaced J704/J706/J707 with watcher-launched
J716/J717/J714 respectively. The new jobs have no supervised owner run.
Their [launch receipts](round2/worker-launch/) preserve exact operations and
explicitly leave survival after owner exit unverified. A2 J708 remains the
one supervised validation worker; finish it before queue handoff.

Collector J714 ended with a connection error at 02:10:48 UTC. After bounded
GET-only retry tests passed, a distinct watcher operation launched J722 at
02:17:42 UTC. This read-only restart created no cloud resource and renewed
no deadline ([operation receipt](round2/worker-launch/t78-collector-20261212b.json)).


| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-r2-a-extract-e1-78a1 | deployment | 2026-12-12T03:21:26+00:00 | T78 | 2026-12-12T05:21:25.974193+00:00 | deleted |
| fsi-r2-b-code-e1-78a1 | deployment | 2026-12-12T04:41:30+00:00 | T78 | 2026-12-12T06:41:30.092827+00:00 | deleted |
| file-8ba8336d0b6444c69255ca4fcbcc2dcb | file | 2026-12-12T05:44:41+00:00 | T79 | 2026-12-12T10:44:37+00:00 | deleted |
| file-7860fb02251d40fe8584afd4685bd04f | file | 2026-12-12T05:44:47+00:00 | T79 | 2026-12-12T10:44:37+00:00 | deleted |
| ftjob-9f127eae92f74d36a4425bb1be597ceb | job | 2026-12-12T05:44:55+00:00 | T79 | 2026-12-12T10:44:37+00:00 | cancelled |
| fsi-r2-b-code-e2-78a1 | deployment | 2026-12-12T05:53:04+00:00 | T78 | 2026-12-12T07:53:04.850340+00:00 | deleted |
| fsi-lab01-r3base-82a | managed_compute_deployment | 2026-12-12T06:55:13+00:00 | T82 | 2026-12-12T08:54:54.318794+00:00 | deleted |
| fsi-r2-b-code-e3-78a1 | deployment | 2026-12-12T07:01:38+00:00 | T78 | 2026-12-12T09:01:38.297042+00:00 | deleted |
| file-dfdcd8153eeb485c8db5666704054b76 | file | 2026-12-12T20:56:27+00:00 | T79 | 2026-12-13T02:55:50+00:00 | deleted |
| file-e7ce6e70a3f1468c82a519d5ccaaf0e2 | file | 2026-12-12T20:56:34+00:00 | T79 | 2026-12-13T02:55:50+00:00 | deleted |
| ftjob-2f47b3214d1e41bca8c442e539b08f67 | job | 2026-12-12T20:56:45+00:00 | T79 | 2026-12-13T02:55:50+00:00 | cancelled |


## T35 round-1 retention correction, 12 December 2026

Historical checkpoint. The deployment claim was released later that evening;
see [completed cleanup](#t35-completed-deployment-cleanup-13-december-2026).

All four original Lab 1 and Lab 2 deployments were present in exact-name GETs
at 22:13 to 22:14 UTC. All 44 identity checks passed, including account,
creation, model, SKU and workshop tag. The 20 original deployment, readiness,
handoff and training receipt hashes remained unchanged
([observation](lab01/t35/inventory-20261212.json)).

Their original 12 December 13:11 to 13:25 UTC deadlines were missed. They
remain recorded in the observation and [original retention receipt](lab01/terminal-retention.json).
T72, T73, T8 and T9 are approved, but the current T78 plan (internal build note omitted)
still explicitly claims all four round-1 comparators until a lead-approved
swap. No release was recorded. The forward correction recorded now names T78
as consumer and T35 as cleanup owner. Each current deadline above is exactly
24 hours after its original deadline. This does not backdate approval or
conceal the overdue interval. Lead question Q48 was unanswered when recorded.

T35 rechecks at **13 December 12:30 UTC**, before the earliest 13:11:43 UTC
deadline, or sooner upon release. Delete only after a fresh account, creation,
model and tag match; save the deletion response and confirmed absence. Never
recreate an absent resource. No cloud resource was changed by this correction.
The [hosting estimate](SPEND.md#t35-round-1-retention-correction-12-december-2026)
covers this bounded interval. No further renewal is implied.

Training inputs and results remain under the existing **13 December
13:27:07 UTC** audit window. Before removing them, verify terminal jobs,
saved telemetry and independently reviewed local artifact hashes. Preserve
all local evidence and original receipts
([audit retention](lab01/terminal-retention.json)).


| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-7d0c5df4987d4d5f9fc2409a382688ed | file | 2026-12-12T23:11:38+00:00 | T79 | 2026-12-13T05:11:07+00:00 | deleted |
| file-7ba82e6963614f0687b802b7076bb025 | file | 2026-12-12T23:11:45+00:00 | T79 | 2026-12-13T05:11:07+00:00 | deleted |
| ftjob-c78e2a27dc984cc8be20a302752ae446 | job | 2026-12-12T23:11:54+00:00 | T79 | 2026-12-13T05:11:07+00:00 | cancelled |
| fsi-lab04-maithink-79c | deployment | 2026-12-12T23:31:11+00:00 | T79 | 2026-12-13T05:30:42+00:00 | deleted |
| file-531c3bbbf12c4ffa9cfb2ea13139d992 | file | 2026-12-13T02:03:23+00:00 | T79 | 2026-12-13T08:02:53+00:00 | deleted |
| file-c7815dc9f0094d048b4a11caf8eefe20 | file | 2026-12-13T02:03:30+00:00 | T79 | 2026-12-13T08:02:53+00:00 | deleted |
| fsi-lab04-maithink-79d | deployment | 2026-12-13T02:03:37+00:00 | T79 | 2026-12-13T08:02:49+00:00 | deleted |
| ftjob-64fcfa94040f4820a414a0506ac2a3c5 | job | 2026-12-13T02:03:39+00:00 | T79 | 2026-12-13T08:02:53+00:00 | cancelled |
| fsi-r2-a-extract-e3-78a1 | deployment | 2026-12-13T04:09:23+00:00 | T78 | 2026-12-13T06:09:23.867792+00:00 | deleted |
| fsi-lab00-r2-base-o20a | managed_compute_deployment | 2026-12-13T04:13:10+00:00 | T78 | 2026-12-13T06:13:10.430705+00:00 | deleted |
| fsi-r2-b-code-o20a | deployment | 2026-12-13T04:13:28.6946698Z | T78 | 2026-12-13T06:13:19.830307+00:00 | deleted |
| file-7d5f2a66b6bd4fad9b5dd646e44a9f8a | file | 2026-12-13T04:50:51+00:00 | T79 | 2026-12-14T20:50:42+00:00 | deleted |
| file-d6b0e7b2aa3448debde351e70ef00635 | file | 2026-12-13T04:50:59+00:00 | T79 | 2026-12-14T20:50:42+00:00 | deleted |
| ftjob-1418667cd2984c53b972db75bb7d26c3 | job | 2026-12-13T04:51:08+00:00 | T79 | 2026-12-14T20:50:42+00:00 | cancelled 2026-12-14T06:18:36Z (O32 stall rule; [receipt](lab04/t79/main1/cancel.json)) |
| fsi-r2-a-extract-o20a | deployment | 2026-12-13T05:08:58+00:00 | T78 | 2026-12-13T07:08:58.086636+00:00 | deleted |
| fsi-lab01-r3base-82b | managed_compute_deployment | 2026-12-13T08:55:00+00:00 | T82 | 2026-12-13T10:54:43.878782+00:00 | deleted |

## T35 completed deployment cleanup, 13 December 2026

All four original Lab 1 and Lab 2 deployments are **deleted**. J1034 verified
24 current identity checks and accepted one exact DELETE per name. Its
subsequent GETs returned generic `NotFound`, so it correctly stopped short of
claiming absence. J1036 then obtained two exact missing responses per name,
bracketed by successful identity checks on the same parent account. Confirmed
absence was recorded at **2026-12-13T12:57:01.164984+00:00**. No unrelated deployment inventory or
repeat DELETE was needed ([deletion journal](lab01/t35/cleanup-20261213.json),
[absence proof](lab01/t35/absence-20261213.json)).

Lead decision Q48 released the deployments at 12 December 22:49:17 UTC.
The time-only wait failed to wake on that answer. T35 resumed at 13 December
12:45 UTC and acted on the release. This delay is a lifecycle failure, not
new consumer authorization. The original deadlines and the later bounded
deadlines remain in the receipts; no deadline was renewed. The final
[hosting reconciliation](SPEND.md#t35-completed-deployment-cleanup-13-december-2026)
includes the release-to-confirmation interval.

The four fine-tuned models remain retained for T78 under Q48. No model,
training input, result file or local evidence was deleted. A future frozen
evaluation must create a new consumer-owned deployment with a new name and
delete-by time; T35 never recreates a missing deployment
(consumer plan (internal build note omitted)).

| Retained model ID | Owner | Disposition |
|---|---|---|
| `gpt-oss-20b-11.ft-4d63dc794f604600bcf5871f126ac20a-fsi-lab01-a-extract-6a01` | T78 | Retained model artifact; original hosting deployment deleted; no model deletion authorized |
| `gpt-oss-20b-11.ft-19daead453bb447cb7eb132a94034f49-fsi-lab02-a-code-6a01` | T78 | Retained model artifact; original hosting deployment deleted; no model deletion authorized |
| `gpt-oss-20b-11.ft-52e2ec6b722a4277ab8a9c2fbfabedee-fsi-lab01-b-extract-6a01` | T78 | Retained model artifact; original hosting deployment deleted; no model deletion authorized |
| `gpt-oss-20b-11.ft-dd72bef27ddf4418b98e129bc281833a-fsi-lab02-b-code-6a01` | T78 | Retained model artifact; original hosting deployment deleted; no model deletion authorized |

The 12 remote input/result files remain audit-retained under Q48. Their
earliest audit-removal time, 13 December 13:27:07 UTC, is a minimum retention
gate, not permission to delete them automatically. Q72 asks the lead to
confirm this preservation disposition; no answer is inferred. The
[independent local audit](lab01/t35/independent-audit-20261213.json) verified
eight input hashes, four result hashes and four terminal training bindings.
All 20 original receipt hashes remain unchanged. Any later artifact cleanup
must be explicitly scoped and preserve the models and all local evidence.

The cleanup and absence-runner sources were committed before their live
operations. Seven destructive
boundary tests and eleven separate absence-boundary checks passed. The
delegated audit is supporting evidence, not a formal reviewer approval
([sources](lab01/t35/sources/README.md),
[absence checks](lab01/t35/absence-source-checks.json)).

Sources: [original retention](lab01/terminal-retention.json),
[deletion journal](lab01/t35/cleanup-20261213.json),
[absence proof](lab01/t35/absence-20261213.json),
[local hash audit](lab01/t35/independent-audit-20261213.json).


| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-bc4dd04a1be8478aad0c61d721e03fcb | file | 2026-12-13T17:15:21+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-a802c836c3f042b399518a3d0f68caa0 | file | 2026-12-13T17:15:30+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| ftjob-420f0f7f3858467ba26eab064603f208 | job | 2026-12-13T17:15:40+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-da548fa00e9943d48d7a1810f61c93cd | job | 2026-12-13T17:16:21+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-7fbd617969ff4d8392df46599b467b86 | job | 2026-12-13T17:17:24+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| file-eec427875b1d4e1694c49f7d9e664021 | file | 2026-12-13T17:18:16+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-8cc029c91f65465fb253eafcf8f5b5bf | file | 2026-12-13T17:18:34+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| ftjob-a6ac8ce7f561438cba436f0c7cf718be | job | 2026-12-13T17:18:43+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-f3472cef15424e05af7257a34268f92f | job | 2026-12-13T17:19:22+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-c20f69768785475ba071ad02634c8df6 | job | 2026-12-13T17:19:55+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| file-04da3113adaf4611bc3a34a53dd38544 | file | 2026-12-13T17:21:18+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-f45a50c089f643bca0d2c55fd483bf1d | file | 2026-12-13T17:21:26+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| ftjob-8d7f15f929fb460c8ac694a8bc00d555 | job | 2026-12-13T17:21:36+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-34a6d308c642494dbec2e069fd2d2727 | job | 2026-12-13T17:22:41+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-c8bbb1925a2d4b2580614d3de54c0827 | job | 2026-12-13T17:23:33+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| file-b9a1558209054d24aa69e4d237030d30 | file | 2026-12-13T17:24:16+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-bc2a1d86c7bf4038be64d020b6d47392 | file | 2026-12-13T17:24:24+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| ftjob-9215636e2993471397f20ac64562c66a | job | 2026-12-13T17:24:32+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-946ec73b183e4a52863e68c26e477746 | job | 2026-12-13T17:24:51+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-854c5a7b3b84426dbe7967212470b3b5 | job | 2026-12-13T17:25:12+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| file-3a0c8581ac9e4bea834d0199fb72f972 | file | 2026-12-13T17:53:32+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-52ee02efc0b545378bb0a4d3e544b87a | file | 2026-12-13T18:13:03+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-ac49ec2a9c96490fb55c455dd19ba612 | file | 2026-12-13T18:21:18+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-b283ab88e4464d959e166228e418dcc4 | file | 2026-12-13T18:21:27+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| ftjob-6f2e601cea3c4ce5b72c6b83b5ebb9b3 | job | 2026-12-13T18:21:36+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-99c339127db74a79b6fd1241bc0da787 | job | 2026-12-13T18:22:14+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-cec16fd730224cb5b84b38b97de64ffb | job | 2026-12-13T18:23:03+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| file-3e1a4733789c411182bb56fef9b9f0ff | file | 2026-12-13T18:47:28+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-872c848ea1cb4401aaa5e97768192e5f | file | 2026-12-13T19:09:16+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |



| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
| --- | --- | --- | --- | --- | --- |
| round3-training-secondary | AIServices account (S0) | 2026-12-13T20:08:42+00:00 | T83 | 2026-12-21T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown: project deleted, account deleted 09:18Z and purged 09:27Z, then no account, soft-deleted account or role assignment at its scope remained (evidence/v2/t97/teardown.json) |
| round3-training-secondary-project | Foundry child project | 2026-12-13T21:49:43+00:00 | T83 | 2026-12-21T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown: project deleted, account deleted 09:18Z and purged 09:27Z, then no account, soft-deleted account or role assignment at its scope remained (evidence/v2/t97/teardown.json) |
| round3-training-secondary-access | scoped data-role assignment | 2026-12-13T21:51:09+00:00 | T83 | 2026-12-21T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown: project deleted, account deleted 09:18Z and purged 09:27Z, then no account, soft-deleted account or role assignment at its scope remained (evidence/v2/t97/teardown.json) |

Q80 secondary account alias only. Exact identity and cleanup target remain in the ignored `.env.round3-secondary`. [Provisioning and readiness receipt](round3/secondary-capacity/provisioning.json) confirms the account and child project succeeded, Entra-only access, scoped data access and a successful training-list GET at 2026-12-13 21:52 UTC. No training or serving deployment was created during provisioning. Delete the exact owned account after T83 releases it, by the date above.




## T83 training artifacts

These rows track result files and recovery admissions. Use the candidate admission or terminal receipt to identify its exact resource binding; original and additional recovery resources have distinct account hashes.

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-5be6cd725a8941f8b20e427ed12ee9f6 | file | 2026-12-13T20:02:15+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-a194dc24af5247b7a8fb12aa0330c8fa | file | 2026-12-13T20:03:31+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-90a0144b17f242248cc0915cbb53d255 | file | 2026-12-13T20:35:09+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-9713bd2287c64885acbc20b4a8e7d818 | file | 2026-12-13T20:54:02+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-61b63d3965e54da7a83487c36f456436 | file | 2026-12-13T21:29:07+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-6e961e98d99245b9ae3ca13e7f432fa7 | file | 2026-12-13T21:54:43+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-1c0c98c16c83474489bab738161230a3 | file | 2026-12-13T22:03:38+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-e220fe62d0aa40e386784ef922a022dd | file | 2026-12-13T22:03:49+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| ftjob-1026c384267144db9190a04bdb853376 | job | 2026-12-13T22:04:56+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| file-56c0aaae9fe8478ebe98b9a5a2d79d9b | file | 2026-12-13T22:09:55+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-741fdbb998584acba314d62ce0966fc8 | file | 2026-12-13T22:10:15+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| ftjob-36e6eb9ce3dd4e9d8fa25ecb76c29c10 | job | 2026-12-13T22:11:53+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| file-1d6f6d03f4b34eeeb158f2714fd27075 | file | 2026-12-13T22:23:10+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-f9f764080ca947718328456ce20886b4 | file | 2026-12-13T22:23:21+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| ftjob-060b93a593a44297a33dfa1cb2e31370 | job | 2026-12-13T22:24:22+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| file-f0e7501028ef44b789c4ce41858408da | file | 2026-12-14T04:21:24+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-060b93a593a44297a33dfa1cb2e31370-fsi-r3-b-extract-e1-lr03-bs1-83q80 | fine-tuned model | 2026-12-14T04:21:24+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-2 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-511396b5c0994c39b0eef4ae01b52afd | file | 2026-12-13T22:48:09+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-8339d7a3e54545b19b2e1e81a70cd33d | file | 2026-12-13T22:48:36+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| file-13c0a9dd05f44ac0944ab1642abb3a4f | file | 2026-12-13T22:52:37+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| gpt-oss-20b-11.ft-1026c384267144db9190a04bdb853376-fsi-r3-a-code-e1-lr03-bs1-83q80 | fine-tuned model | 2026-12-13T23:42:18+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-2 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |
| ftjob-da47d7615c52452a856fbba1780f2b7f | job | 2026-12-14T00:20:38+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-471bb9edbbad4fcfbbc29d3d6ba2421b | job | 2026-12-14T00:22:06+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-7d1d06e77214445aa171d41d9f2a4767 | job | 2026-12-14T00:23:05+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-94d9ec30dc5840d4a275ce12347f2b0c | job | 2026-12-14T00:25:26+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-c290f0f8bd2f4135b53fdb8b0ef8af79 | job | 2026-12-14T00:26:18+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |
| ftjob-6b0572dc4c9c4cbe9025de05fef0aff2 | job | 2026-12-14T00:27:21+00:00 | T83 | 2026-12-20T19:30:00+00:00 | terminal |

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-b2c00c4cb8134c428f2266b943112092 | file | 2026-12-14T00:42:24+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-6f2e601cea3c4ce5b72c6b83b5ebb9b3-fsi-r3-a-extract-e1-lr03-bs1-83r1 | fine-tuned model | 2026-12-14T00:42:24+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-1 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |
| fsi-r3-a-extract-e1-bs1-83v1 | deployment | 2026-12-14T01:31:56+00:00 | T83 | 2026-12-14T05:31:56.119694+00:00 | deleted |
| fsi-r3-a-code-e1-bs1-83v1 | deployment | 2026-12-14T01:32:09+00:00 | T83 | 2026-12-14T05:32:09.748719+00:00 | deleted |

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-4ca9afa84601453296bdf16f70139329 | file | 2026-12-14T03:38:26+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-99c339127db74a79b6fd1241bc0da787-fsi-r3-a-extract-e2-lr03-bs1-83r1 | fine-tuned model | 2026-12-14T03:38:26+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-1 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| file-2e163f641c104707a8bfafdc40407cd2 | file | 2026-12-14T03:42:27+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-36e6eb9ce3dd4e9d8fa25ecb76c29c10-fsi-r3-b-code-e1-lr03-bs1-83q80 | fine-tuned model | 2026-12-14T03:42:27+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-2 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |
| fsi-r3-a-extract-e2-bs1-83v1 | deployment | 2026-12-14T04:04:05+00:00 | T83 | 2026-12-14T08:04:05.071562+00:00 | deleted |
| fsi-r3-b-code-e1-bs1-83v1 | deployment | 2026-12-14T04:04:09+00:00 | T83 | 2026-12-14T08:04:09.799417+00:00 | deleted |
| file-1ddfc83e1013420fbed115c5386e9ba4 | file | 2026-12-14T08:17:37+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-da47d7615c52452a856fbba1780f2b7f-fsi-r3-b-extract-e2-lr03-bs1-83q80 | fine-tuned model | 2026-12-14T08:17:37+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-2 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |
| file-0702b42418b3447ab200dd15076fd3c7 | file | 2026-12-14T09:38:42+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-471bb9edbbad4fcfbbc29d3d6ba2421b-fsi-r3-a-code-e2-lr03-bs1-83q80 | fine-tuned model | 2026-12-14T09:38:42+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-2 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |
| file-d6633a4ab58b45d3be82c60443968116 | file | 2026-12-14T11:18:51+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-7d1d06e77214445aa171d41d9f2a4767-fsi-r3-b-code-e2-lr03-bs1-83q80 | fine-tuned model | 2026-12-14T11:18:51+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-2 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |
| file-97fc10a753f84a768b86c4394fe234b6 | file | 2026-12-14T13:08:34+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-94d9ec30dc5840d4a275ce12347f2b0c-fsi-r3-a-code-e3-lr03-bs1-83q80 | fine-tuned model | 2026-12-14T13:08:34+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-2 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |
| file-93a4307179784a388664f8b563d7b2e4 | file | 2026-12-14T18:14:28+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-6b0572dc4c9c4cbe9025de05fef0aff2-fsi-r3-b-code-e3-lr03-bs1-83q80 | fine-tuned model | 2026-12-14T18:14:28+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-2 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |
| file-bd1693ab2be14b8382ee706c8072f347 | file | 2026-12-14T16:04:42+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-c290f0f8bd2f4135b53fdb8b0ef8af79-fsi-r3-b-extract-e3-lr03-bs1-83q80 | fine-tuned model | 2026-12-14T16:04:42+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-2 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |

## T87: V2 HC-1 verification spike, 14 December 2026

Logged 2026-12-14T04:23:43+00:00 before creation. The target is created with the Python SDK
(azure-mgmt-cognitiveservices 15.1.0b1), one adapter with the SDK and one with the preview
Azure CLI. Adapter sources are T41's retained registered LoRA models (no new training job).
A durable guard deletes adapters first, then the target, at target creation + 100 minutes
([HC-1 evidence](v2/hc1/)).

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-hc1-lora-87a | managed_compute_deployment (LoRA target, 2 x H100, GlobalManagedCompute; requested tag workshop=fsi-ft was not kept by the service) | 2026-12-14T04:24:54Z | T87 | 2026-12-14T06:04:54Z (creation + 100 min; guard monitor M8) | deleted, absence confirmed 2026-12-14T05:31:59Z by run job J1205 ([receipt](v2/hc1/run.json)) |
| fsi-hc1-sdk-87a | adapter_deployment (source `model_381d4bf8-10`, SDK; adapters take no tags) | 2026-12-14T04:48:08Z | T87 | with its target; deleted first | deleted, absence confirmed 2026-12-14T05:30:11Z by run job J1205 |
| fsi-hc1-cli-87a | adapter_deployment (source `model_381d4bf8-5`, Azure CLI; adapters take no tags) | 2026-12-14T04:49:44Z (requested) | T87 | with its target; deleted first | deleted, absence confirmed 2026-12-14T05:28:54Z by run job J1205 |
| fsi-hc1-oss120-gs-87a | deployment (untuned gpt-oss-120b, serverless GlobalStandard, capacity 1; availability check) | 2026-12-14T04:51:19Z | T87 | immediately after one call | deleted, absence confirmed 2026-12-14T04:52:11Z ([receipt](v2/hc1/serverless-gpt-oss-120b.json)) |
| ftjob-2a35c4b6a10c41979ba288781d08f78f | fine-tuning job (MAI-Code-1.1-Flash RFT with tools and a string_check grader, Developer tier; access probe, run job J1235) | 2026-12-14T05:57:36Z | T87 | cancel before training | cancelled 2026-12-14T06:01:47Z, final state confirmed ([receipt](v2/hc1/agentic-rft.json)) |
| ftjob-523c3b0871ad4632a27a7f508b57981a | fine-tuning job (gpt-oss-120b RFT with tools and a string_check grader, Global, project route; access probe, run job J1238) | 2026-12-14T06:18:37Z | T87 | cancel before training | cancelled 2026-12-14T06:22:51Z, final state confirmed ([receipt](v2/hc1/agentic-rft-gpt-oss-120b-project.json)) |
| hc1-agentic-87-train.jsonl, hc1-agentic-87-val.jsonl | uploaded fine-tuning files (10 + 10 synthetic rows, one pair per probe run) | 2026-12-14T05:57Z to 06:18Z | T87 | end of each probe run | deleted by each run; a validation upload at about 06:11Z returned HTTP 500, and a final listing at 06:27Z found no hc1-agentic-87 file left on either route |
| hc1-agentic-87-train.jsonl, hc1-agentic-87-val.jsonl (F660 rerun) | uploaded fine-tuning files, account route, run job J1316; its tool-using RFT submission was refused (HTTP 400) and created no job | 2026-12-14T14:07Z | T87 | end of the run | deleted by the run at 2026-12-14T14:07:47Z ([receipt](v2/hc1/agentic-rft-gpt-oss-120b-openai-foundry-token.json)) |
| fsi-hc1-optmodel-87b | deployment (gpt-5.4 `2026-03-05`, GlobalStandard, capacity 100; Agent Optimizer optimization model for F662; tags workshop=fsi-ft, owner=T87 set through ARM) | 2026-12-14T14:09:49Z | T87 | 2026-12-14T16:00Z (after the optimizer probe) | deleted, absence confirmed 2026-12-14T14:38:59Z by run job J1325 and again by a deployment list at 14:39:57Z ([receipt](v2/hc1/agent-optimizer-hosted.json) `cleanup`) |
| fsi-hc1-agentmodel-87b | deployment (gpt-5.4-mini `2026-03-17`, GlobalStandard, capacity 100; the hosted agent's model and the optimizer's eval model; tags workshop=fsi-ft, owner=T87) | 2026-12-14T14:09:57Z | T87 | 2026-12-14T16:00Z (after the optimizer probe) | deleted, absence confirmed 2026-12-14T14:38:58Z by run job J1325 and again at 14:39:57Z |
| fsi-hc1-optagent-87b | hosted agent (Microsoft sample `optimization-customer-support`, Python code deploy, Responses protocol; `azd deploy`, run job J1321; version 2 at about 14:23Z set `MODEL_DEPLOYMENT_NAME`; the optimizer added a draft candidate version) | 2026-12-14T14:17:17Z | T87 | 2026-12-14T16:00Z (after the optimizer probe) | deleted with all versions and sessions (DELETE with force=true, HTTP 200) at 2026-12-14T14:38:50Z; GET returned 404 at 14:38:53Z and the agent list was empty at 14:39:57Z |
| file-04edefef411d4deb90f6c1ed73091f39 | file | 2026-12-14T06:21:34+00:00 | T79 | 2026-12-15T14:20:38+00:00 | deleted |
| file-ef8e5d3826e346aab86e80184982fb9e | file | 2026-12-14T06:21:43+00:00 | T79 | 2026-12-15T14:20:38+00:00 | deleted |
| ftjob-c174e6c485c24513876ac8aa07a75220 | job | 2026-12-14T06:21:44+00:00 | T79 | 2026-12-15T14:20:38+00:00 | terminal |
| file-fcf7351d2b8a46099fc41187f2e5eb06 | file | 2026-12-14T06:23:16+00:00 | T83 | 2026-12-20T19:30:00+00:00 | active |
| gpt-oss-20b-11.ft-cec16fd730224cb5b84b38b97de64ffb-fsi-r3-a-extract-e3-lr03-bs1-83r1 | fine-tuned model | 2026-12-14T06:23:16+00:00 | T83 | 2026-12-20T19:30:00+00:00 | deleted 2026-12-17 by T97 teardown on ACC-1 (fine-tuning job DELETE, then model GET 404; evidence/v2/t97/teardown.json) |
| fsi-r3-b-extract-e1-bs1-83v1 | deployment | 2026-12-14T07:06:10+00:00 | T83 | 2026-12-14T11:06:10.847372+00:00 | deleted |


## T83 validation hosting

| name | type | created | owner task | delete by | status |
|---|---|---|---|---|---|
| fsi-r3-a-extract-e3-bs1-83v1 | deployment | 2026-12-14T08:51:47+00:00 | T83 | 2026-12-14T12:51:47.251358+00:00 | deleted |
| fsi-r3-measure-a-code-e1-resume2 | deployment | 2026-12-14T09:24:55+00:00 | T83 | 2026-12-15T03:24:55.168433+00:00 | deleted |
| fsi-r3-measure-a-extract-e1-resume2 | deployment | 2026-12-14T09:25:01+00:00 | T83 | 2026-12-15T03:25:00.620053+00:00 | deleted |
| fsi-r3-a-code-e2-bs1-83v1 | deployment | 2026-12-14T12:08:16+00:00 | T83 | 2026-12-14T16:08:16.452533+00:00 | deleted |
| fsi-r3-b-extract-e2-bs1-83v1 | deployment | 2026-12-14T12:08:19+00:00 | T83 | 2026-12-14T16:08:19.900854+00:00 | deleted |
| fsi-hc2-lora-88a | managed_compute_deployment | 2026-12-14T15:10:20+00:00 | T88 | 2026-12-14T16:50:10+00:00 | deleted |
| fsi-r3-measure-a-extract-e2-cont1 | deployment | 2026-12-14T15:13:19+00:00 | T83 | 2026-12-15T09:13:19.313050+00:00 | deleted |
| fsi-r3-measure-b-extract-e1-cont1 | deployment | 2026-12-14T15:13:44+00:00 | T83 | 2026-12-15T09:13:44.076509+00:00 | deleted |
| fsi-hc2-rft10-88a | adapter_deployment | 2026-12-14T15:33:08+00:00 | T88 | 2026-12-14T16:50:10+00:00 | deleted |
| fsi-hc2-rft5-88a | adapter_deployment | 2026-12-14T15:34:40+00:00 | T88 | 2026-12-14T16:50:10+00:00 | deleted |
| fsi-r3-measure-a-extract-e3-cont1 | deployment | 2026-12-14T16:22:25+00:00 | T83 | 2026-12-15T10:22:23.455112+00:00 | deleted |
| fsi-r3-measure-b-code-e1-cont1 | deployment | 2026-12-14T16:22:10+00:00 | T83 | 2026-12-15T10:22:09.467161+00:00 | deleted |
| fsi-r3-measure-a-extract-e2-cont2 | deployment | 2026-12-14T20:23:50+00:00 | T83 | 2026-12-15T14:23:49.618442+00:00 | deleted |
| fsi-r3-measure-b-extract-e1-cont2 | deployment | 2026-12-14T20:24:00+00:00 | T83 | 2026-12-15T14:23:58.464546+00:00 | deleted |
| fsi-r3-measure-a-extract-e2-cont3 | deployment | 2026-12-15T06:58:36+00:00 | T83 | 2026-12-16T00:58:33.854011+00:00 | deleted |
| fsi-r3-measure-b-extract-e1-cont3 | deployment | 2026-12-15T06:58:47+00:00 | T83 | 2026-12-16T00:58:46.761466+00:00 | deleted |
| fsi-r3-measure-b-code-e1-cont2 | deployment | 2026-12-15T10:00:48+00:00 | T83 | 2026-12-16T04:00:42.736668+00:00 | deleted |
| fsi-r3-measure-a-extract-e3-cont2 | deployment | 2026-12-15T10:02:30+00:00 | T83 | 2026-12-16T04:02:22.250761+00:00 | deleted |


## T101 MAI-1 notebook run

Logged before creation (2026-12-14T16:38:24Z). Owner T101. Serverless Global Standard deployments created by `labs/mai01/mai01_meet_the_mai_models.ipynb`, tagged `workshop=fsi-ft, owner-task=T101`. Step 6 of the notebook deleted each one and confirmed HTTP 404; the runner's sweep found no `fsi-mai01-` name left after either run. Evidence: [run 1](v2/mai/mai01-run-12141139.json), [run 2](v2/mai/mai01-run-12141142.json).

| name | type | created | owner task | delete by | status |
|---|---|---|---|---|---|
| fsi-mai01-thinking-12141139 | deployment (MAI-Thinking-1, capacity 10) | 2026-12-14T16:40Z | T101 | end of run | deleted, 404 confirmed by 16:41:12Z |
| fsi-mai01-codebase-12141139 | deployment attempt (base MAI-Code-1.1-Flash) | refused HTTP 400, never created | T101 | n/a | absent, 404 confirmed |
| fsi-mai01-decision-12141139 | deployment (Microsoft-Decision-1.1, capacity 1) | 2026-12-14T16:40Z | T101 | end of run | deleted, 404 confirmed by 16:41:12Z |
| fsi-mai01-transcribe-12141139 | deployment (MAI-Transcribe-2-Streaming, capacity 1) | 2026-12-14T16:40Z | T101 | end of run | deleted, 404 confirmed by 16:41:12Z |
| fsi-mai01-thinking-12141142 | deployment (MAI-Thinking-1, capacity 10) | 2026-12-14T16:42:52Z | T101 | end of run | deleted, 404 confirmed by 16:43:41Z |
| fsi-mai01-codebase-12141142 | deployment attempt (base MAI-Code-1.1-Flash) | refused HTTP 400, never created | T101 | n/a | absent, 404 confirmed |
| fsi-mai01-decision-12141142 | deployment (Microsoft-Decision-1.1, capacity 1) | 2026-12-14T16:42:52Z | T101 | end of run | deleted, 404 confirmed by 16:43:41Z |
| fsi-mai01-transcribe-12141142 | deployment (MAI-Transcribe-2-Streaming, capacity 1) | 2026-12-14T16:42:52Z | T101 | end of run | deleted, 404 confirmed by 16:43:41Z |

Run 3 (review round 1 fixes, F710/F711), logged before creation 2026-12-14T18:15Z: the same four names with run id `12141316`, same models and capacities, delete by end of run. Evidence: [run 3](v2/mai/mai01-run-12141316.json).

| name | type | created | owner task | delete by | status |
|---|---|---|---|---|---|
| fsi-mai01-thinking-12141316 | deployment (MAI-Thinking-1, capacity 10) | 2026-12-14T18:16Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 18:17:16Z |
| fsi-mai01-codebase-12141316 | deployment attempt (base MAI-Code-1.1-Flash) | refused HTTP 400, never created | T101 | n/a | `never_created` (404 before any delete) |
| fsi-mai01-decision-12141316 | deployment (Microsoft-Decision-1.1, capacity 1) | 2026-12-14T18:16Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 18:17:16Z |
| fsi-mai01-transcribe-12141316 | deployment (MAI-Transcribe-2-Streaming, capacity 1) | 2026-12-14T18:16Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 18:17:16Z |

Run 4 (review round 2 fixes, F716/F717/F718), logged before creation 2026-12-14T19:04:38Z: the same four models and capacities, names `fsi-mai01-<model>-<RUN_ID>` with a unique `RUN_ID` (`MMDDHHMM-<6 hex>`), delete by end of run. Evidence: [run 4](v2/mai/mai01-run-12141406-03c1fc.json).

| name | type | created | owner task | delete by | status |
|---|---|---|---|---|---|
| fsi-mai01-thinking-12141406-03c1fc | deployment (MAI-Thinking-1, capacity 10) | 2026-12-14T19:06Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 19:07:58Z |
| fsi-mai01-codebase-12141406-03c1fc | deployment attempt (base MAI-Code-1.1-Flash) | refused HTTP 400, never created | T101 | n/a | `never_created` |
| fsi-mai01-decision-12141406-03c1fc | deployment (Microsoft-Decision-1.1, capacity 1) | 2026-12-14T19:07Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 19:07:58Z |
| fsi-mai01-transcribe-12141406-03c1fc | deployment (MAI-Transcribe-2-Streaming, capacity 1) | 2026-12-14T19:07Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 19:07:58Z |

Review round 3 (F716 ownership), 2026-12-14T20:26Z to 20:31Z: two runs of the same code, the same four models and capacities, each deployment tagged `workshop=fsi-ft, owner-task=T101` plus a random `mai01-creation` token, delete by end of run. A rehearsal (run id `12141527-715c9f`, record in the git-ignored outputs/mai01/) and build run 5 ([record](v2/mai/mai01-run-12141529-8a2e53.json)). Both left no `fsi-mai01-` deployment.

| Name | Type | Created | Owner task | Delete by | Status |
|---|---|---|---|---|---|
| fsi-mai01-thinking-12141527-715c9f | deployment (MAI-Thinking-1, capacity 10) | 2026-12-14T20:27Z | T101 | end of run | deleted (DELETE 200), 404 confirmed |
| fsi-mai01-codebase-12141527-715c9f | deployment attempt (base MAI-Code-1.1-Flash) | refused HTTP 400, never created | T101 | n/a | `never_created` |
| fsi-mai01-decision-12141527-715c9f | deployment (Microsoft-Decision-1.1, capacity 1) | 2026-12-14T20:27Z | T101 | end of run | deleted (DELETE 200), 404 confirmed |
| fsi-mai01-transcribe-12141527-715c9f | deployment (MAI-Transcribe-2-Streaming, capacity 1) | 2026-12-14T20:28Z | T101 | end of run | deleted (DELETE 200), 404 confirmed |
| fsi-mai01-thinking-12141529-8a2e53 | deployment (MAI-Thinking-1, capacity 10) | 2026-12-14T20:30Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 20:31:13Z |
| fsi-mai01-codebase-12141529-8a2e53 | deployment attempt (base MAI-Code-1.1-Flash) | refused HTTP 400, never created | T101 | n/a | `never_created` |
| fsi-mai01-decision-12141529-8a2e53 | deployment (Microsoft-Decision-1.1, capacity 1) | 2026-12-14T20:30Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 20:31:13Z |
| fsi-mai01-transcribe-12141529-8a2e53 | deployment (MAI-Transcribe-2-Streaming, capacity 1) | 2026-12-14T20:31Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 20:31:13Z |
| fsi-mai01-thinking-12141613-853ce9 | deployment (MAI-Thinking-1, capacity 10) | 2026-12-14T21:13Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 21:14:01Z |
| fsi-mai01-codebase-12141613-853ce9 | deployment attempt (base MAI-Code-1.1-Flash) | refused HTTP 400, never created | T101 | n/a | `never_created` |
| fsi-mai01-decision-12141613-853ce9 | deployment (Microsoft-Decision-1.1, capacity 1) | 2026-12-14T21:13Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 21:14:01Z |
| fsi-mai01-transcribe-12141613-853ce9 | deployment (MAI-Transcribe-2-Streaming, capacity 1) | 2026-12-14T21:13Z | T101 | end of run | deleted (DELETE 200), 404 confirmed by 21:14:01Z |
| fsi-lab04-tuned-79m2 | deployment | 2026-12-14T19:49:59+00:00 | T79 | 2026-12-15T03:49:02+00:00 | deleted |
| fsi-mc01-gptoss20b-045d02 | managed-compute-deployment | 2026-12-14T22:35:49+00:00 | T100 | 2026-12-14T23:50:49+00:00 | deleted |
| fsi-mc02-lora-a3288 | managed_compute_deployment | 2026-12-14T22:38:00+00:00 | T100 | 2026-12-14T23:58:00+00:00 | deleted |
| fsi-lab04-tuned-79m2p | deployment | 2026-12-14T22:43:07+00:00 | T79 | 2026-12-15T01:42:57+00:00 | deleted |
| fsi-lab04-tuned-79m2c | deployment | 2026-12-14T22:57:20+00:00 | T79 | 2026-12-15T00:57:12+00:00 | deleted |
| fsi-mc02-rft10-a3288 | adapter_deployment | 2026-12-14T23:04:53+00:00 | T100 | 2026-12-14T23:58:00+00:00 | deleted |
| fsi-mc02-rft5-a3288 | adapter_deployment | 2026-12-14T23:06:25+00:00 | T100 | 2026-12-14T23:58:00+00:00 | deleted |
| fsi-lab04-tuned-79m2q | deployment | 2026-12-14T23:17:36+00:00 | T79 | 2026-12-15T02:17:25+00:00 | deleted |
| fsi-hc4-r0-90a | managed_compute_deployment | 2026-12-14T23:28:37+00:00 | T90 | 2026-12-15T03:28:37+00:00 | create_rejected |

T90 `fsi-hc4-r0-90a`: `create_rejected` means never created. HTTP 400 refused the request; immediate GET confirmed absence, and guard J1499 confirmed nothing owned. [Receipt](v2/hc4/numeric-template-refusal.json).

<!-- T90 HC4 supported-label successor -->
| Name | Type | Created | Owner task | Delete by | Status |
|---|---|---|---|---|---|
| fsi-hc4-r0-90b | managed_compute_deployment | 2026-12-14T23:57:12+00:00 | T90 | 2026-12-15T03:57:12+00:00 | deleted |
| fsi-mc02-lora-b116f | managed_compute_deployment | 2026-12-15T00:01:19+00:00 | T100 | 2026-12-15T01:21:19+00:00 | deleted |
| fsi-mc01-gptoss20b-dbab66 | managed-compute-deployment | 2026-12-15T00:01:22+00:00 | T100 | 2026-12-15T01:16:22+00:00 | deleted |
| fsi-mc01-gptoss20b-eff0b1 | managed-compute-deployment | 2026-12-15T00:04:06+00:00 | T100 | 2026-12-15T01:19:06+00:00 | deleted |
| fsi-mc02-rft10-b116f | adapter_deployment | 2026-12-15T00:22:08+00:00 | T100 | 2026-12-15T01:21:19+00:00 | deleted |
| fsi-mc02-rft5-b116f | adapter_deployment | 2026-12-15T00:23:41+00:00 | T100 | 2026-12-15T01:21:19+00:00 | deleted |
| fsi-mai03-agent-92a | deployment | 2026-12-15T04:51:37+00:00 | T92 | 2026-12-15T16:51:24+00:00 | deleted |
| fsi-mai03-agent-92a | deployment | 2026-12-15T05:01:42+00:00 | T92 | 2026-12-15T17:01:31+00:00 | deleted |
| fsi-hc4-r1-90d | managed_compute_deployment | 2026-12-15T05:13:00+00:00 | T90 | 2026-12-15T09:13:00+00:00 | deleted |
| fsi-hc4-proposer-90d | deployment | 2026-12-15T05:37:04.688709+00:00 | T90 | 2026-12-15T09:13:00+00:00 | deleted |
| fsi-hc4-r1-90e | managed_compute_deployment | 2026-12-15T06:37:51+00:00 | T90 | 2026-12-15T10:37:51+00:00 | deleted |
| fsi-hc4-proposer-90e | deployment | 2026-12-15T07:02:01.318381+00:00 | T90 | 2026-12-15T10:37:51+00:00 | deleted |
| session_a0b0248c | programmed_training_session | 2026-12-15T08:26:38+00:00 | T102 | 2026-12-15T09:01:38+00:00 | closed (succeeded, unload observed 08:32:30Z) |
| fsi-hc4-r1-90f | managed_compute_deployment | 2026-12-15T08:52:59+00:00 | T90 | 2026-12-15T12:52:59+00:00 | deleted |
| fsi-hc4-proposer-90f | deployment | 2026-12-15T09:11:42.780736+00:00 | T90 | 2026-12-15T12:52:59+00:00 | deleted |
| session_fe83bd12 | programmed_training_session | 2026-12-15T09:58Z | T102 | 2026-12-15T10:48Z (watchdog) | closed 10:13Z; watchdog observed terminal (succeeded); G1 baseline done |
| session_225575d6 | programmed_training_session | 2026-12-15T10:00Z | T102 | 2026-12-15T11:00Z (watchdog) | unloaded ~10:17Z via watchdog --check-now after step 1 hung; terminal observed; no step completed |
| session_7f0d0c8f | programmed_training_session | 2026-12-15T10:20Z | T102 | watchdog 60 min | unloaded 10:43:45Z via watchdog --check-now (status queued before, succeeded after); driver and watchdog died at 10:24Z with the launching agent session (O43); no step saved |
| session_8386f164 | programmed_training_session | 2026-12-15T10:45Z | T102 | watchdog 60 min (~11:45Z) | closed: pilot-4 finished steps 1-8 (resume checkpoint fsi-desk-pilot-step-8-state); watchdog unload 11:30:16Z, before/after status succeeded |
| fsirleacr06283 | container_registry (Basic, eastus2, tags workshop=fsi-ft owner_task=T102) | 2026-12-15T11:11Z | T102 | 2026-12-16T12:00Z | Route B (internal) RLE image registry; AcrPull granted to the project managed identity |
| pilot-5 session (resumes session_8386f164 step-8 checkpoint) | programmed_training_session | 2026-12-15T11:30:50Z | T102 | watchdog 60 min (PID 467640) | running: pilot steps 9+, launched by outputs/t102-live/chain.ps1 (PID 442964) |
| the fsi-desk:1.0.0 environment image in fsirleacr06283 | container_image | 2026-12-15T11:36Z | T102 | with the registry (2026-12-16T12:00Z) | Route B (internal) RLE environment image, ACR Task runs ch3-ch4 (ch2 also built it, but the az log streamer crashed before registration) |
| RLE environment fsi_desk 1.0.0 (workshop project) | rle_environment (openenv) | 2026-12-15T11:36:10Z | T102 | 2026-12-16T12:00Z | Route B (internal): published, disk image Ready 11:40:33Z |
| ftjob-7459a36c96754521b9dbcdb4baf79e72 | fine_tuning_job (rl_environment, Qwen3.8-27B LoRA r32, 4 GRPO steps) | 2026-12-15T11:46Z | T102 | terminal state | Route B (internal) smoke train, running at 11:59Z; delete any resulting deployment at cleanup |
| session_b52a4ec2 | programmed_training_session | 2026-12-15T11:30Z | T102 | watchdog 60 min | pilot segment attempt 5 from step 9; launched by chain.ps1; see outputs/t102-live/pilot-5/lifecycle.json for cleanup |
| session_f01c5b36 | programmed_training_session | 2026-12-15T12:13Z | T102 | watchdog 60 min | pilot segment attempt 6 from step 15; launched by chain.ps1; see outputs/t102-live/pilot-6/lifecycle.json for cleanup |
| fsirleacr06283 (and image the fsi-desk:1.0.0 environment image) | container_registry | 2026-12-15T11:11Z | T102 | deleted 2026-12-15T13:56Z | az acr delete EXIT=0 at 13:56:18Z; az acr list no longer returns it. The internal RLE environment fsi_desk 1.0.0 stays registered in the project (the CLI extension used has no delete command); its source registry is deleted, and whether the version could still run is UNVERIFIED (see the C4 row for row 803) |
| ftjob-7459a36c96754521b9dbcdb4baf79e72 model qwen3.8-27b.ft-7459...-fsi-desk-smoke | fine_tuned_model (registered, not deployed) | 2026-12-15T13:32Z | T102 | no deployment created | Route B smoke train succeeded 13:31:40Z; no deployment was made, so nothing is billed for hosting. Update 15 Dec (T106): its job record names `model_817539fe-final` as the source model, which was served as adapter `fsi-rle-rlesmoke-c3e1a` (row below, deleted) |
| T102 Programmed Training sessions (a0b0248c, fe83bd12, 225575d6, 7f0d0c8f, 8386f164, b52a4ec2, f01c5b36) | programmed_training_session | 2026-12-15 | T102 | closed 2026-12-15T13:56Z | all unloaded by the watchdog; the project's session list shows 17 sessions, all succeeded, none active (evidence/v2/rle/session-list-after-cleanup.json) |
| fsi-mai03-agent-92a | deployment | 2026-12-15T16:36:53+00:00 | T92 | 2026-12-15T18:05:35+00:00 | already_absent |
| fsi-mai03-optmodel-92a | deployment | 2026-12-15T16:42:02+00:00 | T92 | 2026-12-15T18:11:15+00:00 | deleted |
| fsi-mai03-optagent-92a | prompt agent (model fsi-mai03-agent-92a; T92 D1 Agent Optimizer probe, labs/mai03/optimizer_probe.py agent; job opt_3de7ac864b4e429986f700deaacc638c) | 2026-12-15T16:45:20+00:00 | T92 | 2026-12-15T18:05:35+00:00 | deleted 2026-12-15T16:54:14Z (DELETE with force=true HTTP 200, then GET 404; receipt evidence/v2/hc6/optimizer-probe.json `cleanup`) |

| Resource | Type | Created | Owner task | Delete by | Outcome |
|---|---|---|---|---|---|
| fsi-r3-measure-a-code-e3-initial1 | intended validation deployment, never created | no creation; J1749 ended 2026-12-15T17:00:14Z | T83 | closed before PUT; no host to delete | GET-only absence in both mapped accounts at 16:55:22Z; owner and guard exit 1, guard no_owner_started, all operation locks released. [Receipt](round3/verification/Q125-initial/J1749/closeout.json) |
| fsi-r3-measure-b-code-e2-initial1 | intended validation deployment, never created | no creation; J1749 ended 2026-12-15T17:00:14Z | T83 | closed before PUT; no host to delete | GET-only absence in both mapped accounts at 16:55:22Z; owner and guard exit 1, guard no_owner_started, all operation locks released. [Receipt](round3/verification/Q125-initial/J1749/closeout.json) |

The four historical T93 rows below describe one target and one adapter, each accidentally recorded twice under the previous noncanonical table. All are closed from confirmed deletion; the duplicate history is retained in the [registry reconciliation](v2/mc/mc03/registry-reconciliation.json).

| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-mc03-lora-93a1215 | managed_compute_deployment | 2026-12-15T17:54:39+00:00 | T93 | 2026-12-15T18:54:39+00:00 | deleted |
| fsi-mc03-lora-93a1215 | managed_compute_deployment | 2026-12-15T17:54:39+00:00 | T93 | 2026-12-15T18:54:39+00:00 | deleted |
| fsi-mc03-rft10-93a1215 | adapter_deployment | 2026-12-15T18:19:06+00:00 | T93 | 2026-12-15T18:54:39+00:00 | deleted |
| fsi-mc03-rft10-93a1215 | adapter_deployment | 2026-12-15T18:19:06+00:00 | T93 | 2026-12-15T18:54:39+00:00 | deleted |
| fsi-rle-mc2-c3e1a | managed_compute_deployment | 2026-12-15T18:47:11+00:00 | T106 | 2026-12-15T21:17:11+00:00 | deleted |
| fsi-rle-step20-c3e1a | adapter_deployment | 2026-12-15T19:07:33+00:00 | T106 | 2026-12-15T21:17:11+00:00 | deleted |
| fsi-rle-rlesmoke-c3e1a | adapter_deployment | 2026-12-15T19:09:08+00:00 | T106 | 2026-12-15T21:17:11+00:00 | deleted |
| fsi-lab03-oss120b-91a | deployment | 2026-12-15T19:54:37+00:00 | T91 | 2026-12-17T11:54:37+00:00 | deleted |
| fsi-lab03-orch-91a | deployment | 2026-12-15T19:55:28+00:00 | T91 | 2026-12-17T11:55:28+00:00 | deleted |
| fsi-lab06-judge-native-a6ae605b / session_87762e1b | programmed_training_session | 2026-12-15T20:20:41+00:00 | T96 | 2026-12-15T20:50:41+00:00 | deleted 2026-12-15T20:29:55Z; J1797 completed, J1796 independently observed unload, J1802 archived metadata then DELETE 200 and session/checkpoint GET 404; [receipt](v2/hc10/live1/deletion.json); no serving deployment |
| fsi-lab03a-agent-91a | hosted agent (code deploy, Responses; Lab 3A workflow agent; versions 1-3 by azd deploy, version 4 the R1 candidate by optimize apply and azd deploy; delete with force=true, then GET 404) | 2026-12-15T20:17:00+00:00 | T91 | 2026-12-17T11:55:28+00:00 | deleted |
| fsi-lab03d-agent-91a | hosted agent (code deploy, Responses; Lab 3D workflow agent; version 1 by azd deploy; delete with force=true, then GET 404) | 2026-12-15T20:31:00+00:00 | T91 | 2026-12-17T11:55:28+00:00 | deleted |
| fsi-lab03a-role-91a | role assignment (Foundry User on the Foundry account for fsi-lab03a-agent-91a's instance identity; assignment name SHA-256 in v2/hc5/serving/role-assignments.json, name in the owner's git-ignored local copy; delete before or with the agent) | 2026-12-15T20:41:22+00:00 | T91 | 2026-12-17T11:55:28+00:00 | deleted |
| fsi-lab03d-role-91a | role assignment (Foundry User on the Foundry account for fsi-lab03d-agent-91a's instance identity; assignment name SHA-256 in v2/hc5/serving/role-assignments.json, name in the owner's git-ignored local copy; delete before or with the agent) | 2026-12-15T20:41:40+00:00 | T91 | 2026-12-17T11:55:28+00:00 | deleted |

## T90 final resource disposition, 15 December 2026

The GET-only inventory completed at 2026-12-15T21:19:42.163593+00:00. It enumerated every returned page for Managed Compute targets, adapter deployments and standard deployments on both original registered accounts. It found **zero live T90 targets, adapters or deployments** using the recorded owned names, the `fsi-hc4-` prefix and T90 owner tags. No delete was necessary and other tasks' resources were unchanged. The [receipt](v2/hc4/cleanup-final.json) binds each original raw list response; this is a dated observation.

No T90 training job or adapter was created. The final slot-1 workers J1800/J1801 failed before arm and retired with cloud admission impossible; all six original processes were observed absent. The original stderr, process and retirement receipts remain unchanged. The watchdogs' `cleanup_confirmed: false` is preserved and is not a cloud-cleanup claim. [Original terminal evidence](v2/hc4/training-preflight-90c-final.json).

All seven slots are **not completed (time-boxed)** under Q158/O49, with zero training spend and no fine-tuning gain claimed. [Outcome records](v2/hc4/timebox-outcomes.json), [spend disposition](SPEND.md).


| Name | Type | Created (UTC) | Owner task | Delete by (UTC) | Status |
|---|---|---|---|---|---|
| fsi-lab03-optmodel-91a | deployment | 2026-12-15T23:16:21+00:00 | T91 | 2026-12-17T11:16:21+00:00 | deleted |
| fsi-mai03-agent-92a | deployment | 2026-12-16T01:31:32+00:00 | T92 | 2026-12-16T06:31:04+00:00 | deleted |
| fsi-mai03-hosted-92a | hosted agent (code deploy, Responses; MAI-3 code-repair agent for R1; version 1 by azd deploy; calls fsi-mai03-agent-92a through Chat Completions; delete with force=true, then get 404) | 2026-12-16T01:53:30+00:00 | T92 | 2026-12-17T02:00:00+00:00 | deleted |
| fsi-mai03-role-92a | role assignment (Foundry User on the Foundry account for fsi-mai03-hosted-92a's instance identity; assignment name SHA-256 in v2/hc6/serving/role-assignment.json, name in the owner's git-ignored local copy; delete before or with the agent) | 2026-12-16T01:54:22+00:00 | T92 | 2026-12-17T02:00:00+00:00 | deleted |
| T108 RL environments training job (internal), MAI-Code-2-Flash smoke | fine_tuning_job (not created) | 2026-12-16T02:09Z | T108 | closed 2026-12-16T02:10Z | refused by the service with HTTP 400 before a job was created; no job ID, no upload (files reused), nothing to delete. Internal receipts only. |
| fsi-r3-a-code-e3-bs1-107v1 | deployment | 2026-12-16T02:33:34+00:00 | T107 | 2026-12-16T06:33:34.775928+00:00 | deleted |
| fsi-r3-b-code-e2-bs1-107v1 | deployment | 2026-12-16T03:48:04+00:00 | T107 | 2026-12-16T07:48:04.322346+00:00 | deleted |
| fsi-r3-b-extract-e3-bs1-107v1 | deployment | 2026-12-16T03:48:13+00:00 | T107 | 2026-12-16T07:48:13.512248+00:00 | deleted |
| fsi-mai03-agent-92a | deployment | 2026-12-16T04:11:10+00:00 | T92 | 2026-12-16T12:10:42+00:00 | deleted |
| fsi-mai03-optmodel-92a | deployment | 2026-12-16T04:15:45+00:00 | T92 | 2026-12-16T12:15:18+00:00 | deleted |
| fsi-mai03-code2-92a | deployment | 2026-12-16T04:55:49+00:00 | T92 | 2026-12-16T05:55:15+00:00 | deleted |
| fsi-r3-measure-a-extract-e3-t107 | deployment | 2026-12-16T05:49:47+00:00 | T107 | 2026-12-16T09:49:46.841708+00:00 | deleted |
| fsi-mai03-code2-92b | deployment | 2026-12-16T06:15:48+00:00 | T92 | 2026-12-16T10:15:28+00:00 | deleted |
| fsi-mai03-think1-92a | deployment | 2026-12-16T06:16:13+00:00 | T92 | 2026-12-16T10:15:57+00:00 | deleted |
| fsi-r3-measure-a-code-e3-t107 | deployment | 2026-12-16T07:15:42+00:00 | T107 | 2026-12-16T11:25:42.150138+00:00 | deleted |
| fsi-r3-measure-b-extract-e2-t107 | deployment | 2026-12-16T08:00:14+00:00 | T107 | 2026-12-16T14:00:14.639118+00:00 | deleted |
| fsi-lab03-oss120b-91a | deployment | 2026-12-16T08:29:34+00:00 | T91 | 2026-12-17T08:29:34+00:00 | deleted |
| fsi-lab03-orch-91a | deployment | 2026-12-16T08:29:46+00:00 | T91 | 2026-12-17T08:29:46+00:00 | deleted |
| fsi-lab03b-agent-91a | hosted agent (code deploy, responses; lab 3b workflow agent; version 1 by azd deploy; delete with force=true, then get 404) | 2026-12-16T08:31:24+00:00 | T91 | 2026-12-17T08:29:34+00:00 | deleted |
| fsi-lab03b-role-91a | role assignment (foundry user on the foundry account for fsi-lab03b-agent-91a's instance identity; assignment name sha-256 in v2/hc5/serving/role-assignments.json, name in the owner's git-ignored local copy; delete before or with the agent) | 2026-12-16T08:33:05+00:00 | T91 | 2026-12-17T08:29:34+00:00 | deleted |
| fsi-r3-b-code-e3-bs1-107v1 | deployment | 2026-12-16T10:59:00+00:00 | T107 | 2026-12-16T14:59:00.510935+00:00 | deleted |
| fsi-r3-measure-b-code-e1-t107 | deployment | 2026-12-16T11:07:00+00:00 | T107 | 2026-12-16T16:06:57.458455+00:00 | deleted |
| fsi-lab03-optmodel-91a | deployment | 2026-12-16T12:17:00+00:00 | T91 | 2026-12-17T08:17:00+00:00 | deleted |
| fsi-lab03c-agent-91a | hosted agent (code deploy, responses; lab 3c workflow agent; version 1 by azd deploy; delete with force=true, then get 404) | 2026-12-16T12:29:29+00:00 | T91 | 2026-12-17T08:29:34+00:00 | deleted |
| fsi-lab03c-role-91a | role assignment (foundry user on the foundry account for fsi-lab03c-agent-91a's instance identity; assignment name sha-256 in v2/hc5/serving/role-assignments.json, name in the owner's git-ignored local copy; delete before or with the agent) | 2026-12-16T12:31:01+00:00 | T91 | 2026-12-17T08:29:34+00:00 | deleted |
| fsi-lab03a-agent-91a | hosted agent (code deploy, responses; lab 3a workflow agent; f1027 recipe check from a fresh azd project folder; delete with force=true, then get 404) | 2026-12-16T14:33:50+00:00 | T91 | 2026-12-16T17:00:00+00:00 | deleted |
| fsi-lab03a-role-91a | role assignment (foundry user on the foundry account for fsi-lab03a-agent-91a's instance identity; assignment name sha-256 in v2/hc5/serving/role-assignments.json, name in the owner's git-ignored local copy; delete before or with the agent) | 2026-12-16T14:35:22+00:00 | T91 | 2026-12-16T17:00:00+00:00 | deleted |
| fsirleacr21755 | container registry (Basic; RLE fsi_desk 1.1.0 publish, Route B internal O44; tag workshop=fsi-ft) | 2026-12-16T16:13:48+00:00 | T104 | 2026-12-16T22:00:00+00:00 | deleted 2026-12-16T16:48:17Z (az acr delete; az acr show then returned not found); its two AcrPull role assignments were scoped to the registry and went with it |
| fsi-rle-t104-pol | model deployment (gpt-4.1-mini 2025-04-14, GlobalStandard cap 20, on the workshop Foundry account; temporary RLE eval policy, Route B internal O44; capacity raised to 250 at about 16:45Z, after the last evaluation's rollouts had been saved, time from the session log, UNVERIFIED) | 2026-12-16T16:18:02+00:00 | T104 | 2026-12-16T22:00:00+00:00 | deleted 2026-12-16T16:48:02Z; deployment list then showed only gpt-6-astra and gpt-6.3-astra |
| session_c8c2a685 | programmed_training_session | 2026-12-16T16:16Z | T104 | watchdog 60 min | unloaded by the watchdog after the G1 baseline (attempt 1); receipt evidence/v2/rle/t104/superseded/watchdog-g1-1-cleanup.json |
| session_2916047d | programmed_training_session | 2026-12-16T16:16Z | T104 | watchdog 60 min | unloaded 2026-12-16T16:43Z with programmed_watchdog --check-now after pilot attempt 1 stopped at step 5 (J1939 cancelled, F1055); receipt evidence/v2/rle/t104/superseded/watchdog-pilot-1-cleanup.json |
| fsi-r3-measure-a-code-selected-o67 | deployment | 2026-12-16T16:47:43+00:00 | T107 | 2026-12-16T20:47:40.550459+00:00 | deleted |
| fsi-r3-measure-a-code-selected-o67r2 | deployment | 2026-12-16T18:11:25+00:00 | T107 | 2026-12-16T22:11:21.333238+00:00 | deleted |
| session_0487b5e5 | programmed_training_session | 2026-12-16T18:25Z | T104 | watchdog 50 min | G1 attempt 2 (grader 1.6, J1954), 288 base episodes; unloaded 2026-12-16T18:38Z, receipt evidence/v2/rle/t104/g1/watchdog-g1-2-cleanup.json |
| session_9cc82fc5 | programmed_training_session | 2026-12-16T18:39Z | T104 | watchdog 60 min | pilot segment attempt 2 from step 1 (grader 1.6), steps 1 to 9, stopped at the training-time budget with state fsi-desk-pilot-step-9-state; unloaded 2026-12-16T19:23Z, receipt evidence/v2/rle/t104/pilot/segment-2/watchdog-pilot-2-cleanup.json |
| (none) | programmed_training_session | 2026-12-16T19:23Z | T104 | n/a | pilot segment attempt 3 from step 10: session create failed (ServiceRequestError, TLS unexpected EOF), no session ID returned; a session listing afterwards showed none from it running (evidence/v2/rle/t104/pilot/segment-3/pilot-3-reconcile.json). Nothing to clean up. |
| session_4394d7a9 | programmed_training_session | 2026-12-16T19:32Z | T104 | watchdog 60 min | pilot segment attempt 4 from step 10 (grader 1.6, J1959), steps 10 to 19, saved fsi-desk-pilot-step-19-state; unloaded 2026-12-16T20:19Z, receipt evidence/v2/rle/t104/pilot/segment-4/watchdog-pilot-4-cleanup.json (terminal, billing unverified) |
| session_ef145367 | programmed_training_session | 2026-12-16T20:19Z | T104 | watchdog 60 min | pilot segment attempt 5 from step 20 (grader 1.6, J1959), step 20 and the trained eval (288 episodes); unloaded 2026-12-16T20:44Z, receipt evidence/v2/rle/t104/pilot/segment-5/watchdog-pilot-5-cleanup.json (terminal, billing unverified) |
| fsi-r3-measure-a-code-selected-o67r4 | deployment | 2026-12-16T23:26:26+00:00 | T107 | 2026-12-17T03:26:24.618651+00:00 | deleted |
| fsi-lab03-a-code-base-109a | managed_compute_deployment | 2026-12-16T23:33:27+00:00 | T107 | 2026-12-17T01:27:50.596450+00:00 | deleted |
| fsi-r3-measure-a-code-selected-o67r5 | deployment | 2026-12-17T01:10:19+00:00 | T107 | 2026-12-17T05:10:17.366873+00:00 | deleted |
| fsi-lab03-a-code-base-109b | managed_compute_deployment | 2026-12-17T01:12:45+00:00 | T107 | 2026-12-17T03:11:28.292790+00:00 | deleted |
| fsi-r3-measure-a-code-selected-o67r6 | deployment | 2026-12-17T03:12:00+00:00 | T107 | 2026-12-17T07:11:57.966787+00:00 | deleted |
| fsi-lab03-a-code-base-109c | managed_compute_deployment | 2026-12-17T03:17:07+00:00 | T107 | 2026-12-17T05:13:21.278443+00:00 | deleted |
| fsi-r3-measure-a-code-selected-o67r7 | deployment | 2026-12-17T06:33:07+00:00 | T107 | 2026-12-17T10:32:54.879146+00:00 | deleted |
| fsi-lab03-a-code-base-109d | managed_compute_deployment | 2026-12-17T06:40:12+00:00 | T107 | 2026-12-17T08:34:25.712806+00:00 | deleted |

## T97 C4 reconciliation (2026-12-18)

Every row above whose outcome was not terminal, closed against the post-cleanup listing collected 2026-12-18 02:36:00Z to 02:37:07Z
(git-ignored raw listings in outputs/t97/inventory/post2/; summary in [v2/t97/final-inventory.json](v2/t97/final-inventory.json)).
T97 deleted 56 files and 88 evaluations on ACC-1 (decision logged; receipts in the git-ignored outputs/t97/inventory/c4/delete-receipts.json).
Post-cleanup: deployments 2 (kept, O72), managed compute 0, files 0, evaluations 0, hosted agents 0, assistants 0, fine-tuning jobs 59 (all terminal), RLE environment versions 3 (1.0.0, 1.1.0 and 1.1.1; retained-registered, in the keep list), ACC-2 absent, tagged resources 0.

| Ledger line | Resource | Type | T97 disposition |
| --- | --- | --- | --- |
| 32 | fsi-lab00-oss120b-b77a | deployment | deleted by owner under O60; absent from the deployment list (only gpt-6-astra and gpt-6.3-astra) |
| 62 | file-8b1d10fd7b5247f7b4b02a38f6563f41 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 63 | file-67678b0a26f6412282fcb69b170bf381 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 65 | file-8eea3aa2b7664d0484641371e019365f | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 66 | file-f81730db40954622b21fa14a866b27f0 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 68 | file-678673ce81a4431bb02bce1d88146407 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 69 | file-309729be1abd44808cbcecf5bfd4d090 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 71 | file-89a436ed2e774c6898d60a646650a01c | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 72 | file-85e2238bec0f4a9aa4dc3e5d0df0e445 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 75 | eval_cae6358891bc4777bce233e1fd5e1eac | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 76 | eval_8a03c62bdd1a458687cc4ba88b4f73a5 | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 77 | evalrun_c6c860ffaa8043a6ba4a236d583268a6 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 78 | evalrun_d6e0617f0579481fb1818fd32782835b | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 79 | evalrun_8b1dcea1e8c64fbd8847c3493218a1ed | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 80 | evalrun_4240d4a30bba4331a922c470baaf7568 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 81 | eval_6e7a399b286244628c143d2834405c7c | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 82 | eval_0416d4927ca04f3a8a6b26fb3d8f9ab9 | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 83 | evalrun_4693167d4dd54605b8039720c98cb802 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 84 | evalrun_422e75ef0cf14f4e99de5a973909f150 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 85 | evalrun_c05816bbec5d4c618c61118eb1800ed9 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 86 | evalrun_abcbb5772db046f4a1a22e9bf18c8d8f | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 87 | file-94a2b7eea97e4d10b4f9cb706eeedf78 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 89 | file-fcebcbdef7614fbc98d64bd22d5e2724 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 91 | file-9a6e196e7c384066a1b8ed0ddf6b80a8 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 93 | file-dfaf2fab0d114a5a98f5b9bced5068aa | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 95 | eval_6e2d94176b5c491bb46be60b36618908 | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 96 | evalrun_ad55f2943ffb4918ae37ce1ef74418f9 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 97 | evalrun_9bd6a6a53383465aba19f68ba788e39a | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 98 | eval_213c7462846d4870b466aeb48d6a4d24 | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 99 | evalrun_9af149e441eb4071842e0f48a904ff92 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 100 | evalrun_f260dd1dd68a42b8ae416d4abb9226e7 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 101 | eval_3032a849ea764f959a3e340bf4015ecf | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 102 | evalrun_dfa9d2582e2d4d18a47a08b2a7b87d82 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 103 | evalrun_79bba65e5fc6428c85ea8bfbc1246107 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 104 | eval_03511f6bfcca4322bab103a08dd99886 | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 105 | evalrun_8977ce2721fc4a6cbefb944993639ee9 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 106 | evalrun_83db546052c14322bb3cf9f7284c3c14 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 107 | eval_a418429a76974bec92ffcc3ae57eda16 | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 108 | eval_bc0b759c6188490fb72cd5dc9563d0e5 | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 109 | evalrun_2034060289984819945773ec0ad7c365 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 110 | evalrun_1bf85ece10be48cf8e4f2357488f0a7f | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 111 | evalrun_736688daac0a44aeb9c3ad99cc59d64f | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 112 | evalrun_d90512b00b134648a9eae0986c890a95 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 113 | eval_f58ade587d45483d8b3cfc36c60926de | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 114 | eval_251ea092e6084f8aaeacfdfafc0c2f6a | evaluation | absent from the post-cleanup eval listing (0); no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 115 | evalrun_3fbdafe4d0154beaac101ba45cab0ce2 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 116 | evalrun_4c9eb4a17b6742c4a050714e320925ae | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 117 | evalrun_92641f63e79c45e5847c6d9b10c8c246 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 118 | evalrun_d724068e82b54c248747d07660a0cc00 | evaluation_run | deleted with its parent evaluation (post-cleanup eval listing: 0) |
| 266 | model_aaca72ba-fsi-native-step-0 | registered LoRA model | retained: registered model, no billed runtime; C2 keep (cited adapter source) |
| 267 | model_aaca72ba-fsi-native-step-1 | registered LoRA model | retained: registered model, no billed runtime; C2 keep (cited adapter source) |
| 268 | model_aaca72ba-fsi-native-step-2 | registered LoRA model | retained: registered model, no billed runtime; C2 keep (cited adapter source) |
| 269 | model_381d4bf8-5 | registered LoRA model | retained: registered model, no billed runtime; C2 keep (cited adapter source) |
| 270 | model_381d4bf8-10 | registered LoRA model | retained: registered model, no billed runtime; C2 keep (cited adapter source) |
| 290 | fsi-lab04-rft-t75a (submission suffix) | Developer RFT job | terminal: the t75a submission failed (job listing: no t75a job non-terminal; all 59 jobs terminal) |
| 291 | fsi-lab04-train-t75a | training input, 40 tasks | deleted: post-cleanup file listing shows 0 files |
| 292 | fsi-lab04-validation-t75a | validation input, 10 tasks | deleted: post-cleanup file listing shows 0 files |
| 293 | fsi-lab04-tuned-t75a-<sku> | tuned deployment | never created (t75a produced no model) |
| 315 | fsi-lab04-rft-t75-retry1 (suffix) | Developer RFT job | terminal: ftjob-e2c79e98... succeeded; model retained under C2 |
| 316 | t75-retry1 train and validation uploads | exact run input files | deleted: post-cleanup file listing shows 0 files |
| 317 | fsi-lab04-tuned-t75-retry1a-<sku> | tuned deployment | created as fsi-lab04-tuned-t75-retry1a-globalstandard and deleted 2026-12-12T01:03Z (row above) |
| 387 | file-1a74e91345ad4a3bad82e13e9d2c492c | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 388 | file-8d316c1e0c8242d29ef0106dea252466 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 392 | file-153cb32e2c5a45e1b9eb7dfe86c6b34b | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 393 | file-faaa2299e7b243e3b7c7ae19b68576f4 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 544 | file-bc4dd04a1be8478aad0c61d721e03fcb | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 545 | file-a802c836c3f042b399518a3d0f68caa0 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 549 | file-eec427875b1d4e1694c49f7d9e664021 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 550 | file-8cc029c91f65465fb253eafcf8f5b5bf | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 554 | file-04da3113adaf4611bc3a34a53dd38544 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 555 | file-f45a50c089f643bca0d2c55fd483bf1d | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 559 | file-b9a1558209054d24aa69e4d237030d30 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 560 | file-bc2a1d86c7bf4038be64d020b6d47392 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 564 | file-3a0c8581ac9e4bea834d0199fb72f972 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 565 | file-52ee02efc0b545378bb0a4d3e544b87a | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 566 | file-ac49ec2a9c96490fb55c455dd19ba612 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 567 | file-b283ab88e4464d959e166228e418dcc4 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 571 | file-3e1a4733789c411182bb56fef9b9f0ff | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 572 | file-872c848ea1cb4401aaa5e97768192e5f | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 593 | file-5be6cd725a8941f8b20e427ed12ee9f6 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 594 | file-a194dc24af5247b7a8fb12aa0330c8fa | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 595 | file-90a0144b17f242248cc0915cbb53d255 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 596 | file-9713bd2287c64885acbc20b4a8e7d818 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 597 | file-61b63d3965e54da7a83487c36f456436 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 601 | file-6e961e98d99245b9ae3ca13e7f432fa7 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 602 | file-1c0c98c16c83474489bab738161230a3 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 603 | file-e220fe62d0aa40e386784ef922a022dd | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 605 | file-56c0aaae9fe8478ebe98b9a5a2d79d9b | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 606 | file-741fdbb998584acba314d62ce0966fc8 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 608 | file-1d6f6d03f4b34eeeb158f2714fd27075 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 609 | file-f9f764080ca947718328456ce20886b4 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 611 | file-f0e7501028ef44b789c4ce41858408da | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 616 | file-511396b5c0994c39b0eef4ae01b52afd | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 620 | file-8339d7a3e54545b19b2e1e81a70cd33d | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 621 | file-13c0a9dd05f44ac0944ab1642abb3a4f | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 635 | file-b2c00c4cb8134c428f2266b943112092 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 642 | file-4ca9afa84601453296bdf16f70139329 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 647 | file-2e163f641c104707a8bfafdc40407cd2 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 651 | file-1ddfc83e1013420fbed115c5386e9ba4 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 653 | file-0702b42418b3447ab200dd15076fd3c7 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 655 | file-d6633a4ab58b45d3be82c60443968116 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 657 | file-97fc10a753f84a768b86c4394fe234b6 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 659 | file-93a4307179784a388664f8b563d7b2e4 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 661 | file-bd1693ab2be14b8382ee706c8072f347 | file | absent from the post-cleanup file listing (0 files); id no T97 receipt, so removed before T97 (when and by whom is not recorded) |
| 688 | file-fcf7351d2b8a46099fc41187f2e5eb06 | file | deleted by T97 C4 2026-12-18 (receipt ok) |
| 737 | fsi-mai01-codebase-12141316 | deployment attempt | never created (already recorded); absent from the deployment list |
| 746 | fsi-mai01-codebase-12141406-03c1fc | deployment attempt | never created (already recorded); absent from the deployment list |
| 755 | fsi-mai01-codebase-12141527-715c9f | deployment attempt | never created (already recorded); absent from the deployment list |
| 759 | fsi-mai01-codebase-12141529-8a2e53 | deployment attempt | never created (already recorded); absent from the deployment list |
| 763 | fsi-mai01-codebase-12141613-853ce9 | deployment attempt | never created (already recorded); absent from the deployment list |
| 774 | fsi-hc4-r0-90a | managed_compute_deployment | never created: the create was rejected; absent from the managed compute list (0) |
| 800 | fsirleacr06283 | container_registry | deleted 2026-12-15T13:56:18Z with the registry (row 807); post-cleanup tag query: 0 tagged resources |
| 801 | pilot-5 session (resumes session_8386f164 step-8 checkpoint) | programmed_training_session | terminal: every programmed session in the post-cleanup job listing is succeeded (21 sessions, 0 non-terminal) |
| 802 | the fsi-desk:1.0.0 environment image in fsirleacr06283 | container_image | deleted 2026-12-15T13:56:18Z with the registry (row 807); post-cleanup tag query: 0 tagged resources |
| 803 | RLE environment fsi_desk 1.0.0 (workshop project) | rle_environment | retained-registered (keep list): the post-cleanup listing shows versions 1.0.0 (this row, T102) and 1.1.0 and 1.1.1 (T104 Route B, published through registry fsirleacr21755, row 876). Retention reason: the CLI extension used offers no delete command for environment versions (whether the service API can delete them is UNVERIFIED). Both source image registries are deleted (rows 807 and 876); whether a version could still run is UNVERIFIED |
| 804 | ftjob-7459a36c96754521b9dbcdb4baf79e72 | fine_tuning_job | terminal: succeeded; its fsi-desk-smoke model is registered with no deployment; retained (C2 keep, no deployment to delete) |
| 805 | session_b52a4ec2 | programmed_training_session | terminal: every programmed session in the post-cleanup job listing is succeeded (21 sessions, 0 non-terminal) |
| 806 | session_f01c5b36 | programmed_training_session | terminal: every programmed session in the post-cleanup job listing is succeeded (21 sessions, 0 non-terminal) |
| 807 | fsirleacr06283 (and image the fsi-desk:1.0.0 environment image) | container_registry | deleted 2026-12-15T13:56:18Z with the registry (row 807); post-cleanup tag query: 0 tagged resources |
| 853 | T108 RL environments training job (internal), MAI-Code-2-Flash smoke | fine_tuning_job | never created (HTTP 400) |
