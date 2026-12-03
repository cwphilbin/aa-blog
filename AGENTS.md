# Repository instructions

Every task must read CONTENT_STANDARD.md first. Never change or violate any rule in it unless the prompt explicitly names that rule and says to change it. Change only what the prompt asks; everything else stays exactly the same.

Standing user exception: for admin-only or tracking-only changes, run targeted checks and a tracking-only asset build; do not run the full monthly content baseline gate. Preserve existing report content and layout. Commit and push before deploying. Changes to report content, rendering, layout, or email content still follow CONTENT_STANDARD.md.

## Content work and deployment

- Read CONTENT_STANDARD.md before content work. If a prompt conflicts with it, stop and report the conflict instead of following the prompt.
- Run targeted tests while working. Run the full baseline gate only for changes to what content shows, once immediately before an authorized deploy.
- Fix your own check and tooling failures and keep going. Stop for unapproved content changes, deletions, sends, or decisions that require the user.
- Commit and push before every deploy. Deploy only with explicit user authorization.
- Change only what the prompt asks.

## Production release and verification

- Production uses a local content gate followed by a manual Netlify publish. Run `npm run build` locally with all four sibling repositories present, clean and pushed; its existing `prebuild` runs `content_gate.py`. Netlify Git builds cannot run this gate without the sibling checkouts and are disabled. A push alone is not a production release.
- Publish only the exact build that passed the unchanged gate. A gate failure blocks publication; never skip it, weaken it, or update the approved baseline to force a pass. Preserve the existing Netlify function and edge-function metadata when publishing, as in the approved Nov 25 release.
- A deploy is not done until the live site shows the requested change. Always check the actual live URL and the host's deploy status, including the published deploy ID and the candidate artifact/source match. Report **FAIL** if either the live site or the host's deploy status does not match. A successful push, build, upload, or ready-but-unpublished deploy is not completion.
