# Social Listening Outreach Agent

Find public Bluesky conversations by keyword or hashtag and review a suggested reply alongside the original post.

## Run

Requires Python 3.10+ and internet access to the Bluesky search API. No Python packages or API key are needed.

```sh
python3 app.py
```

Open http://127.0.0.1:3000. Try `first home, #newbaby` or `starting a business`. Enter up to three comma-separated terms. Open the original post to check its context, edit the suggestion, then approve it for copying to enable copying. Editing again clears the review. Review state lasts until the next search or page reload.

## Optional post-specific AI drafts

Set `OPENAI_API_KEY` in the server environment and restart to enable AI replies. `OPENAI_MODEL` defaults to `gpt-4.1-mini`. This sends the text of matching public posts to OpenAI for drafting. The provider receives post text and numbered IDs. It does not receive the separate author or link fields. If the request fails, local drafts remain available.

## How it works

- The browser calls the local Python server, which queries Bluesky's public `app.bsky.feed.searchPosts` endpoint for up to 25 candidates per term. It keeps up to ten posts per term whose text contains the searched phrase or hashtag.
- Results retain one post per author. The first matching result in term order supplies the context for that author.
- Local rules read the post text and distinguish requests for baby names from announcements. If context is unclear, the draft stays empty for manual review.
- The app renders public post content as plain text and links to the source. There is no messaging or posting integration.

Bluesky search can return posts with a different meaning from the intended query, and the rules can misread jokes, quotes, or third-person stories. Review the full context before reusing a draft. Changes and search results are kept in page memory.

For a live walkthrough, try editing a pattern or draft in the `RESPONSES` table in `app.py`, restart the server, and repeat a search.

[Bluesky search API documentation](https://docs.bsky.app/docs/api/app-bsky-feed-search-posts)
