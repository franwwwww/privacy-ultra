#!/usr/bin/env python3
"""Local guard for Claude Code. Standard library only, no network, no log file.

UserPromptSubmit  blocks a prompt that holds a secret or a financial or national ID.
PreToolUse        denies outbound calls that carry one, asks when they carry an
                  email or phone number, denies direct reads of secret files.
PostToolUse       replaces detected values in tool output before Claude reads it.

PRIVACY_ULTRA_MODE: standard (default), strict (emails, phones and IPs count too), off.
It matches patterns. It cannot see names, addresses or a story that identifies someone.
"""
import json
import os
import re
import sys

SECRETS = [
    ("private-key", r"-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY(?: BLOCK)?-----|\Z)"),
    ("anthropic-key", r"\bsk-ant-[A-Za-z0-9_-]{20,}"),
    ("api-key", r"\bsk-(?:proj-|or-v1-|svcacct-)?[A-Za-z0-9_-]{20,}"),
    ("github-token", r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})"),
    ("gitlab-token", r"\bglpat-[A-Za-z0-9_-]{20,}"),
    ("aws-key", r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    ("google-key", r"\bAIza[A-Za-z0-9_-]{35}"),
    ("slack-token", r"\bxox[abeoprs]-[A-Za-z0-9-]{10,}"),
    ("stripe-key", r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}|\bwhsec_[A-Za-z0-9]{16,}"),
    ("npm-token", r"\bnpm_[A-Za-z0-9]{36}\b"),
    ("jwt", r"\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"),
]
# Only the captured value is replaced, so the key name stays readable.
ASSIGNED = re.compile(
    r"(?i)(?:\b|_)(?:password|passwd|pwd|passphrase|secret|api[_-]?key|access[_-]?key|auth[_-]?token|"
    r"access[_-]?token|client[_-]?secret|private[_-]?key|token)[\"']?\s*(?:=|:)\s*[\"']?"
    r"(?P<v>[^\s\"',;]{8,})"
)
URL_PASSWORD = re.compile(r"\b[a-z][a-z0-9+.-]*://[^\s:/@]*:(?P<v>[^\s:/@]{3,})@", re.I)
PLACEHOLDER = re.compile(r"^(?:\$|<|\[|\{|%|\*{3}|x{4}|your|example|changeme|placeholder|none|null|true|false|process\.env|os\.)|[()]", re.I)

CARD = re.compile(r"(?<![\w.-])\d(?:[ -]?\d){12,18}(?![\w-])")
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,3})?\b")
SSN = re.compile(r"(?<![\w-])(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}(?![\w-])")
FISCAL = re.compile(r"\b[A-Z]{6}\d{2}[A-EHLMPRST]\d{2}[A-Z]\d{3}[A-Z]\b", re.I)
DNI = re.compile(r"\b(?:\d{8}|[XYZ]\d{7})-?[A-Z]\b", re.I)

EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<![\w.+-])\+\d{1,3}[ .-]?(?:\(?\d{1,4}\)?[ .-]?){2,5}\d{2,4}(?![\w-])")
IPV4 = re.compile(r"(?<![\w.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\w.])")
SAFE_EMAIL = re.compile(r"@(?:[\w.-]+\.)?(?:example\.(?:com|org|net)|test|invalid|localhost)$|^(?:no-?reply|git)@", re.I)

SECRET_FILE = re.compile(
    r"(?:^|[\s/\\\"'=])(?:\.env(?!\.(?:example|sample|template|dist)\b)(?:\.[\w-]+)?|id_(?:rsa|dsa|ecdsa|ed25519)|"
    r"\.netrc|\.pgpass|\.npmrc|\.pypirc|[\w.-]+\.(?:pem|p12|pfx|kdbx|keystore))(?=$|[\s\"';|&)<>])"
    r"|\.aws[/\\]credentials|\.docker[/\\]config\.json|\.kube[/\\]config",
    re.I,
)
READS = re.compile(r"\b(?:cat|less|more|head|tail|grep|rg|awk|sed|cut|strings|xxd|base64|source|bat|nl|cp|scp|curl)\b")
NETWORK = re.compile(
    r"\b(?:curl|wget|nc|ncat|telnet|ftp|sftp|scp|rsync|ssh|http|https|gh|mail|sendmail)\s|"
    r"\bgit\s+push\b|\b(?:npm|pnpm|yarn)\s+publish\b|requests\.(?:get|post|put)|urlopen|fetch\("
)


def luhn(text):
    digits = [int(c) for c in text if c.isdigit()]
    if not 13 <= len(digits) <= 19 or len(set(digits)) == 1 or digits[0] not in (2, 3, 4, 5, 6):
        return False
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d > 4 else d * 2) for i, d in enumerate(reversed(digits)))
    return total % 10 == 0


def iban_ok(text):
    s = text.replace(" ", "")
    if not 15 <= len(s) <= 34:
        return False
    return int("".join(str(int(c, 36)) for c in s[4:] + s[:4])) % 97 == 1


