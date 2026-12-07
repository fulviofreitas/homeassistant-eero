---
title: Translations
description: The languages homeassistant-eero ships, English and Brazilian Portuguese, how Home Assistant chooses which one to show, how the translation files relate to strings.json, and how to contribute a new translation or correct an existing one through a pull request.
---

The integration's text, such as entity names, setup steps, action fields, Repairs messages, and error messages, comes from translation files. The integration ships two languages.

## Supported languages

| Language | Code | Files |
| --- | --- | --- |
| English | `en` | `custom_components/eero/strings.json` (the source) and `custom_components/eero/translations/en.json` (a copy of it) |
| Brazilian Portuguese | `pt-BR` | `custom_components/eero/translations/pt-BR.json` |

The Brazilian Portuguese file covers the setup, reconfigure, and options flows, the entities, the actions, the Repairs issues, and the error messages. The 2.0.0 release added this translation and kept the English names and the existing entity IDs unchanged.

## How Home Assistant chooses the language

Home Assistant shows the integration's text in the language set in your user profile. If the integration has no file for that language, Home Assistant shows the English text. To change your language, open your profile in Home Assistant and change the language setting.

## How the files relate

`strings.json` is the source of truth. The file `translations/en.json` has the same content, and a test checks that they match. The test is `test_en_matches_strings_and_pt_br_matches_its_structure` in `tests/ha/test_entity_names.py`. The same test checks that `pt-BR.json` has the same keys and the same placeholders as the English file.

When you change a user-facing string, update `strings.json`, `en.json`, and every other file in `translations/` in the same pull request. The repository's pull request template asks for this.

## Placeholders

Some strings contain placeholders in braces, such as `{port_number}`, `{network}`, `{feature}`, `{seconds}`, `{error}`, `{login}`, and `{networks}`. Keep each placeholder exactly as it is, including the braces and the spelling. Translate the text around it.

For example, the English value `Port {port_number} connection status` can become a translation with the same `{port_number}` in the same place. A translation that changes the placeholder to `{numero_porta}` breaks the entity name.

## Contribute a translation

To add a language, or correct an existing translation, follow these steps.

1. Fork the [repository](https://github.com/fulviofreitas/homeassistant-eero) on GitHub, and clone your fork.
2. Create a branch for your change.
3. For a new language, copy `custom_components/eero/translations/en.json` to `custom_components/eero/translations/<language code>.json`. Use the Home Assistant language code, such as `pt-BR` for Brazilian Portuguese. To correct a language that exists, edit its file.
4. Translate only the values. Do not change the keys, the nesting, or the placeholders. Do not edit `strings.json` or `en.json`.
5. Check that the file is valid JSON. Run `python3 -m json.tool` on it, which prints the file or reports an error.
6. Run the Home Assistant test suite with `pytest -q tests/ha`. See [Contributing](/project/contributing/) for the setup.
7. Commit with a Conventional Commits message, and sign off the commit with `git commit -s`. Open a pull request against `main`.

Your translation reaches users in the first release that includes the merged file.
