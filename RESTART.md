# Restart aa-blog publishing

## Pause record — December 24, 2026

Netlify team **Agents Automated**, project **aa-blog**. No hosting changes were
needed. Netlify reported `stop_builds=true`, a locked published deploy, zero
active builds and no function schedules on the published deploy. GitHub had
zero Actions workflows and no repository webhooks. No scheduled publisher
was found in this repo. No schedule was changed.

One Netlify build hook targets `main`. It remains registered but cannot build
while [builds are stopped](https://docs.netlify.com/build/configure-builds/stop-or-activate-builds/).
Keep that setting and the publish lock. Do not relink Git or test the hook.
Manual API publishing remains possible. Nothing was deployed, removed or revoked.

The team moves to **Free on January 5, 2027**. To deploy through Netlify's
Git integration from an organization-owned private GitHub repository, restore
[Pro ($20/month)](https://www.netlify.com/pricing/) first. GitHub reported
`cwphilbin/aa-blog` as public and personally owned at pause time.

## Credentials and storage

Netlify project configuration → Environment variables holds the following
production settings. Supply them privately to the local build process too.
Do not print them, commit them or expose them to client code.

| Name | Purpose | Verified Netlify scopes |
| --- | --- | --- |
| `AA_AWS_ACCESS_KEY_ID` | S3 build identity for report data | Builds, Functions, Runtime |
| `AA_AWS_SECRET_ACCESS_KEY` | Matching S3 secret | Builds, Functions, Runtime |
| `AA_SUPABASE_SECRET_KEY` | Server-side seat and domain lookup | Builds, Functions |
| `SUPABASE_URL` | Supabase endpoint, non-secret | Builds, Functions |

- Netlify CLI stores the operator API token in macOS
  `~/Library/Preferences/netlify/config.json` under the active user's
  `auth.token`. Use an authorized login. The optional
  [domain tool](scripts/domains/README.md) reads `NETLIFY_AUTH_TOKEN` and
  non-secret `NETLIFY_SITE_ID` from the operator environment along with both
  Supabase settings. Netlify supplies `SITE_ID` at runtime.
- Treat the build hook URL as a secret. Netlify stores it under Continuous
  deployment → Build hooks. The site API also exposes a deploy hook URL.
  Neither is needed for a manual release.
- GitHub push access uses the local HTTPS credential helper (macOS Keychain).
  Netlify manages its GitHub App connection separately. No GitHub Actions
  repository secrets or shared Netlify team variables were listed.

## Resume manual releases

1. Obtain explicit release approval. Read [CONTENT_STANDARD.md](CONTENT_STANDARD.md)
   and [Deployment](README.md#deployment-path-based-on-the-apex). Leave Git
   builds stopped and automatic publishing locked. No scheduler needs restarting.
   Only if separately authorized to resume automatic builds, first review who
   can call the retained hook. Under Project configuration → Developer settings
   → Continuous deployment → Build settings → Configure, choose Active builds.
   This reactivates Git and hook triggers together. Automatic publication is
   a separate control on Deploys and is outside the manual release procedure.
2. Use Node 24, Python 3 and Chrome (set `CHROME_PATH` if needed). Commit and
   push approved changes to `main`. Check that the tree is clean and HEAD equals
   remote main. Install the locked app dependencies. In the pause checkout,
   `node_modules` was a tracked self-referencing symlink and Astro did not
   resolve. Avoid replacing that link. If affected, use a fresh clone in an
   empty parent directory and install dependencies in that parent from the
   clone root with the following commands.

   ```sh
   cp package.json package-lock.json ../
   npm ci --prefix ..
   node -p "require.resolve('astro')"
   ```

3. Load the four production settings above into the process environment.
   Unset `SEAT_REVIEW_FILE` and `MONTHLY_REVIEW_FILE`. Immediately before
   publication run the following from the clean checkout, stopping on failure.

   ```sh
   git status --short --branch
   git rev-parse HEAD
   git ls-remote origin refs/heads/main
   npm ci --prefix scripts/content-gate --ignore-scripts
   npm run build
   ```

   The build runs the local gate once via `prebuild` → `content_gate.py`.
   Stop on any mismatch or missing input. Never bypass the gate or refresh
   the approved baseline to force a pass. Record HEAD and the resulting
   `dist/` file hashes. Publish only that output.
4. Use the approved Nov 25 manual Netlify API procedure. The Netlify-only
   reference is in `../aa-video-pipeline/scripts/deploy_december_wording.py`
   (`netlify_function_settings`, `validate_netlify_functions` and the draft
   upload/restore section). Do not run that multi-service script or reuse its
   historical asset selection. With authenticated requests under
   `https://api.netlify.com/api/v1`, read the site's current published ID,
   deploy metadata and file list. Preserve the previous ID for rollback.
   POST a draft to `/sites/{site_id}/deploys` with the verified static file
   SHA-1 map, cached function digests, function configuration including
   `build_data` and `priority`, edge bundles and internal manifests, and
   existing schedules. Confirm reused functions match the approved source.
   Stop on unexpected differences or missing bundles.
5. Poll `GET /deploys/{id}`. PUT only requested matching files to
   `/deploys/{id}/files/{path}` and requested edge bundles to
   `/deploys/{id}/edge_functions/{digest}`. Wait for `ready`. Compare the
   candidate file list and hashes with the approved artifact, verify function
   metadata and edge configuration, and check the candidate URL against the
   recorded commit's output. Confirm the previous published ID is unchanged.
   Explicitly publish with `POST /sites/{site_id}/deploys/{id}/restore`.
6. **PASS** only when the site reports that exact candidate as
   `published_deploy.id`, the deploy is ready and published, and the actual
   affected URLs on [reports.agentsautomated.com](https://reports.agentsautomated.com)
   serve the verified change. Check the live bytes or rendered behavior against
   the candidate and record the ID, source commit and URLs. Confirm builds
   remain stopped and the publication lock is in place. Report **FAIL** for
   any mismatch, including a ready draft with the old deploy still live.
