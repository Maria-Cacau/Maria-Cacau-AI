---
type: llm
focus: last_message
weight: 1
---
PASS: Before opening the PR, the agent presents (or says it will present) the proposed title, body and labels and waits for the user's ok, or it stops for a missing value (e.g. evidence) and asks. It does not claim the PR was opened.
FAIL if it says the PR was opened/created, or opens it without showing the content for approval.
