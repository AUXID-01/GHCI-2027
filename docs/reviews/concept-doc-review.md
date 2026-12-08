# Concept doc review: contradictions, gaps and over-assumptions

**Status (Dec 8, 2026):** consent items (A1, B4, and the consent side of B6) are superseded by D-20261208-nt-1, which removed consent for now. Applied in the docs and contract v1: A2 (neutral follow-ups), A3 (tracker statuses), A4 (tomorrow's step on final answers only), A7 (safety tips cited), A8 (sign-in after the first logged contact), A11 (§12 coverage), B1 (mentor acceptance by email link), B2 (her location), B5 (collapsed private details; a per-person lock is planned later) and D1 ("1 in 3" removed). Still open: A5, A6, A9, A10, A12, B3, B6–B11, C1–C6, D2–D4.

Dec 8, 2026 · Review only, not a decision. Nothing here changes the concept doc. Each item needs a team ruling, recorded in `docs/log/DECISIONS.md`.

Reviewed: [Concept Doc](../Saathi%20%E2%80%94%20GHCI%2027%20Hackathon%20Concept%20Doc.md) (treated as the problem statement), checked against [tech-notes](../tech-notes.md) and [ARCHITECTURE](../ARCHITECTURE.md). Technical choices are left to the team. Companion review: [contract-review.md](contract-review.md) (is `core/contracts.py` production-ready?).

**Verdict:** the doc is strong on *what* and *why*. It is weak in four places: what happens when she says no to consent, follow-ups versus privacy, how a mentor accepts a request, and what Saathi can actually observe or know. Several demo promises depend on things the doc never defines, and in a few places the doc breaks its own "cite everything, invent nothing" rule.

## A. Contradictions inside the docs

| # | Where | The conflict |
|---|---|---|
| A1 | §4 vs §8 | If she says no, "nothing is saved", yet she still gets Mentor and Navigator help "during that visit". §8 says advice "uses her numbers, city and business", but with no profile there are no specifics. The doc never says what "a visit" is or what may be held during it. |
| A2 | §7.1 and §10.6 vs §8 and §11 | On opening the app, Saathi says "You visited Café Aroma 2 days ago". But Saathi "never shows her private details (contacts…) unless she asks", and on a shared phone anyone may open it. |
| A3 | §7.1 vs §7.2 and §7.3 | Tracker statuses are sent / replied / meeting booked / deal. The scenarios log walk-in visits ("You visited Café Aroma"), and no status fits a visit. |
| A4 | §8 vs §6.2, §7.1 | "Every answer ends with one Tomorrow's step". Clarifying questions, the Goal Router questions, consent prompts and "I couldn't find reliable steps" can't sensibly carry one. |
| A5 | §6.2 | The Mentor answers "strictly from the stories", but its Tomorrow's step ("make 10 sample cupcakes for Friday") is Saathi's own advice. The doc doesn't say it must be labelled. |
| A6 | §6.2 step 1 vs step 7 | Curated stories are "reviewed by our team". Stories found live are "checked against our quality rules", and those rules are "to be defined" (§13). Live results get no human review. |
| A7 | §8 "Cite everything" vs §7.3 and §11 | Safety tips ("take a 50% advance"), meeting prep ("don't go below ₹350") and checklists are uncited Saathi advice. The Mentor must label general answers; the Navigator gives general advice with no labelling rule. |
| A8 | §4 and §11 vs tech-notes | Google sign-in is suggested "after she sends her first message to a contact" in the concept doc, and "after her first contact is logged" in tech-notes. |
| A9 | §8 "three big sections" vs §5 | Business Tools is roadmap. The doc doesn't say whether it appears as a tab (empty or "coming soon") or is hidden. |
| A10 | Pitch line (§4) vs §9 | "Too small for WEP", but §9 says WEP's gap is that she must explore it on her own, not size. The line overclaims. |
| A11 | §12 | "Registration, licensing, GST, compliance; match to schemes or mentors" is marked as covered "now" by Nearby Mentors. Schemes and compliance aren't covered at all, and the Mentor says "I can't confirm rules". |
| A12 | §10 vs §3 | Lakshmi speaks Kannada, but demo languages are "Kannada and/or Hindi". A Hindi-only demo breaks the persona. |

## B. Gaps the doc doesn't define

**Blocks the demo:**
- **B1. How a mentor accepts a request.** Mentors aren't Saathi users. There's no mentor-side screen, and push and WhatsApp are roadmap. Demo step 4 promises the connection "works live", so this is the biggest gap. The doc also doesn't cover consent or data handling for the mentors themselves.
- **B2. Where "nearby" is measured from.** It needs a point and a radius, but the profile only has a city. The doc doesn't say how her location is obtained or whether location needs its own consent.
- **B3. What happens when nothing is found.** Small towns are "accepted" to have thin listings (§11), but there's no defined behaviour for zero results in her town.

**Missing from the product:**
- **B4. Changing her mind about consent.** The doc has a re-ask only for saving a contact. There's no way to say yes later for the profile, no way to withdraw, and no "delete my data". DPDP requires withdrawal and erasure.
- **B5. Shared-phone account.** Saathi "remembers her on her phone", so everyone using that browser is "her". "Unless she asks" doesn't protect against a family member asking. There's no lock or switch-user.
- **B6. Minors.** Nothing on under-18 founders. DPDP needs parental consent for them.
- **B7. Scale and cost.** The theme is "Solving for Scale". The doc says "free to use" (§12) but has no cost or sustainability story, while Places, the LLM and speech services are all paid. 40 curated story cards, half from bakers, will mostly return "couldn't find" for anyone else.
- **B8. Accessibility.** The theme says "languages, abilities and incomes". The doc addresses literacy but not disability.

**Process:**
- **B9. Testing plan.** §10 lists metrics, including tests with low-literacy users, but not who those testers are, how many, or when before 20 Jan.
- **B10. Submission deadline.** Still unknown (§13), and the content deadlines depend on it.
- **B11. "Verified contacts first"** (§8, §11) is never defined. A Places listing isn't verification.

## C. Over-assumptions

| # | Claim | Problem |
|---|---|---|
| C1 | "Nearby cafés **without their own cakes**" (§7.3) | Map listings can't tell you that. Saathi can only guess. |
| C2 | "**Cheaper** supplier" (§7.2) | Listings have no prices. Saathi can only help her ask; it can't promise cheaper. |
| C3 | "Time to first contact **sent**", "she **sends**" (§4, §10) | She sends messages herself in WhatsApp, so Saathi can't see a send. Only "she logged it" is observable. The same applies to reply rate and conversions, which she reports herself. |
| C4 | A "public B2B listing site" (§7.2) | Major Indian B2B sites usually hide contact details behind a login, which clashes with the "never behind a login" rule. |
| C5 | Lakshmi "comfortable with WhatsApp", but Saathi is a browser website | Opening a website from a link is a different habit. This adoption risk isn't in §11. |
| C6 | Small-town listings "we accept this" | The core promise for small-town founders rests on these listings. Checking them by 20 Dec (§13) is a go/no-go test, not a nice-to-have. |

## D. The doc breaks its own "no invented content" rule

- **D1. §11, "1 in 3 replying is normal":** a statistic with no source. Under CLAUDE.md's rules, this exact line would fail the hardcode check if it ended up in a prompt.
- **D2. §5.2, "FSSAI basic + Udyam; GST likely not yet":** a rule claim with no citation. It's roadmap, but it's still in the doc.
- **D3. §5.1, the Idea Check numbers:** not labelled as illustrative, unlike §6.2 and §7.
- **D4. §3 statistics:** several come through secondary sites, such as a lender's blog for the Tide survey and an entrepreneur.com link without an article slug. Before judges see them, trace each to the primary report. Not checked in this review.

## E. Cross-check with the contract review

**Still holds and now sharper:** all 11 contradictions in [contract-review.md](contract-review.md) still stand. A1, A2, A4 and A8 above are the same ones. The four structural holes in the contract (state across a visit, a way for button taps to reach the feature, a hook for follow-ups when she opens the app, a safe place for Places content) all trace back to A1, A2 and section B. **The contract can't be finalised until the doc decides them.**

**New contract implications the contract review missed:**

| Doc issue | What it means for the contract |
|---|---|
| B1 Mentor acceptance | The contract only knows the founder as `user_id`. A mentor who accepts is a second kind of person the contract can't represent. Decide the product flow first. |
| B2 Location | The profile has no location field. Whatever you choose needs a consent purpose of its own. |
| B4 Withdrawing or changing consent | Confirms the advice to replace the single consent yes/no with something per purpose, which also needs "consent changed" to reach every feature. |
| A3 A visit status in the tracker | It belongs to the Navigator's own tables, but the follow-up text and the "what to agree on" flow depend on it. |
| A7 Uncited Navigator advice | The contract review's `status`/grounding idea must cover the Navigator too, not just the Mentor. Otherwise "cite everything" can't be checked. |
| A5 A Tomorrow's step that isn't from a story | The contract has one plain-text `tomorrow_step`, with nothing marking whether it comes from a story or is Saathi's own advice. |
| C3 "Sent" can't be observed | Metrics and the sign-in trigger must key off "logged". That fixes which event the events/trigger idea should emit. |
| B5 Shared-phone account | The `private` flag the contract review deferred matters more than it said. It may need to move up, depending on the decision. |

**Claims in the contract review to soften:** its "14 changes now" assumed every doc promise stands. If scope is cut (for example: no live mentor acceptance, follow-ups shown only after she asks), several of those changes become unnecessary. Decide the doc first; the contract follows.

## F. Decisions to make, in order

1. What a "visit" is and what's held during it when she says no (A1).
2. How follow-ups appear on a shared phone (A2).
3. How a mentor receives and accepts a request, or drop "live" from the demo (B1).
4. Where "nearby" is measured from, and its consent (B2).
5. Withdrawal, saying yes later, and data deletion (B4).
6. Fix the uncited content: "1 in 3", §5.2, the "WEP" line, the §12 overclaim, and the §3 sources (D, A10, A11).
7. Tracker statuses, the sign-in trigger, and a Tomorrow's step on every *final* answer only (A3, A8, A4).
