"""Secret values must never appear in output.

The fake secrets are put together from parts, so that secret scanners do not
mistake this file for a leak.
"""

import json
import time
from dataclasses import fields

import pytest
from click.testing import CliRunner

from agentradar import cli
from agentradar.redaction import REDACTED, redact, redact_all
from agentradar.schemas import Finding, ScanResult

BODY = "FakeValue1234567890" * 3

KNOWN_FORMATS = {
    "openai": "sk-" + "proj-" + BODY,
    "anthropic": "sk-" + "ant-api03-" + BODY,
    "github": "gh" + "p_" + BODY,
    "github fine-grained": "github" + "_pat_" + BODY,
    "gitlab": "gl" + "pat-" + BODY,
    "hugging face": "h" + "f_" + BODY,
    "slack": "xo" + "xb-" + BODY,
    "slack webhook": "https://hooks." + "slack.com/services/" + BODY,
    "aws": "AK" + "IA" + "FAKEFAKEFAKEFAKE",
    "google": "AI" + "za" + BODY,
    "jwt": "ey" + "JhbGciOiJub25lIn0." + BODY + "." + BODY,
    "private key": "-----BEGIN " + "PRIVATE KEY-----\n" + BODY + "\n-----END " + "PRIVATE KEY-----",
}

PLAIN = "correct-horse-battery"

IN_CONTEXT = [
    f"OPENAI_API_KEY={PLAIN}",
    f"export DB_PASSWORD={PLAIN}",
    f"password: {PLAIN}",
    f'"client_secret": "{PLAIN}"',
    f"'auth-token': '{PLAIN}'",
    f'api_key="{PLAIN} with, spaces; and \\"quotes\\" {PLAIN}"',
    f'ChatOpenAI(model="example", api_key="{PLAIN}")',
    f"SmtpPasswd = {PLAIN}",
    f"AWS_SECRET_ACCESS_KEY={PLAIN}",
    f"token => {PLAIN}",
    f"Authorization: Bearer {PLAIN}",
    f"curl -H 'authorization: basic {PLAIN}'",
    f"postgres://user:{PLAIN}@db.example.invalid/app",
    f"https://{PLAIN}@git.example.invalid/repo.git",
    f"API_KEY=${{API_KEY:-{PLAIN}}}",
    f"PASSWORD=${{PREFIX}}{PLAIN}",
    f'token = os.getenv("TOKEN", "{PLAIN}")',
    f'token = os.environ.get("TOKEN", "{PLAIN}")',
    f'const token = process.env.TOKEN || "{PLAIN}"',
    f'api_key: str = "{PLAIN}"',
    f'api_key = "first" + "{PLAIN}"',
    f'api_key = """{PLAIN}"""',
    f'{{\\"password\\": \\"{PLAIN}\\"}}',
    f"password: several words {PLAIN}",
    f"PASSWORD=a,b;c){PLAIN}",
    f"OPENAI_KEY={PLAIN}",
    f"SUMMARY_WEBHOOK_URL=https://example.invalid/{PLAIN}",
    f"tool --password {PLAIN}",
    f"mysql://user:p@{PLAIN}@db.example.invalid/app",
    f"curl -u name:{PLAIN} https://example.invalid",
    f"curl -sSu name:{PLAIN} https://example.invalid",
    f"curl -uname:{PLAIN} https://example.invalid",
    f"curl -u 'name:two words {PLAIN}' https://example.invalid",
    f'curl --user "name:{PLAIN}" https://example.invalid',
    f"curl --user=name:{PLAIN} https://example.invalid",
    f"curl --proxy-user name:{PLAIN} https://example.invalid",
    f"curl -U name:{PLAIN} https://example.invalid",
    f"curl -u ${{NAME}}:{PLAIN} https://example.invalid",
    f'["curl", "-u", "name:{PLAIN}"]',
    f"curl \\\n  -u name:{PLAIN} \\\n  https://example.invalid",
    f"curl -b session={PLAIN} https://example.invalid",
    f"curl --cookie 'a=1; session={PLAIN}' https://example.invalid",
    f"Cookie: theme=dark; session={PLAIN}",
    f"Set-Cookie: session={PLAIN}; Path=/; HttpOnly",
    f"curl -H 'Cookie: session={PLAIN}' https://example.invalid",
    f'{{"cookie": "session={PLAIN}"}}',
    f"mysql -u name -p{PLAIN} example",
    f"mysqldump -uname -p'{PLAIN}' example",
    f'mariadb -h db -p"{PLAIN}"',
    f"mysqladmin -p{PLAIN} ping",
    f"docker exec db mysql -uroot -p{PLAIN}",
    f'["mysqladmin", "ping", "-p{PLAIN}"]',
    f"mysql \\\n  -p{PLAIN} \\\n  example",
    f"sshpass -p {PLAIN} ssh example.invalid",
    f"sshpass -p{PLAIN} ssh example.invalid",
    f"docker login -u name -p {PLAIN} example.invalid",
    f"redis-cli -a {PLAIN} ping",
    f"line one\nSECRET={PLAIN}\nline three",
]


