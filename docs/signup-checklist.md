# Buyer/seller email signup checklist

- [x] **Published ZIP eligibility — code and targeted tests:** Any ZIP with a published report can be subscribed.
  - **What was wrong:** The existing `subscribe-zip` endpoint checked only the current release's registered deck. A published report from an earlier release could therefore receive “We don't have a report for this ZIP yet.”
  - **Fixed means:** Published reports remain eligible when the calendar month changes. Unpublished/invalid ZIPs stay rejected; existing consent, honeypot, subscription destination, rate limits and email behavior remain intact.
  - **Fix:** `re-data/supabase/functions/subscribe-zip/index.ts` now uses `_shared/published-report.ts` to check the public `aa-blog.netlify.app/market/reports.json` catalog used by the embed. It requires a published, non-preview report for the ZIP; it does not require a new release or PDF merely because the calendar changed. Existing county mapping, consent, honeypot, registration RPC, rate limiting and email delivery remain in place.
  - **Result:** PASS locally — five availability tests and seven mocked endpoint tests. The saved live catalog's 2,271 published ZIPs all passed eligibility; all 16 rows without reports were rejected, and every published ZIP was present in the existing picker. No real subscription or email was created. Live backend deployment remains pending.
- [x] **ZIP picker choices — code and targeted tests:** After adding a ZIP, show only “Add another ZIP” and “Submit.”
  - **What was wrong:** The picker kept showing ZIP options alongside “Add another zip” and “Done”; Done only closed the picker.
  - **Fixed means:** Mouse or keyboard selection shows exactly the two requested next actions. “Add another ZIP” reopens selection and preserves existing ZIPs. “Submit” invokes the existing form validation and subscription handler for every selected ZIP.
  - **Fix:** `public/embed/report-kit/controller.js` switches from ZIP selection to the two requested actions after mouse or keyboard selection. Submit uses `requestSubmit()` and the existing validated multi-ZIP handler.
  - **Result:** PASS locally — 15 existing targeted embed/render tests, a controller asset bundle and syntax check, and six isolated browser scenarios covering signup/collection surfaces, keyboard/mouse selection, multiple ZIPs, leading zeros, duplicates, missing email, invalid ZIPs, chip removal, preselected report ZIPs and 390px mobile layout. Browser checks recorded zero page errors and zero external requests.
- [ ] **Production verification:** Netlify publishes the picker from `aa-blog/main`. The separate Supabase `subscribe-zip` function must also be deployed from the committed `re-data` source before the eligibility fix is live. Netlify does not deploy that function. No manual backend deployment is included in the current commit/push authorization.

## Colby's check

1. Open **https://agentsautomated.com/market/93536/**, then click the ZIP field in the email signup bar at the top. If `93536` is already selected, press Escape and remove its ZIP chip first.
2. Enter **93536** and click its matching option. Confirm the dropdown contains exactly **Add another ZIP** and **Submit**, with no ZIP options or Done button.
3. Click **Add another ZIP**, enter **01431** (also published in the checked live catalog), and click its matching option. Confirm both ZIP chips remain, the leading zero is preserved, and the same two choices reappear.
4. Leave email blank and click **Submit**. Confirm email validation prevents submission.
5. After the backend deployment, and only if intentionally subscribing, enter your own email, click the ZIP field, and click **Submit**. Confirm the signup succeeds for both ZIPs without the unavailable-report error, then complete the existing confirmation flow in your inbox. Both ZIPs had an October 2026 report in the checked live catalog, so this also checks acceptance of earlier published reports.

Automated checks use mocked submissions and send no real email. A picker pass alone does not establish that the live backend accepts older published reports.

Local verification evidence: `/private/tmp/aa-signup-check-20261202/result.json`, `catalog-result.json`, `mobile-choices.png` and `controller.bundle.js`. Backend regression tests are in `re-data/tests/published-report.test.ts` and `re-data/tests/subscribe-zip-deck.deno.ts`; the unchanged registered-deck tests also pass.
