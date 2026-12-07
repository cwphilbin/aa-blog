# Monthly content standard

This document is the monthly-content contract for aa-video-pipeline,
customer_housing_analysis, re-data, and aa-blog. Current explicit
user instructions below supersede conflicting historical implementations; an old
implementation is not permission to restore a rejected rule.

Every task must read CONTENT_STANDARD.md first. Never change or violate any rule
in it unless the prompt explicitly names that rule and says to change it. Change
only what the prompt asks; everything else stays exactly the same.

## CS01 — One factual master

- The PDF deck and its registered payload are the master for long-form video,
  Shorts, blog, email, embed, market pages, and YouTube metadata. Read the same
  verified report package; never create independent channel statistics.
- Facts, rounding, comparisons, directions, units, salience selection, identities,
  dates, and contact details come from code and stored data. AI writes natural
  sentences around those facts for long-form, blog and email. Shorts use the
  code-locked CS05 template instead of an AI writer. AI must not invent numbers, names, quotes, news,
  agents, explanations of causes, predictions, or unavailable observations.
- Preserve page order and the registered chart series. Omit unavailable optional
  pages consistently across channels; hold required missing data. Never fill a
  gap with zero, reverse-engineer a prior observation from a rounded percentage,
  manufacture posts, or substitute an old report to fill a quota.
- Redfin three-month observations keep their actual semantics: sales are a
  three-month total, days on market is the provider's median, asking groups are
  provider percentages rather than invented counts, and county comparisons use
  the matching observation window. Keep existing eligibility and source filters.
- The current Redfin layout omits mortgage, price reductions, recent-sales
  examples, and quote pages. Local happenings appears only when supplied and
  grounded in the existing news source. Do not restore retired pages or change
  calculations, source providers, data windows, schedules, or publishing rules.

## CS02 — Stored geography, everywhere

- re-data/data/AA_zip_neighborhoods.csv is the approved 2,287-ZIP name list,
  alongside data/county_zips.csv. The shared territory_zip_lookup.json distributes
  its exact name_1, name_2, and full fields. Other pipelines consume those fields;
  never ask AI to generate or abbreviate names or maintain a competing name list.
- ZIPs are validated five-digit strings, including leading zeros.
- Written display is `name_1 & name_2 (ZIP)` when name_2 exists, otherwise
  `name_1 (ZIP)`. Under a real length limit use name_1 only; never drop the ZIP,
  truncate a stored name, or invent a nickname.
- Apply names to the cover, channel headlines, first sentence, long-form and
  Short narration, blog title/H1/meta, email subject/header, market-page title and
  meta tags, YouTube title/description, and chart legends. Preserve existing URLs.
- Spoken geography is `East Sacramento, 95816` or `Hancock Park and Larchmont,
  90004`. Shorts use the exact CS05 full-name/source-month opening, without a
  spoken ZIP number or the word `ZIP`. Never say
  `ZIP code`. The second long-form slide must not repeat the ZIP.
- YouTube descriptions include county and all distinct names in full once,
  naturally; do not repeat a list in multiple paragraphs.

## CS03 — Voice and pace

- Inworld TTS-2 Flash (`inworld-tts-2-flash`) only. Alex is the male voice; Ashley
  is the female voice and default when a preference is absent. Respect the saved
  agent preference. Do not substitute another provider, model, or voice.
- Normal conversational pace, audio playbackRate 1. Never accelerate audio,
  truncate a sentence, or silently relax a duration check to fit a Short.
- Written domains remain agentsautomated.com outside Shorts. Shorts display
  `AgentsAutomated.com` on screen, in captions and descriptions; spoken audio may expand it to
  `agents automated dot com`. Reuse unchanged measured audio when text, voice,
  model, and style match exactly.

## CS04 — Number and date display

- Prices use compact dollars: `$1.28M`, `$520K`, including county figures such as
  `$920K`, never `$920,384`. Under one million use whole thousands; million
  figures use at most two decimals, without unnecessary trailing zeros.
- In Shorts only, spoken money expands compact units naturally (`$1.28 million`,
  `$520 thousand`); captions retain `$1.28M` and `$520K`. Spoken and captioned
  YoY percentages round to whole numbers. In Shorts, every absolute change below
  1% is unchanged, including true zero; use the exact CS05 unchanged sentence
  without a per-stat takeaway, never `less than 1%`. The Short always opens on
  homes sold, including when sales are holding steady; it is not salience-selected.
