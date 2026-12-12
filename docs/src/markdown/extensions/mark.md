---
icon: lucide/highlighter
---
[:octicons-file-code-24:][_mark]{: .source-link }

# Mark

## Overview

> [!new] New in 12.0
> Mark was rewritten from the ground up. Some subtle difference may be observed compared to older versions, but these
> changes were made to align better with expected nesting conventions in the majority of parsers and to improve
> performance.

Mark adds the ability to insert `#!html <mark></mark>` tags.  The syntax requires the text to be surrounded by double
equal signs. It can optionally be configured to use smart logic. Syntax behavior for smart and non-smart variants of
**mark** models that of [BetterEm](betterem.md).

To Mark some text, simply surround the text with double `=`.

```text title="Marking"
==mark me==
```

/// html | div.result
==mark me==
///

The Mark extension can be included in Python Markdown by using the following:

```py3
import markdown
md = markdown.Markdown(extensions=['pymdownx.mark'])
```

> [!tip]
> PyMdown Extensions uses one delimiter processor for emphasis, deletions, insertions, subscripts, superscripts and
> marks via [BetterEm](betterem.md), [Tilde](tilde.md), [Caret](caret.md), and Mark. This allows all delimiter to be
> parsed simultaneously providing the best nesting logic. So for best results, pair Caret with [BetterEm](betterem.md).
>
> ```py3
> import markdown
> md = markdown.Markdown(extensions=['pymdownx.betterem', 'pymdownx.mark'])
> ```

> [!new] New in 14.0
> Mark follows the CommonMark punctuation rules. They can now be disabled via the [`punctuation`](#options) option.
>
> When CommonMark punctuation rules are enabled, escaped punctuation is now treated as punctuation, just as it is in
> CommonMark. Escaping punctuation is no longer a way around the rules.

## Options

Option        | Type | Default       | Description
------------- | ---- | ------------- |------------
`smart_mark`  | bool | `#!py3 False` | Use smart logic with mark characters.
`punctuation` | bool | `#!py3 True`  | Enable/Disable CommonMark punctuation rules. Enabled by default.
