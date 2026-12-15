# Browser frontend

The responsive browser application lives in `index.html` and `static/`.
Django serves the page and its same-origin REST API, so a separate frontend
development server is not required.

The current interactive demo includes sign-in, the student course catalog,
eligibility feedback, course enrollment and the refreshed student schedule.
The student, instructor and administrator portal views provide supporting
screens for the wider prototype.

The frontend uses synthetic sample data only. See the root README for setup
and [the demo walkthrough](../docs/DEMO_SCRIPT.md) for the presentation flow.