- Price per square foot uses whole dollars, e.g. `$759` and `$589`, with thousands
  separators when necessary. Formatting belongs in code, before channel output.
- Visible report dates show the report month and year only, e.g. `October 2026`,
  not a day. Shorts instead use the two-line month/area header specified in CS05.
  The dated three-month footnote below is required separately on stat slides;
  a sales-count sentence may name the actual three-month range. The YouTube title suffix may use the
  explicitly approved compact form `Oct 2026`. Never use the render date as the
  report date. Charts retain suitable monthly/year axis ticks.
- Chart/report footnote is exactly `*3 months ending <Month YYYY>`, derived
  from the source PERIOD END, e.g. `*3 months ending November 2026`. Never
  describe these observations as a rolling average. ZIP observations cover the
  three calendar months ending in that period month: homes_sold is a total of
  closed sales; median_sale_price is the median final sale price; median_ppsf
  is the median of sold homes’ sale prices per square foot; median_dom is the
  median listing-to-contract time for homes going under contract in the window.
  Medians are not averages of three monthly medians. Preserve source numbers.
  Never attribute a window count to one month (`30 homes sold in October`).
  Say `30 homes sold from August–October` or `in the 3 months ending October`,
  deriving the exact window in code, including year rollover. Apply the period
  to slides, long-form/Short narration and captions, blog, email and YouTube
  descriptions. The Short can establish the shared window once; normal voice pace remains unchanged. Stat slides retain the footnote; the Short story and CTA
  cards omit it. Shorts have no duration cap or stat-drop fallback. Never show or say
  `Source: Redfin` or `Redfin` in customer-facing output:
  blog, email, subdomain, embed, YouTube descriptions, decks, or video speech and
  slides. Keep the underlying provider and internal source identifiers unchanged.
- Keep AA branding: navy #001F3F, chart/body ink #373D3F, gray background #F5F6F7,
  white content surfaces; retain existing metric up/down/neutral colors and
  series colors. Preserve the approved fonts for each existing surface and the
  native Shorts design rather than performing a redesign.

## CS05 — Locked native Shorts, three stats, one story and one CTA

- Keep v4 native 1080×1920 gray framing, registered ZIP/county charts, aligned
  legends, exact captions, literal values, both names/ZIP and normal Inworld pace.
  No AI Short writer, word budget, duration cap, name fallback or stat dropping.
- Header on every slide: `[Month] Market Report for:` / `name_1, name_2 (ZIP)`.
  Both lines use DeckRoboto 40.5px, weight 700, #4A4A4A. Month is the source month.
  No county or separate year line. No per-slide or per-length font changes.
- Fixed stat type scale: metric title 62px/800, current value 112px/800 (navy),
  change chip 32px/750. Chip sits to the right of the value and says
  `up [whole percent] from last year`, `down [whole percent] from last year`, or
  `unchanged from last year`; green up, red down, navy unchanged. The hook uses
  its current value too. Remove the separate annual-comparison label.
- Exactly three stat slides in the fixed homes sold → homes for sale → median
  price order, then the existing What it means slide, then the single-CTA page.
  The Short opening is not salience-selected; other channels keep their existing
  CS08 salience rules. Required missing sales, inventory or price data blocks it.
- Slide 1 is exactly `[name_1 and name_2] [Month] Market Report: [tease] Listen
  to find out why. [count]
  homes sold in the 3 months ending [Month], [up/down whole percent] from last year.`
  Use both stored names and the source month, no spoken ZIP or name fallback.
  The homes-sold stat sentence after the opening stays unchanged. Select the tease from
  this fixed table keyed by homes-sold direction / median-price direction:

| Homes sold | Price | Exact tease |
| --- | --- | --- |
| up | up | sales and prices are both up. |
| up | down | sales are up, but prices are down. |
| up | unchanged | sales are up, and prices are holding steady. |
| down | up | sales are down, but prices are up. |
| down | down | sales and prices are both down. |
| down | unchanged | sales are down, and prices are holding steady. |
| unchanged | up | sales are holding steady, and prices are up. |
| unchanged | down | sales are holding steady, and prices are down. |
| unchanged | unchanged | sales and prices are both holding steady. |

