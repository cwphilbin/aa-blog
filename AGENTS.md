# Repository instructions

Every task must read CONTENT_STANDARD.md first. Never change or violate any rule in it unless the prompt explicitly names that rule and says to change it. Change only what the prompt asks; everything else stays exactly the same.

Standing user exception: for admin-only or tracking-only changes, run targeted checks and a tracking-only asset build; do not run the full monthly content baseline gate. Preserve existing report content and layout. Commit and push before deploying. Changes to report content, rendering, layout, or email content still follow CONTENT_STANDARD.md.

## Content work and deployment

- Read CONTENT_STANDARD.md before content work. If a prompt conflicts with it, stop and report the conflict instead of following the prompt.
- Run targeted tests while working. Run the full baseline gate only for changes to what content shows, once immediately before an authorized deploy.
- Fix your own check and tooling failures and keep going. Stop for unapproved content changes, deletions, sends, or decisions that require the user.
- Commit and push before every deploy. Deploy only with explicit user authorization.
- Change only what the prompt asks.
