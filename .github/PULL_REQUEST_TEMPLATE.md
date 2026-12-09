# What does this implement/fix?

<!-- Quick description and explanation of changes -->

## Types of changes

- [ ] Bugfix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] New developer-facing feature (adds functionality for component developers; no end-user configuration change)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected) — [policy](https://developers.esphome.io/contributing/code/#what-constitutes-a-c-breaking-change)
- [ ] Developer breaking change (an API change that could break external components) — [policy](https://developers.esphome.io/contributing/code/#what-is-considered-public-c-api)
- [ ] Undocumented C++ API change (removal or change of undocumented public methods that lambda users may depend on) — [policy](https://developers.esphome.io/contributing/code/#c-user-expectations)
- [ ] Code quality improvements to existing code or addition of tests
- [ ] Other

**Related issue or feature (if applicable):**

- fixes <link to issue>

**Pull request in [esphome.io](https://github.com/esphome/esphome.io) with documentation (if applicable):**

- esphome/esphome.io#<esphome.io PR number goes here>

**Pull request in [developers.esphome.io](https://github.com/esphome/developers.esphome.io) with developer documentation (if applicable):**

- esphome/developers.esphome.io#<developers.esphome.io PR number goes here>

## Test Environment

- [ ] ESP32
- [ ] ESP32 IDF
- [ ] ESP8266
- [ ] RP2040/RP2350
- [ ] BK72xx
- [ ] RTL87xx
- [ ] LN882x
- [ ] nRF52840

## Example entry for `config.yaml`:

```yaml
# Example config.yaml

```

## Checklist:
  - [ ] The code change is tested and works locally.
  - [ ] Tests have been added to verify that the new code works (under `tests/` folder).

If user exposed functionality or configuration variables are added/changed:
  - [ ] Documentation added/updated in [esphome.io](https://github.com/esphome/esphome.io).

## Live checks (squad homeassistant changes only; other PRs delete this section)

The rules and the record format are in [LIVE_CHECKS.md](https://github.com/themainfreak/esphome-components/blob/main/LIVE_CHECKS.md), the single source of the rules. The block below is a verbatim copy of its record block, kept here only so it shows in the PR body: a test (`tests/script/test_check_completion_record.py`) fails when the two differ. Fill the block in place before review and keep only one `Status:` line; never leave it beneath another record. Write each live item's expected entity and value now. Keep the status "ready for merge, not complete" until every post-deploy read has run and matched. Quote only the state or value a read needs (entity ids only where the read needs them), never names, rooms or hosts.
`python3 script/check_completion_record.py <file>` always checks the record format (required lines, no unfilled `<...>` placeholder, a real Undos entry, a non-empty Expected line, one Status line). When a completion is claimed it also checks that the reads match and the post-deploy read has a time and output; a "ready for merge, not complete" record skips those two. The script does not run in CI, and enforcement at the seat is requested as fleet task 2801 (it covers fleet task 1303, `live-checks-pack`), which has not been confirmed as landed, so the rule is not yet enforced by a machine here.

```
Live items: <each live item from the acceptance criteria, or "none">
Expected: <per live item, the entity and the value, written before the review>
Read 1: <connector path> at <read time> -> <quoted output> (matches: yes)
Post-deploy check: <entity and value that must be seen> -> <read time and quoted output, or "pending">
Synced and healthy (GitOps) / previous build ready to reflash (firmware): <quote or name>
Undos: <per step 6>
Status: <ready for merge, not complete | complete>
```