- Slide 2 is exactly `And just [count] homes are for sale, [up/down whole percent].`
  When homes for sale are up, omit only `just`: `And [count] homes are for sale,
  up [whole percent].` Keep `just` when inventory is down or unchanged.
- Slide 3 is exactly `Which puts the median price at [price], [up/down whole percent].`
  The explicitly requested `Which puts` transition is fixed narration, not an
  independently generated causal claim. Only slide 1 repeats `from last year`
  for a nonzero direction; all three unchanged comparisons use the phrase below.
- An absolute annual change below 1% is unchanged: say `about the same as last year`
  in place of the entire up/down comparison, including on slide 1. No per-stat takeaways. Money, caption rounding, source dates,
  native series, normal voice/playbackRate 1 and no count-up remain enforced.
- Follow the third stat with one `What it means` slide. Compose its exact text
  from the three deterministic parts below. Use the absolute-under-1% unchanged
  rule for price, homes for sale (S), and homes sold (H); no AI writer or
  27-sentence lookup table. Validate the report's long-form facts first; never
  change long-form, blog or email copy to create the Short.
  Story/CTA body type stays 42px/400; titles stay 62px/800.
  Lay out What it means with the same text container and typography as the CTA:
  absolute top 210px, bottom 440px, left/right 80px; flex column, vertically
  centered, left-aligned text, 36px gap; title line-height 1.18 and body 1.3.
  Keep its text, header, captions and footer unchanged.

Part 1 — exact opening, keyed by homes for sale (S) / homes sold (H):

| S | H | Exact opening |
| --- | --- | --- |
| down | up | Fewer homes are for sale and more are selling |
| down | down | Fewer homes are for sale and fewer are selling |
| down | unchanged | Fewer homes are for sale |
| up | up | More homes are for sale and more are selling |
| up | down | More homes are for sale and fewer are selling |
| up | unchanged | More homes are for sale |
| unchanged | up | More homes are selling |
| unchanged | down | Fewer homes are selling |
| unchanged | unchanged | Supply and sales are holding steady |

Part 2 — append the exact price clause, including punctuation:

| Price | Exact clause |
| --- | --- |
| up | , while prices are rising. |
| down | , while prices are falling. |
| unchanged | , while prices are holding steady. |

Part 3 — append one space and the exact score-selected sentence:

- Buyer points: price down, S up, H down — one point for each true condition.
- Seller points: price up, S down, H up — one point for each true condition.
- Buyers ahead: `Buyers have more room to negotiate, and sellers should price to the market.`
- Sellers ahead: `Sellers have the edge, and buyers should be ready to move fast.`
- Tied: `It's a balanced market, so buyers and sellers should lean on recent sales to set price.`

- A dedicated CTA page follows the story. There is exactly one CTA, spoken and
  shown in full on the page. No second CTA, separate report offer or phone-call
  CTA may remain on that page. Keep its existing typography, header and photo.
- Without an agent, use exactly `Agents: local buyers and sellers are looking
  for help right now. Sponsor this market report at AgentsAutomated.com.`
  Use the existing homepage URL `https://AgentsAutomated.com` with the current
  CS12 Short UTM tags. Say `agents automated dot com`. Any existing no-agent
  recruiting bar repeats this same CTA, never a different offer.
- With an agent, use exactly `Buying or selling in [name_1 and name_2]? Sign up
  for your free monthly market report at AgentsAutomated.com/market/[ZIP].`
  Use both stored neighborhood names and the existing market URL with current
  CS12 Short UTM tags. Say `agents automated dot com slash market slash [ZIP]`.
  Keep the saved agent name, photo and phone in the stat-slide bottom bar as now.
- Preserve stat/story footer layout and the saved agent identity. Stat chart
  period footnotes remain `*3 months ending [Month YYYY]`. Story and CTA cards
  have no stat/chart or period footnote. Captions retain the exact written
  transcript; domains display `AgentsAutomated.com` with natural spoken paths.
- Check actual DOM every frame and opening/middle/closing samples for each scene:
  fixed font sizes/weights, value/change/caption binding, scene/chart order,
  header, legend alignment, exact selected story and single-CTA end card. No
  separate comparison label or per-stat takeaway may reappear. Measure and
  report the complete encoded duration, including story and the spoken CTA.
- New review output still requires explicit approval. No baseline update, deploy,
  publication or other channel changes are authorized by this template work.

## CS06 — Chart history and labels

