[한국어](README.md) | **English**

# System Monitoring

Assess workflow readiness, identify missing data dates and dependency failures, and provide bounded recovery recommendations.

## Implementation — offline-tested reference

[health.py](health.py) takes an externally validated list of expected/completed dates, stage-completion statuses, simulated ticket status and a retry budget. It reports missing dates, failed dependencies and nonterminal tickets. It recommends a data retry only while the budget permits; otherwise it reports escalation. An active or uncertain order causes a reconciliation/manual review request, never an automatic resend. Readiness does not grant execution permission.

This is an advisory monitor, not an installed schedule or process supervisor. Expected dates and completed-date evidence must come from a verified exchange calendar and data-validation workflow; the caller must persist retry counts and verify job status. Scheduling, real process monitoring, automatic restart orchestration and operational alert delivery remain pending implementation.

See [the offline example](../demo.py) and the [suggested KST schedule](../README.en.md#suggested-schedule-kst-utc9).

[Back to Trading Systems](../README.en.md)
