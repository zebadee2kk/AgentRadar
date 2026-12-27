# Build order

Work from the top. Finish a step before starting the next, so that later work has something to build on. This order comes from [#57](https://github.com/zebadee2kk/AgentRadar/issues/57).

| Step | What | Issues | Finished when |
| --- | --- | --- | --- |
| 1 | Documentation foundation | [#53](https://github.com/zebadee2kk/AgentRadar/issues/53), [#19](https://github.com/zebadee2kk/AgentRadar/issues/19), [#22](https://github.com/zebadee2kk/AgentRadar/issues/22), [#61](https://github.com/zebadee2kk/AgentRadar/issues/61), [#63](https://github.com/zebadee2kk/AgentRadar/issues/63) | A new reader understands the project and its safety rules |
| 2 | Python command-line skeleton | [#54](https://github.com/zebadee2kk/AgentRadar/issues/54), [#9](https://github.com/zebadee2kk/AgentRadar/issues/9) | `pip install -e .` and `agentradar --help` work |
| 3 | Finding format and redaction tests | [#64](https://github.com/zebadee2kk/AgentRadar/issues/64), [#11](https://github.com/zebadee2kk/AgentRadar/issues/11) | Tests prove that secret values never appear in output |
| 4 | Filesystem scanner | [#1](https://github.com/zebadee2kk/AgentRadar/issues/1) | `agentradar scan --path <path>` runs without extra privileges |
| 5 | Framework and model detectors | [#59](https://github.com/zebadee2kk/AgentRadar/issues/59), [#10](https://github.com/zebadee2kk/AgentRadar/issues/10), [#38](https://github.com/zebadee2kk/AgentRadar/issues/38) | Each detector has matching and non-matching examples |
| 6 | Markdown and JSON reports | [#1](https://github.com/zebadee2kk/AgentRadar/issues/1), [#34](https://github.com/zebadee2kk/AgentRadar/issues/34) | One scan produces both formats |
| 7 | Agent DNA fingerprint | [#2](https://github.com/zebadee2kk/AgentRadar/issues/2) | An unchanged agent keeps the same fingerprint |
| 8 | Comparing scans | [#2](https://github.com/zebadee2kk/AgentRadar/issues/2) | Two scans show what was added, changed and removed |
| 9 | Example demo report | [#55](https://github.com/zebadee2kk/AgentRadar/issues/55), [#12](https://github.com/zebadee2kk/AgentRadar/issues/12), [#21](https://github.com/zebadee2kk/AgentRadar/issues/21) | A report made only from fake data is published |
| 10 | Scheduled scan examples | [#20](https://github.com/zebadee2kk/AgentRadar/issues/20), [#6](https://github.com/zebadee2kk/AgentRadar/issues/6) | Examples are off by default and use local paths only |

## Rules for every step

- Redaction comes before scanning. Do not merge a detector that can print a secret value.
- Scan only paths that were given explicitly. No network discovery until [#33](https://github.com/zebadee2kk/AgentRadar/issues/33) (allowlist) is done.
- Add the test workflow ([#13](https://github.com/zebadee2kk/AgentRadar/issues/13)) as soon as step 2 is merged.
- Use fake data in every example and test.

## Overlapping issues

Do these pairs together: [#54](https://github.com/zebadee2kk/AgentRadar/issues/54) with [#9](https://github.com/zebadee2kk/AgentRadar/issues/9), [#55](https://github.com/zebadee2kk/AgentRadar/issues/55) with [#12](https://github.com/zebadee2kk/AgentRadar/issues/12), and [#53](https://github.com/zebadee2kk/AgentRadar/issues/53) with [#19](https://github.com/zebadee2kk/AgentRadar/issues/19).

## Not yet

Everything else stays in the backlog until step 8 is finished. That includes network discovery ([#7](https://github.com/zebadee2kk/AgentRadar/issues/7)), the dashboard ([#17](https://github.com/zebadee2kk/AgentRadar/issues/17)), runtime monitoring ([#16](https://github.com/zebadee2kk/AgentRadar/issues/16)) and outside integrations ([#28](https://github.com/zebadee2kk/AgentRadar/issues/28), [#29](https://github.com/zebadee2kk/AgentRadar/issues/29), [#30](https://github.com/zebadee2kk/AgentRadar/issues/30)).