- Five-year history appears on median-price and active-listings charts only.
  Keep the approved recent-history window on all other charts. Native Shorts
  visuals use their own scene data rather than deck chart images.
- Legends show the stored display name and ZIP, e.g.
  `Hancock Park & Larchmont (90004)`, alongside the existing county label.
- Keep the visible five-year annotation already in the approved deck unchanged.
  Add no new five-year slide copy. On those two long-form chart beats also say
  the code-computed five-year change, e.g. `and down 10% from five years ago`.
  Derive it from the real five-year baseline; report unavailable data honestly.
- Preserve axis meaning, dates, series, numeric direction, existing chart type,
  and the approved treatment of above/at/below asking and list-versus-sold ratios.

## CS07 — Natural narration from verified facts

- Sound like a local agent explaining the market. On each ordinary chart state
  the meaningful number, relevant year-over-year change, and one grounded buyer
  or seller implication. Do not simply recite all values printed on a slide.
- Never use `historical` in customer-facing output. Say `The median days on
  market is 54…`, retaining the actual number and the existing comparison and
  practical meaning. This wording change does not change the metric or data.
- Never say `minus`, `plus`, `ZIP code`, or a signed numeric expression. Say
  `down 2.1% from this time last year` or `up 4.6% from a year ago`; speak zero
  change as unchanged. Avoid the rigid `X versus Y a year ago (±%)` template in
  every channel. Do not read parentheses, arrows, signs, or technical units aloud.
- Code supplies and validates the numerical facts; AI may vary sentence
  structure around them without changing their values, metric, time period,
  comparison, or direction. Numerical validation must support natural wording;
  it must not force the old fixed sentence back into output. This natural
  variation applies to long-form, blog and email; Shorts follow locked CS05.
- Above/at/below asking is an explicit exception to reading numbers: narrate one
  verified takeaway, e.g. `most homes sold below asking, more than last year`.
  Determine the dominant group and its direction from real shares; never infer
  a majority from a group below 50%.
- Explain list price versus sold price in plain words, e.g. `homes are selling
  for about 3% under their asking price`. Compute the distance from 100 and its
  over/under direction in code; distinguish original and final asking when used.
  This sale-to-list / asking-price line is the approved exception to requiring
  a change versus last year. Keep its current asking-price gap and one grounded
  buyer/seller takeaway; do not change approved content to add a YoY claim.
  No `percentage points` or `relative` jargon in public prose.
- Enforce no greeting, approved section order, verified numbers/comparisons and
  a buyer/seller takeaway for each ordinary stat in long-form, blog and email.
  Preserve the nonnumeric asking-mix and sale-to-list YoY exceptions above.
  Blog uses the report section order; email keeps its approved first-three-stat
  excerpt. Contact/recruiting CTAs must be the approved channel CTA. Reject banned
  words and alternate CTAs. Failed jobs regenerate through the normal path,
  bounded to three job failures; only exhausted jobs appear as Needs attention
  with a reason in the 5 AM status email. Successful retries are not errors.
- Keep the approved realtor introduction and saved contact CTA; remove the
  redundant ZIP on slide two. Preserve agent identity and the separate county
  recruiting behavior for an unclaimed territory.

## CS08 — Headline, subject, and opening

- Email subject and shared blog/email headline use exactly
  `<full neighborhood name> (<ZIP>) <stat> <direction> <X>% vs last year`, e.g.
  `Hancock Park (90004) home values fell 26.3% vs last year`. Select the striking
  verified statistic using the existing code salience rule; do not change data.
  If its headline still exceeds its ZIP’s character limit after the stored-name fallback,
  try the next-strongest available verified statistic in that same order until
  one fits. Preserve the existing stable tie order, format, and precision;
  never invent or abbreviate a name, statistic, or comparison to make it fit.
- Use the full stored `name_1 & name_2` when name_2 exists, else name_1. Maximum
  80 characters including spaces and punctuation, for every ZIP. Always try
  both stored names; only when the full headline exceeds 80 characters use
  name_1 alone. The former five-ZIP exception is superseded. Never drop ZIP or abbreviate a stored name.
  No `YoY`, semicolon, advice clause, second statistic, or invented comparison.
  The practical meaning remains in the opening; do not append it to the headline.
