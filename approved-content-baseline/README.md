Approved monthly-content baseline

The explicit 2026-11-30 approval promotes the already-approved December-wording
long-form renders to primary files 1/2 and the exact approved SHORTS-template-v6
93536/33312 videos to files 3/4. Blog and email baseline bytes are unchanged.
The retained long-form/blog/email fixtures remain 93536/90004;
render-inputs/shorts-fixtures.json independently binds the two approved Shorts.
The approval history, exact scene/caption/voice evidence, and strict comparisons
remain recorded in manifest.json. Existing review directories are untouched.

The eleven approved assets are retained byte-for-byte, except the explicitly approved fresh HTML files 5, 6 and 10. Their desktop/mobile screenshots match the review originals. Desktop review files remain untouched.

manifest.json records SHA-256 hashes, exact 93536/90004 inputs, prompt/model versions, the user approval, and the comparison policy. video-evidence contains the approved native scene PNGs and actual render receipts. The four already-fresh comparison renders passed every 1fps SSIM sample at or above 0.99; audio, scene PNGs, captions/narration and Remotion props match exactly. Only generated bundle path comments and their derived app hash are ignored for file 9. All other HTML/metadata bytes must match.

Every repository deploy entrypoint runs content_gate.py. It requires the four pushed, clean sibling checkouts, real offline inputs, versioned prompts/models, and fresh candidate rendering. Install the video repo requirements-review.txt and its locked Node dependencies, plus the blog Node dependencies and Chrome. Missing prerequisites or any mismatch blocks deployment. There is no approve, refresh-baseline, or bypass command. Only explicit user approval of new review files permits a new baseline.

AI provider IDs/settings are pinned in the versioned files. Haiku 5.5 omits unsupported temperature with explicit user approval. Sonar sends temperature 0. Inworld sends 0, which its API treats as native default 1; existing measured Alex/Ashley audio is retained. Neither approved report contained county news, so no news example was invented. Render checks reuse the exact approved AI outputs/audio rather than requesting new stochastic provider output.
