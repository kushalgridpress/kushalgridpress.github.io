# KushalGrid Press

Static IAM article hub hosted on GitHub Pages. A daily GitHub Actions job (`.github/workflows/publish.yml`) runs `build.py`, which publishes any article whose date has arrived.

## Add a new article

Create a file in the main folder named `src-article-` plus your topic, for example `src-article-my-topic.html`:

```
title: Your article title
description: One sentence for Google search results.
date: 2027-02-02
book: v3
---
<p class="lead">Opening paragraph.</p>
<h2>A heading</h2>
<p>Text.</p>
```

- `date`: the day it should go live (YYYY-MM-DD). Future dates stay hidden until that day.
- `book`: which volume to promote at the end (`v1` to `v7`).
- Do not paste text from the ebooks. Articles must be original (KDP Select exclusivity).

Do not delete the `google...html` verification file.