- The opening is one sentence, at most 25 words, grounded in that selected fact
  and implication, with the place and ZIP. Do not repeat a boilerplate welcome,
  list unrelated metrics, or use the old multi-sentence TL;DR template.
- Blog, email, embed, market title, and metadata share the factual headline/summary
  contract and code-formatted figures. The long-form opening matches the existing
  PDF cover home-price statistic; the blog/email lead selects the strongest stat.
  Both AI-written openings have at most 25 words. The locked Short hook instead
  follows the fixed homes-sold story in CS05, without using the salience selector. These scoped channel adaptations do not
  authorize a second factual writer or an unrequested deck-cover metric change.

## CS09 — Reader and agent CTAs

- Do not include the bottom reader block `Own a home, or thinking of buying or
  selling in [names]? Get this report every month.` or its associated signup
  button in blogs, subdomains, embeds, or emails. Reject either the block or
  its `Get this report every month` / `Get next month’s report` button.
- Preserve separate agent contact and county recruiting CTAs.
  Unowned report pages show a bottom `For real estate agents` section inside
  the existing content card, using the page's heading/button styles. Its button
  is exactly `Claim this ZIP's market reports`, linking to the existing homepage
  `https://agentsautomated.com`. Reports with an agent keep their existing contact CTA.
  Shorts use the single narration/end-card CTA in CS05; other channels keep
  their existing contact and county recruiting CTAs.
  Agent contact uses the actual current seat, saved contact method, name,
  brokerage, photo, and real formatted phone. Never substitute TEST identity in
  production. Unclaimed territory keeps AA branding and existing recruiting.
- Preserve existing signup consent, honeypot, county/ZIP selection, and backend
  behavior. Review pages cannot create subscriptions, send messages, or submit
  real forms. Do not change seat assignment or signup destinations.

## CS10 — Blog, email, embed, and market presentation

- All report content is inside ONE white content card on a gray background in
  blog, email, and embed. Images, sections, agent identity, CTAs, and buttons do
  not each get separate white boxes. Preserve responsive spacing and readability.
- On blog and subdomain pages the global Agents Automated header scrolls away;
  the email signup bar stays at the top of the screen while scrolling. Preserve
  those pages exactly when changing the embed.
- The drop-in embed has no global Agents Automated header: it lives inside the
  host website. Its signup bar is inside the existing white content card, the
  same width as that card, and stays at the top of the card area while scrolling.
  Constrain it to the card, including when the host page scrolls an auto-height
  iframe. Verify collection and report views in the actual embed browser.
- The embed review is the actual drop-in agent snippet running on a sample
  agent webpage, not the hosted blog page placed in an iframe. Use the existing
  embed implementation and its isolation, URL hashes, and attribution behavior.
- Keep market URLs/slugs, canonical URLs, archive behavior, current-seat/byline
  attribution, author/schema handling, pagination of nine when enough real
  reports exist, and unavailable states. Do not manufacture historical posts.
- Title, H1, description, Open Graph/Twitter metadata, and image alt text carry
  the stored geography. "Month in focus" shows the ZIP's Short; if none, its
  long-form; otherwise the existing unpublished message.

## CS11 — YouTube titles

- Long-form and Shorts follow the same factual local-title pattern:
  `[Place] [metric] Down/Up [magnitude] in a Year (ZIP) | Mon YYYY`, e.g.
  `Hancock Park Home Prices Down 26% in a Year (90004) | Oct 2026`.
- Lead with stored place and the most striking verified number. Use accurate
  curiosity through the real change and its implication, never sensationalism,
  unsupported predictions, an invented cause, all-caps shouting, or emoji.
- Hard maximum 100 characters. Aim to put place, metric, striking number, and ZIP
  within the first 60–70 characters; actual visible truncation varies by surface.
  Use name_1 if both names do not fit the visibility target or hard maximum.
  Keep ZIP and report month. Do not append unnecessary `Market Update` or Shorts
  boilerplate that pushes the useful information out of view.
- A rounded whole-percent title may use code rounding (26.3% → 26%); narrative
  facts retain the code's approved precision. Never round a nonzero change to a
  misleading zero or change direction.

## CS12 — YouTube descriptions

- Begin with one plain-English summary sentence about the actual report,
  identifying stored names, ZIP, county, and the meaningful result. Include any
  additional full-column names once, naturally, without a repeated keyword list.
