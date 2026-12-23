---
icon: lucide/link
---
[:octicons-file-code-24:][_slugs]{: .source-link }

# Slugs

## Alternate Slugify

Python Markdown's default slugify used to strip out all Unicode chars. While this is not necessarily true anymore,
PyMdown Extensions offers a configurable slugify to help those with picker preferences. These are very simple slugify
options. There are many slugify options out there, some of which are very sophisticated. Some may prefer using one of
those, but if you just want something simple, this might fill that requirement.

## Using Slugify

`slugify` is a simple Unicode slugify option. It takes various parameters to control how casing is performed in slugs,
what kind of Unicode normalization is preferred, and whether percent encoding of Unicode is preferred.

The available key word options are found below:

Parameter        | Default        | Description
---------------- | -------------- | -----------
`case`           | `#!py3 'none'` | Control case normalization of characters. See case options below.
`percent_encode` | `#!py3 False`  | Percent encode all Unicode characters after case normalization.
`normalize`      | `#!py3 'NFC'`  | Unicode normalization method. For instance, `NFD` will strip diacritics, but `NFC` does not.
`keep_marks`     | `#!py3 False`  | Keep combining marks (Unicode category `M`), such as vowel signs and viramas, instead of stripping them.

Case options are described below:

Option        | Description
------------- | -----------
`none`        | Performs no case normalization preserving whatever case is provided.
`lower`       | Performs simple lower casing on the slug which will operate on Unicode and ASCII alike.
`lower-ascii` | Performs simple lower casing on only ASCII upper case characters.
`fold`        | Applies Python's case folding function on the slug.

Configuration is straight forward. Simply import the slug module and configure how you desire the Toc's extension to
utilize the slugs.

```py
extension = ['markdown.extensions.toc']
extension_configs = {
    'markdown.extensions.toc': {
        "slugify": slugs.slugify(case="lower", percent_encode=True)
    }
}
```

If you are using something like [MkDocs][mkdocs], check out our [FAQ](../faq.md#function-references-in-yaml) which gives
guidance on how to specify configurable functions in the YAML configuration.

## Combining Marks

By default, slugs only keep word characters, `-`, and spaces. Combining marks, such as vowel signs and viramas, are not
word characters, so they are stripped. In many scripts, such as Devanagari, Bengali, Gujarati, and Tamil, these marks
are part of almost every word and have no precomposed forms, so stripping them leaves slugs that are hard to read. For
example, `हिन्दी भाषा` becomes `हनद-भष`.

When `keep_marks` is enabled, combining marks are kept, and `हिन्दी भाषा` becomes `हिन्दी-भाषा`. This is similar to how
GitHub handles combining marks in its header slugs. Keep in mind that all combining marks are kept, including optional
ones such as Arabic and Hebrew vowel marks, so a header written with them will get a different slug than the same header
written without them.

/// warning | Normalization and Combining Marks
`NFD` and `NFKD` normalization strip diacritics only because they split accented characters into a base character and
combining marks, and the combining marks are then stripped. If `keep_marks` is enabled, those combining marks are kept,
so `NFD` and `NFKD` no longer strip diacritics. `NFC` is recommended when using `keep_marks`.
///