def fiscal_ok(text):
    odd = dict(zip("0123456789", (1, 0, 5, 7, 9, 13, 15, 17, 19, 21)))
    odd.update(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                   (1, 0, 5, 7, 9, 13, 15, 17, 19, 21, 2, 4, 18, 20, 11, 3, 6, 8, 12, 14, 16, 10, 22, 25, 24, 23)))
    s = text.upper()
    total = sum(odd[c] if i % 2 == 0 else (int(c) if c.isdigit() else ord(c) - 65) for i, c in enumerate(s[:15]))
    return chr(65 + total % 26) == s[15]


def dni_ok(text):
    s = text.upper().replace("-", "")
    number = int({"X": "0", "Y": "1", "Z": "2"}.get(s[0], s[0]) + s[1:-1])
    return "TRWAGMYFPDXBNJZSQVHLCKE"[number % 23] == s[-1]


def find(text):
    """Return (high, low): lists of (kind, start, end)."""
    high, low = [], []
    for kind, pattern in SECRETS:
        high += [(kind, m.start(), m.end()) for m in re.finditer(pattern, text)]
    for kind, pattern in (("password-or-token", ASSIGNED), ("url-password", URL_PASSWORD)):
        for m in pattern.finditer(text):
            if not PLACEHOLDER.search(m["v"]):
                high.append((kind, m.start("v"), m.end("v")))
    for kind, pattern, ok in (("iban", IBAN, iban_ok), ("card-number", CARD, luhn), ("ssn", SSN, None),
                              ("codice-fiscale", FISCAL, fiscal_ok), ("dni-nie", DNI, dni_ok)):
        high += [(kind, m.start(), m.end()) for m in pattern.finditer(text) if ok is None or ok(m[0])]
    low += [("email", m.start(), m.end()) for m in EMAIL.finditer(text) if not SAFE_EMAIL.search(m[0])]
    low += [("phone", m.start(), m.end()) for m in PHONE.finditer(text)]
    low += [("ip-address", m.start(), m.end()) for m in IPV4.finditer(text)
            if not re.match(r"127\.|0\.0\.0\.0|255\.", m[0])]
    return high, low


def redact(text, strict):
    high, low = find(text)
    spans = sorted(high + (low if strict else []), key=lambda s: (s[1], -s[2]))
    out, position = [], 0
    for kind, start, end in spans:
        if start < position:
            continue
        out += [text[position:start], "[REDACTED:%s]" % kind]
        position = end
    return "".join(out) + text[position:]


def redact_all(value, strict):
    """Same shape in, same shape out. Claude Code needs the original structure."""
    if isinstance(value, str):
        return redact(value, strict)
    if isinstance(value, list):
        return [redact_all(v, strict) for v in value]
    if isinstance(value, dict):
        # base64 image data is not text
        return {k: v if k in ("base64", "data") else redact_all(v, strict) for k, v in value.items()}
    return value


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (list, dict)):
        for item in (value.values() if isinstance(value, dict) else value):
            yield from strings(item)


def kinds(found):
    return ", ".join(sorted({f[0] for f in found}))


def on_prompt(event, strict):
    high, low = find(event.get("prompt") or "")
    found = high + (low if strict else [])
    if not found:
        return None
    return {
        "decision": "block",
        "reason": "privacy-ultra: not sent. The message holds: %s. Replace it with a placeholder and send again. "
                  "To allow it, start Claude Code with PRIVACY_ULTRA_MODE=off." % kinds(found),
        "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "suppressOriginalPrompt": True},
    }


def decide(decision, reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                   "permissionDecisionReason": "privacy-ultra: " + reason}}


def on_pre_tool(event, strict):
    tool, args = event.get("tool_name") or "", event.get("tool_input") or {}
    command = args.get("command") or "" if tool in ("Bash", "PowerShell") else ""
    path = args.get("file_path") or args.get("path") or ""
    if tool in ("Read", "Grep") and SECRET_FILE.search(path):
        return decide("deny", "this file usually holds secrets. Work from variable names, or ask the user.")
    if command and SECRET_FILE.search(command) and READS.search(command):
        return decide("deny", "this command reads a file that usually holds secrets.")
    if tool in ("WebFetch", "WebSearch") or tool.startswith("mcp__") or NETWORK.search(command):
        high, low = find("\n".join(strings(args)))
        if high or (strict and low):
            return decide("deny", "the outbound call carries %s. Remove it first." % kinds(high + (low if strict else [])))
        if low:
            return decide("ask", "the outbound call carries %s. Allow it only if %s should receive it."
                          % (kinds(low), tool))
    return None


def on_post_tool(event, strict):
    before = event.get("tool_response")
    after = redact_all(before, strict)
    if after == before:
        return None
    return {"hookSpecificOutput": {
        "hookEventName": "PostToolUse", "updatedToolOutput": after,
        "additionalContext": "privacy-ultra replaced sensitive values with [REDACTED:...]. "
                             "Do not try to recover them or write the markers into files."}}


def main():
    mode = os.environ.get("PRIVACY_ULTRA_MODE", "standard").strip().lower()
    if mode == "off":
        return 0
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        handler = {"UserPromptSubmit": on_prompt, "PreToolUse": on_pre_tool,
                   "PostToolUse": on_post_tool}.get(event.get("hook_event_name"))
        result = handler(event, mode == "strict") if handler else None
    except Exception as error:  # fail closed, and never print the data
        print("privacy-ultra: the check failed (%s), so the step was stopped." % type(error).__name__, file=sys.stderr)
        return 2
    if result:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