- Follow with four or five distinct key stats in natural wording, each from the
  same verified deck facts. No repeated summary/stat, duplicate nonempty lines,
  rigid versus templates, signed numbers, `percentage points`, or `relative`.
- Then put the existing market-page link and the separate actual agent CTA.
  Format phones as `(916) 212-8640`. For an unclaimed ZIP use the existing county
  recruiting CTA instead of inventing an agent or phone. Keep the dated three-month
  footnote; never include the prohibited provider credit or `historical` wording.
- Keep the first lines useful before Show more. Do not bury the summary under
  links, hashtags, boilerplate, or a verbatim duplicate of the title.

- Shorts descriptions display `AgentsAutomated.com`; under-1% Short statistics
  use the CS05 unchanged wording. Long-form descriptions remain unchanged.
- For new uploads only, tag every agentsautomated.com description link with
  `?utm_source=youtube&utm_medium=longform&utm_campaign=<YYYY-MM>&utm_content=<ZIP>`
  for long-form, or
  `?utm_source=youtube&utm_medium=shorts&utm_campaign=<YYYY-MM>&utm_content=<ZIP>`
  for Shorts. Use the report month and five-digit ZIP. Preserve all other title,
  description, CTA, and video content. Never edit already-posted videos.

## CS13 — Mandatory deploy gate

- **aa-blog ownership boundary:** aa-blog releases use its repository-local
  `content_gate.py` for aa-blog pages, feed and public functions only. Preserve
  the factual, numerical, geography, date, headline, CTA, image, URL, exact
  approved-output, privacy and actual desktop/mobile browser checks on those
  outputs. Its registered report inputs and approved web references remain
  mandatory. Do not render/decode Shorts or long-form videos, compare video
  frames/audio/durations, inspect sibling working trees, or require sibling
  checkouts for an aa-blog release. Validate the embedded long-form link as
  part of the web page; video production checks remain in aa-video-pipeline's
  gate. The full multi-channel requirements below continue to apply to the
  repositories that produce those outputs.
- Use targeted tests while working. For changes to what content shows, run the
  full baseline gate once immediately before an authorized deploy, before any
  upload or publish. Other changes use targeted checks. Fail closed on missing
  prerequisites; standalone tests do not replace the required content gate.
- The full gate renders the real 90004 no-agent and 93536 agent fixture chain
  using candidate code and inspects all eleven artifacts and provenance. It
  validates literal locked Short copy/captions/chart order and actual encoded
  duration, plus CS07 long-form/blog/email structure and approved CTAs. An
  approved-output failure must be reported, never repaired by changing approved
  content or weakening a rule without the user’s decision.
- Block on a Short missing any of its three stats/story/single-CTA card or any deck-chart/page
  image in its visual scene; forbidden spoken words/signs; slide narration that merely reads all its
  numbers; missing factual meaning; title/subject/opening limit failure; more
  than one white content card; a header that stays on screen or a signup bar
  that scrolls away on blog/subdomain/embed; the prohibited bottom reader block
  or its button on those surfaces or email; duplicate description
  lines; missing required geography; wrong voice, model, or accelerated audio.
- Also block if `Redfin` or `historical` appears in any customer-facing text,
  metadata, narration, PDF slide, or native video scene. Inspect actual rendered
  browser/scene text and PDF text. Block a headline/subject containing `YoY`, a
  semicolon, more than the CS08 80-character limit, or a different CS08 pattern/name fallback.
- Block an undated/old rolling-average footnote, a footnote whose ending month
  differs from the source period, a single-month claim for a three-month count,
  or count narration without the actual three-month window. Check real PDF,
  native Short scene text, narration, blog, email and YouTube descriptions.
- Inspect measured encoded duration, native composition identity/visual inputs,
  structured numerical validation, actual browser layout/scrolling, metadata,
  and full media decode. Source-string assertions alone do not prove a render.
- Record failures clearly with the rule ID and affected asset. Tests must include
  deliberate violating fixtures to prove the gate rejects them. No provider,
  model, TEST-mode, missing-baseline, environment-flag, or legacy-route bypass.
- Commit and push task-only changes in each repo before any authorized deploy.
  Do not stage unrelated work. A task without explicit deployment permission
  ends with private review artifacts, never production actions.

## CS14 — Review delivery and approval baseline

