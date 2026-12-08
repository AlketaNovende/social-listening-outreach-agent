# Social Listening Outreach Agent

Find public Bluesky conversations by keyword or hashtag and review a suggested reply alongside the original post.

## Run

Requires Python 3.10+ and internet access to the Bluesky search API. No Python packages or API key are needed.

```sh
python3 app.py
```

Open http://127.0.0.1:3000. Try `first home, #newbaby` or `starting a business`. Enter up to three comma-separated terms. Open the original post to check its context, edit the suggestion, then mark it reviewed to enable copying. Editing again clears the review. Review state lasts until the next search or page reload.

## How it works

- The browser calls the local Python server, which queries Bluesky's public `app.bsky.feed.searchPosts` endpoint for up to ten recent English-language posts per term.
- Results retain one post per author. The first matching result in term order supplies the context for that author.
- Ordered rules use the post text to pick a draft. Loss-related phrases take priority and receive an empathetic reply. A general template covers other topics.
- The app renders public post content as plain text and links to the source. There is no messaging or posting integration.

Bluesky search can return posts with a different meaning from the intended query, and the rules can misread jokes, quotes, or third-person stories. Review the full context before reusing a draft. Changes and search results are kept in page memory.

For a live walkthrough, try editing a pattern or draft in the `RESPONSES` table in `app.py`, restart the server, and repeat a search.

[Bluesky search API documentation](https://docs.bsky.app/docs/api/app-bsky-feed-search-posts)
