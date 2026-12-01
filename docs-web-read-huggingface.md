# web.read on huggingface.co

Seats have no network. Read Hugging Face public pages through the squad connector `huggingface-public`
(`connector_call`, anonymous, read only):

- `GET /api/models/<org>/<repo>` for model metadata (sha, license, dates).
- `GET /<org>/<repo>/raw/main/README.md` for the raw model card.

Checked read-only (both status 200): `/hexgrad/Kokoro-82M/raw/main/README.md` and
`/api/models/ResembleAI/chatterbox-turbo` (sha 749d1c1a46eb10492095d68fbcf55691ccf137cd, MIT).
github.com is not covered by this connector.