- **aa-blog-only releases:** retain the existing approved blog, actual drop-in
  embed and subdomain web references. The separate
  `approved-content-baseline/aa-blog/manifest.json` binds those exact references,
  registered report inputs, aa-blog source, feed/adapter/function snapshots,
  approval evidence and the existing desktop/mobile browser measurements.
  Missing or unapproved own-output changes block release. It has no automatic
  approve/update mode. Video, email and YouTube artifacts belong to their
  producing repositories and are not aa-blog release prerequisites. The
  eleven-file delivery below remains the multi-channel review workflow.
- Refresh only ~/Desktop/AA-review/FINAL-redfin/ with exactly:
  1-long-form-agent.mp4, 2-long-form-no-agent.mp4, 3-short-agent.mp4,
  4-short-no-agent.mp4, 5-blog-agent.html, 6-blog-no-agent.html,
  7-email-agent.html, 8-email-no-agent.html, 9-blog-embed.html,
  10-subdomain.html, and 11-youtube-metadata.txt. Agent = 93536; no agent = 90004.
  The metadata file covers all four videos. Back up before replacement; keep
  supporting artifacts outside this review folder. Publish nothing, send nothing.
- Report each of the sixteen review issues and its fix and enforcing rule.
  Treat native restoration and its scene/caption enforcement as one combined Shorts
  issue; the remaining issues correspond to prompt items 6–20.
- PART H IS PENDING USER APPROVAL of these rebuilt review files. Do not label the
  present or previous review approved, copy it as an approved baseline, or silently
  accept new output. After explicit approval, save all eleven files as the approved
  baseline in each repo, with content hashes and rendering/input provenance.
- Future deploys that change what content shows re-render both ZIPs once
  immediately before deploy and compare with that approved baseline. Any unrequested change in layout, native Shorts format or unapproved duration change,
  voice, wording style, titles, CTAs, or charts blocks deployment and is reported.
  Task-specific explicit exceptions identify the exact requested rule/assets;
  they do not waive unrelated differences. The baseline changes only after the
  user approves new review files. No automatic baseline update on deploy.

## Evidence and precedence

The 2026-11-17 correction explicitly removes provider credit and the word
`historical` from customer-facing output and restores the CS08 headline format.
It supersedes earlier source-credit and headline-advice wording only; all other
approved rules remain unchanged. Internal data provenance still identifies the
original provider and retains its existing calculations and source filters.

The current scoped restoration selects the Nov 7 gray Shorts frame with native
charts and the scrolling header/sticky signup behavior, and removes the bottom
reader CTA from blog/subdomain/embed/email. These instructions supersede the
conflicting Shorts, signup-position, and reader-CTA clauses only.

The 2026-11-16 content-lock prompt explicitly replaces older PDF-chart Shorts,
40–50-second targets, signed comparison recitation, separate section cards,
fixed signup bars, ZIP-code speech, and generic YouTube metadata. All unrelated
behavior stays unchanged. The current eleven-file delivery replaces older
two-Desktop-PDF review instructions for this task. Superseded/rejected notes are
historical evidence, not active rules.

Prior rules are evidenced by pipeline commits 73f91b7/f3a8284/369dd8f (native
territory-aware scenes), 4704d97/a800bb6/96492af/a26e3a2/917caa4 (PDF master and
fact checks), 36d97c1/d9cec17/4b73229 (buyer/seller meaning, intros and CTAs;
later chart-slide/voice specifics superseded), f4a903b (Inworld), 89f65ed
(one-stat headline), 1038219/808dab5/811fac2 (Redfin windows/comparisons), and
637c7cc/afd7f22 (stored names). Also reviewed: docs/county-pipeline.md, the
customer deck/review notes, aa-blog/review/review-notes.txt, re-data display/email
handoffs, and AA-review/PROMPTS/2-aa-video-pipeline-shorts.txt. That older prompt's
deck-chart treatment is superseded by CS05; do not silently carry it forward.

Current research, checked 2026-11-16: YouTube recommends accurate, succinct
titles with important words first, and useful descriptions before Show more.
Applying that to local market content means leading with the real place and
verified change. The 60–70-character visibility target and exact title/description
formats above are project rules, not guarantees about every YouTube surface.

- https://support.google.com/youtube/answer/12340300?hl=en
- https://support.google.com/youtube/answer/12948449?hl=en
- https://blog.youtube/creator-and-artist-stories/youtube-shorts-deep-dive/
