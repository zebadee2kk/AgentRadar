# Security model

This first version covers how AgentRadar handles secrets. The rest of the security model comes with [#53](https://github.com/zebadee2kk/AgentRadar/issues/53) and [#50](https://github.com/zebadee2kk/AgentRadar/issues/50).

## The rule

**AgentRadar may show the name of a secret, such as `OPENAI_API_KEY`. It must never show, save or log its value.**

## How it is kept

1. **Detectors do not collect values.** A finding has a field for the names of secrets, and none for their values. When a line holds a value, the evidence must be the name only, not the line.
2. **Everything is cleaned on the way out.** `ScanResult.to_dict()` replaces recognised secret values with `[REDACTED]`. Reports, exports and logs must use it, and never read the findings directly.
3. **Tests prove it.** `tests/test_redaction.py` puts fake secrets in every field and checks the output of every command.

## What the clean-up recognises

- A value given to a telling name, such as `OPENAI_API_KEY`, `client_secret` or `password`. References such as `${OPENAI_API_KEY}` are kept. If it is not clear where the value ends, the rest of the line is removed too.
- Common formats: OpenAI, Anthropic, GitHub, GitLab, Hugging Face, Slack, AWS and Google keys, JSON web tokens and private keys.
- Login details in web addresses and in `Authorization` headers.
- Cookies, in `Cookie` and `Set-Cookie` headers and in code.
- Options that hold a password for certain commands: `curl -u` and `-b`, `mysql -p` and `mariadb -p`, `sshpass -p`, `docker login -p` and `redis-cli -a`.

## What it cannot recognise

A secret with no telling name and no known format looks like any other text. So does a value that is stored apart from its name, such as `name: API_KEY` on one line and `value: ...` on the next. The same goes for a command written as a list with one part on each line, and for `echo value | docker login --password-stdin`. That is why rule 1 comes first, and why each detector needs its own test with a fake secret.

## Adding a detector or an output

- [ ] The evidence holds no value, only a name or a pattern.
- [ ] A test scans a file with a fake secret and checks that the value is missing from the output.
- [ ] A new output format reads from `ScanResult.to_dict()`.
- [ ] Fake secrets in tests are put together from parts, so that secret scanners do not report them.
