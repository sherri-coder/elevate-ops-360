# How to publish a blog post

1. Get Sherri's approval for the article and its images first. This repository is public, so don't commit unapproved drafts.
2. Add one file: `_posts/YYYY-MM-DD-short-title.md`. The date must be today or earlier, or the post won't appear.
3. Start it like this, then write in Markdown (begin headings at `##`):

```
---
title: "Article title"
description: "One or two sentences for search results."
image: /blog/images/short-title.jpg
image_alt: "What the image shows"
author: "Sherri Parsons"
---
```

4. Put images in `blog/images/` (1600px wide or so). `image` is optional.
5. Commit to `main`. The site rebuilds in a few minutes; check the post at `/blog/short-title/`.

Follow the Visual Brand & Creative Standards Guide v1.0: no pricing, reliable sources for facts, Marblism comic art for Marblism posts, real CRM logos for CRM posts.
Add posts and images only. Don't change layouts, styles or other pages.
