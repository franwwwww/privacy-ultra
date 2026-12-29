# Redaction reference

## Placeholder types

| Type | Covers | Notes |
|---|---|---|
| `[PERSON_n]` | names, nicknames, initials that identify | keep the role in words: "[PERSON_1], the landlord" |
| `[EMAIL_n]` `[PHONE_n]` | addresses and numbers | keep nothing of the domain if it names a small company |
| `[ADDRESS_n]` `[PLACE_n]` | street addresses, small places | a large city or region can often stay |
| `[COMPANY_n]` | employers, clients, schools, clinics | well-known public companies can stay if they do not point to the person |
| `[ID_n]` | passport, national ID, tax code, license, plate, patient or employee number | Italian codice fiscale, Spanish DNI/NIE, US SSN and similar |
| `[IBAN_n]` `[CARD_n]` `[ACCOUNT_n]` | bank and payment data | never keep the last four digits unless the user needs them |
| `[SECRET_n]` | passwords, API keys, tokens, private keys, recovery codes, 2FA seeds | keep the variable name: `API_KEY=[SECRET_1]` |
| `[URL_n]` | links with tokens, private documents, profiles | public documentation links stay |
| `[IP_n]` `[HOST_n]` | IP addresses, internal host names | |
| `[DATE_n]` | birth dates, admission dates, exact event dates | prefer a month, a year or "three weeks later" |
| `[HANDLE_n]` | usernames, social profiles | |

## Rules

1. Same value, same placeholder, numbered in order of appearance. Treat spelling variants of one person as one person.
2. Replace the value, not the sentence. The text must still read well.
3. Keep amounts, durations and causes when the task depends on them. Round when it does not.
4. Do not redact public figures in a public role, published laws, product names or version numbers.
5. Never store the mapping.

## What patterns miss

- Names inside file names, links, email subjects, code comments and signatures.
- Relationships: "my sister, the only vet in town".
- Rare events: an accident, a prize, a lawsuit. A search engine finds them.
- Quotes from public posts. A search for the exact words finds the author, so paraphrase.
- Metadata: author, last editor, tracked changes, comments, hidden sheets, GPS in photos.
- Text under a black box in a PDF, which often can still be selected.

## Validation

A number that looks like an ID may not be one. Card numbers must pass the Luhn check and IBANs the mod-97 check. When unsure, redact and list the item as uncertain.

## Report

```
Redacted: 3 people, 2 emails, 1 IBAN, 1 address
Unsure: line 14 (possible project code name), line 31 (nickname?)
Not read: page 4 (scanned image). This file is not fully redacted.
```
