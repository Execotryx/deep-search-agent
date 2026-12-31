// Native search is supplied by the host. Retain public titles and numeric IDs only.
// Pass the web_questions.json slice in its original order, once per wave.
export async function collect(questions, search, onPage = () => {}) {
  const results = [];
  for (const { id, topic } of questions) {
    const request = {
      search_query: [{ q: topic, domains: ["pubmed.ncbi.nlm.nih.gov"] }],
      response_length: "short",
    };
    const accessed_at = new Date().toISOString();
    const records = [];
    let error = false;
    try {
      const page = await search(request);
      const links = /^(.+?) \(https:\/\/pubmed\.ncbi\.nlm\.nih\.gov\/(\d+)\/?\)\s*$/gm;
      for (const [, title, pmid] of page.matchAll(links)) {
        if (!records.some(hit => hit.id === pmid)) records.push({ id: pmid, title: title.trim() });
        if (records.length === 6) break;
      }
    } catch {
      error = true;
    }
    const seconds = (Date.now() - Date.parse(accessed_at)) / 1000;
    results.push({ id, request, accessed_at, records, error, seconds });
    await onPage(results);
  }
  return results;
}