@pytest.mark.parametrize("secret", KNOWN_FORMATS.values(), ids=KNOWN_FORMATS.keys())
def test_known_formats_are_removed_wherever_they_are(secret):
    result = redact(f"before {secret} after")
    assert BODY not in result
    assert secret not in result
    assert result.startswith("before ")
    assert REDACTED in result


@pytest.mark.parametrize("text", IN_CONTEXT)
def test_values_with_a_telling_name_or_place_are_removed(text):
    result = redact(text)
    assert PLAIN not in result
    assert REDACTED in result


@pytest.mark.parametrize("text", IN_CONTEXT + list(KNOWN_FORMATS.values()))
def test_redacting_twice_changes_nothing_more(text):
    assert redact(redact(text)) == redact(text)


@pytest.mark.parametrize(
    "text",
    [
        "OPENAI_API_KEY",
        "OPENAI_API_KEY: ${OPENAI_API_KEY}",
        "token: ${{ secrets.EXAMPLE_TOKEN }}",
        'api_key=os.environ["OPENAI_API_KEY"]',
        'api_key=os.environ["OPENAI_API_KEY"], model="example")',
        'token = os.getenv("EXAMPLE_TOKEN")',
        "const token = process.env.EXAMPLE_TOKEN;",
        'API_KEY="$API_KEY"',
        "Basic information about the project",
        "curl -u $API_USER:$API_PASSWORD https://example.invalid",
        'curl --user "${API_USER}:${API_PASSWORD}" https://example.invalid',
        "docker run -u 1000:1000 example",
        "docker run --user 1000:1000 example",
        "docker compose -p example up",
        "docker run -p 8080:80 example",
        "mkdir -p example/folder",
        "python -u agent.py",
        "mysql -u name -p example",
        "mysql -p$MYSQL_PASSWORD example",
        "mysql --port=3306 -P3306 example",
        "ssh -p 2222 example.invalid",
        "This page explains the cookie settings",
        "uses: actions/checkout",
        "imports langgraph",
        'ChatOpenAI(model="gpt-4o-mini"',
        "from langgraph.graph import START, MessagesState, StateGraph",
        "https://example.invalid/webhook",
        "0 8 * * *",
        "example/agent.py",
        "team@example.invalid",
    ],
)
def test_names_references_and_normal_text_are_kept(text):
    assert redact(text) == text


def test_the_name_of_a_secret_stays_readable():
    assert redact(f"OPENAI_API_KEY={PLAIN}") == f"OPENAI_API_KEY={REDACTED}"


@pytest.mark.parametrize(
    "text",
    ["token" * 20000, "a." * 50000, "a://" * 20000, "key='" + "\\" * 50000, "_key" * 20000, "a" * 100000, "mysql " * 20000, "curl -" * 20000],
    ids=["token", "dots", "addresses", "backslashes", "keys", "letters", "mysql", "curl"],
)
def test_long_text_does_not_make_it_hang(text):
    start = time.monotonic()
    redact(text)
    assert time.monotonic() - start < 10


def test_redact_all_reaches_nested_values_and_keys():
    line = f"SECRET={PLAIN}"
    result = redact_all({"a": [line, (line, {"b": line})], line: 1, "n": 0.5, "none": None})
    assert PLAIN not in repr(result)
    assert result["n"] == 0.5
    assert result["none"] is None


def leaky_scan() -> ScanResult:
    """A scan where a careless detector put secrets in every text field."""
    line = f"api_key={PLAIN} " + " ".join(KNOWN_FORMATS.values())
    values = {
        field.name: (line,) if field.name == "secret_names" else 0.5 if field.name == "confidence" else line
        for field in fields(Finding)
    }
    return ScanResult(findings=(Finding(**values),))


def assert_clean(output: str) -> None:
    assert PLAIN not in output
    assert BODY not in output
    for secret in KNOWN_FORMATS.values():
        assert secret not in output


def test_a_scan_result_is_clean_even_if_a_detector_is_careless():
    data = leaky_scan().to_dict()
    assert_clean(json.dumps(data))
    for value in data["findings"][0].values():
        if not isinstance(value, float):
            assert REDACTED in str(value)


@pytest.mark.parametrize("args", [("scan", "--path", "."), ("report",)])
def test_command_output_is_clean_even_if_a_detector_is_careless(monkeypatch, args):
    monkeypatch.setattr(cli, "EXAMPLE_SCAN", leaky_scan())
    result = CliRunner().invoke(cli.main, args)
    assert result.exit_code == 0
    assert_clean(result.output)
    assert REDACTED in result.stdout
