# Social Listening Outreach Agent

## Design

I built a small workspace around one job: finding public conversations and helping a person decide how to reply. Bluesky's search API supplies the public post, author and source link. The backend takes up to three terms, searches recent English-language posts, checks that the full term appears in the text, and keeps the first result per author. The interface puts the original text next to an editable suggestion so a reviewer can check context before copying. Editing clears the review state.

I chose a Python standard-library server and plain JavaScript to keep setup and the walkthrough short. Local rules distinguish baby-name requests from birth announcements and leave unclear drafts blank. An optional OpenAI integration drafts from the full post text and leaves local suggestions available if the provider fails. The app has no sending integration.

## Where it can fail

Keyword search picks up jokes, advertisements and stories about third parties. A generic or overly specific reply can also feel out of place. I would review a labelled sample across search terms, track the share of posts reviewers discard and drafts they rewrite, and add regression cases for consequential mistakes such as missing a bereavement reference. If Bluesky times out or rate-limits requests, the UI shows a retry message. For regular use, I would monitor upstream status codes, latency and empty-result rates.

## With another month

I would start with a small labelled evaluation set and give reviewers a way to dismiss irrelevant posts or flag sensitive ones. Their feedback would guide improvements to relevance and draft selection. I would then add a saved review queue with access controls and a short retention period.

## AI assistance

Codex helped scaffold the API client and review interface, draft the copy, and automate browser checks and the demo. One early assumption was that the public Bluesky hostname would serve keyword search in this environment. A live request returned HTTP 403. Testing the documented endpoint on api.bsky.app confirmed a working route. The default app generates drafts with rules. An OpenAI key enables post-specific AI drafting.
