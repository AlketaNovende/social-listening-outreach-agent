const form = document.querySelector('#search-form');
const query = document.querySelector('#query');
const searchButton = form.querySelector('button');
const results = document.querySelector('#results');
const status = document.querySelector('#status');
const count = document.querySelector('#count');
const template = document.querySelector('#result-card');

function renderCard(result) {
  const card = template.content.cloneNode(true);
  card.querySelector('h3').textContent = result.name;
  card.querySelector('.handle').textContent = '@' + result.handle;
  card.querySelector('.post-text').textContent = result.text;
  card.querySelector('.original').href = result.url;
  card.querySelector('.topic').textContent = result.topic + ' · Matched “' + result.term + '”';

  const draft = card.querySelector('textarea');
  const approve = card.querySelector('.approve');
  const copy = card.querySelector('.copy');
  const feedback = card.querySelector('.review-status');
  draft.value = result.draft;
  approve.disabled = !draft.value.trim();
  if (!draft.value) {
    draft.placeholder = 'Write a reply based on this post.';
    card.querySelector('.review-help').textContent =
      'No reliable suggestion. Read the post and write a reply if appropriate.';
  }

  draft.addEventListener('input', () => {
    approve.disabled = !draft.value.trim();
    copy.disabled = true;
    feedback.textContent = '';
  });
  approve.addEventListener('click', () => {
    copy.disabled = false;
    approve.disabled = true;
    feedback.textContent = 'Ready to copy';
  });
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(draft.value);
      feedback.textContent = 'Copied';
    } catch {
      draft.focus();
      draft.select();
      feedback.textContent = 'Use your keyboard to copy the selected reply.';
    }
  });

  return card;
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (searchButton.disabled) return;
  searchButton.disabled = true;
  count.textContent = '';
  results.replaceChildren();
  status.hidden = false;
  status.textContent = 'Searching Bluesky…';
  try {
    const response = await fetch('/api/search?' + new URLSearchParams({ q: query.value }));
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    if (!data.results.length) {
      status.textContent = 'No matching posts. Try a broader keyword or hashtag.';
      return;
    }
    results.append(...data.results.map(renderCard));
    count.textContent = data.results.length + (data.results.length === 1 ? ' person' : ' people');
    status.hidden = true;
  } catch (error) {
    status.textContent = error.message || 'Search failed. Please retry.';
  } finally {
    searchButton.disabled = false;
  }
});
