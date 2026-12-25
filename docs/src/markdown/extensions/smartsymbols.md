---
icon: lucide/graduation-cap
---
[:octicons-file-code-24:][_smartsymbols]{: .source-link }

# SmartSymbols

## Overview

SmartSymbols adds syntax for creating special characters such as trademarks, arrows, fractions, etc.  It basically
allows for more "smarty-pants" like replacements.  It is meant to be used along side Python Markdown's `smarty`
extension not to replace.

Markdown       | Result
-------------- |--------
`(tm)`         | (tm)
`(c)`          | (c)
`(r)`          | (r)
`c/o`          | c/o
`+/-`          | +/-
`-->`          | -->
`<--`          | <--
`<-->`         | <-->
`=/=`          | =/=
`1/4, etc.`    | 1/4, etc.
`1st 2nd etc.` |1st 2nd etc.

The SmartSymbols extension can be included in Python Markdown by using the following:

```py3
import markdown
md = markdown.Markdown(extensions=['pymdownx.smartsymbols'])
```

## Fractions

A fraction is only converted when it stands alone, not when it is part of a larger number, path, or identifier. A
fraction is left as is if either of the following is true:

1.  It directly touches an ASCII letter, digit, `_`, or `/`.
2.  It is joined to something by `.`, `,`, or `:`. This means one of them comes directly before the fraction, or directly
    after it and is followed by an ASCII letter, digit, or `_`.

Anything else, such as white space, dashes, brackets, quotes, currency, and math signs, can be next to a fraction.

Result     | Examples
---------- | --------
Converted  | `1/2.`, `(3/4)`, `"1/2"`, `1-1/2`, `1/2-inch`, `$1/2`, `x=1/2`
Left as is | `10.0.0.1/8`, `1.5/8`, `1/2.5`, `1,5/8`, `12:1/2`, `1/2.html`, `v1/2`, `1/2cup`, `1/2/2025`

If a fraction is converted when it is not desired, such as in `feature-1/2`, use a code span or write the slash as
`&#47;`. If [EscapeAll](./escapeall.md) is enabled, the slash can also be escaped: `1\/2`. Fractions can be turned off
entirely with the [`fractions`](#options) option.

/// new | New 14.1
Fractions joined to other text by `.`, `,`, or `:`, or that directly touch an ASCII letter or `_`, are no longer
converted.
///

## Options

Option            | Type | Default     | Description
----------------- | ---- | ----------- |------------
`trademark`       | bool | `#!py3 True` | Add syntax for trademark symbol.
`copyright`       | bool | `#!py3 True` | Add syntax for copyright symbol.
`registered`      | bool | `#!py3 True` | Add syntax for registered symbol.
`care_of`         | bool | `#!py3 True` | Add syntax for care / of.
`plusminus`       | bool | `#!py3 True` | Add syntax for plus / minus.
`arrows`          | bool | `#!py3 True` | Add syntax for creating arrows.
`notequal`        | bool | `#!py3 True` | Add syntax for not equal symbol.
`fractions`       | bool | `#!py3 True` | Add syntax for common fractions.
`ordinal_numbers` | bool | `#!py3 True` | Add syntax for ordinal numbers.
