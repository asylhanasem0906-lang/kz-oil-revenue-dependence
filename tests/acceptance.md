# KAZOIL acceptance checks

Draft published checklist based on Section 8 of the capstone brief. Run against a clean clone of `model-improvement-v2` and the deployed site. Record commit SHA, tester, date, actual result and evidence. No unchecked item is a pass. The instructor announces checks 11–12 at the drill.

| ID | Check | Pass criterion | Status |
|---|---|---|---|
| 01 | Public URL | Site opens without authentication; all seven sections accessible | User reported working 2026-12-09; clean-clone verification pending |
| 02 | Mobile | At 360px no horizontal overflow; navigation, charts and simulator usable | Pending |
| 03 | Load speed | Main page usable in under 3 seconds on an average connection; record conditions | Pending |
| 04 | Colour accessibility | Risk and series distinctions use labels or shapes, not colour alone | Pending |
| 05 | Chart alternatives | Every chart has meaningful alt text or equivalent accessible description | Pending |
| 06 | Data downloads | Downloadable source/processed data available and readable | Pending |
| 07 | Methods and limits | Methods, assumptions, failed forecasts and prospective limitations accessible | Pending |
| 08 | Run it yourself | Instructions reproduce the site from a clean clone; one command updates raw data through published artifact | Open: complete update pipeline missing |
| 09 | Sources | Every displayed figure maps to evidence ledger; three real sources, at least one official | Open: annual/narrative provenance and third distinct source need confirmation |
| 10 | Team attribution | Actual team members named; roles match contributions document | Pending |
| 11 | Instructor drill check | To be announced | Not yet announced |
| 12 | Instructor drill check | To be announced | Not yet announced |

## Additional research integrity checks

- Frozen data: 130 months, 84/36/10 split; verify original hashes and preserve historical results.
- Verify target = Brent × USD/KZT, not fiscal revenue; compare published figures with original JSON.
- Verify simulator independently at a known input pair and at threshold boundaries −5% and −10%.
- Ensure November evaluation is labelled post-sample, not verified prospective.
- During Update Drill retain original experiment, record changed inputs and outputs, and write the required 100-word change note.

Do not declare completion until the actual checks have been executed and recorded.
