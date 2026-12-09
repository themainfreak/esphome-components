# web.read on huggingface.co

Seats have no network. Read Hugging Face public pages through the squad connector `huggingface-public`
(`connector_call`, anonymous, read only):

- `GET /api/models/<org>/<repo>` for model metadata (sha, license, dates).
- `GET /<org>/<repo>/raw/main/README.md` for the raw model card.

Checked read-only (both status 200): `/hexgrad/Kokoro-82M/raw/main/README.md` and
`/api/models/ResembleAI/chatterbox-turbo` (sha 749d1c1a46eb10492095d68fbcf55691ccf137cd, MIT).
github.com is not covered by this connector.

## Handoff for task 2076 (home#216)

Task 2076 can use this connector itself: call `connector_call` with connector `huggingface-public`
(a squad connector; no extra grant needed beyond the squad's scopes).

The two model cards were also read for it and posted to home#216
(https://github.com/themainfreak/home/issues/216#issuecomment-7319860827), read 2026-12-01:

| Model | Repo sha | Created | Last modified | License |
| --- | --- | --- | --- | --- |
| hexgrad/Kokoro-82M | f3ff3571791e39611d31c381e3a41a3af07b4987 | 2024-12-26 | 2025-04-10T18:12:48Z | Apache-2.0 |
| ResembleAI/chatterbox-turbo | 749d1c1a46eb10492095d68fbcf55691ccf137cd | 2025-12-02 | 2025-12-15T15:56:20Z | MIT |
