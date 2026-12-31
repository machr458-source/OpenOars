// The mailbox of the program (Cloudflare Worker). It takes two things: numbers of the common test, stored as a file on GitHub, and reports of errors, stored as GitHub issues.
// For the reports: variable REPO_CHYB (a private repository, for example machr458-source/OpenOars-hlaseni), the token needs Issues: read and write there.
// Settings of the Worker: secret GITHUB_KLIC (fine-grained token, only the repository below, Contents: read and write), variable REPO (for example machr458-source/OpenOars-data).
// shortcut: no limit per sender, set a rate limiting rule in Cloudflare when somebody floods it. The address of the sender is neither read nor stored.
export default {
  async fetch(req, env) {
    const say = (text, status) => new Response(text, { status });
    if (req.method !== 'POST') return say('OpenOars', 405);
    const body = await req.text();
    if (body.length > 12000) return say('too long', 413);
    let t, h;
    try { ({ test: t, hlaseni: h } = JSON.parse(body)); } catch { return say('bad', 400); }
    const git = (path, method, data) => fetch(`https://api.github.com/repos/${path}`, {
      method,
      headers: { Authorization: `Bearer ${env.GITHUB_KLIC}`, Accept: 'application/vnd.github+json', 'User-Agent': 'openoars-schranka' },
      body: data && JSON.stringify(data),
    });
    if (h) {
      if (!env.REPO_CHYB || typeof h.nadpis !== 'string' || typeof h.text !== 'string' || !h.nadpis.trim() || h.nadpis.length > 120 || h.text.length > 6000) return say('bad', 400);
      const safe = (x) => x.replace(/@/g, '@\u200b');                         // nobody gets a notification because of a report
      const title = safe(h.nadpis).replace(/\s+/g, ' ').trim(), text = safe(h.text);
      const old = await git(`${env.REPO_CHYB}/issues?state=open&per_page=100`, 'GET');
      const same = old.ok && (await old.json()).find((x) => x.title === title); // the same error again: a comment, not a new issue
      const r = same ? await git(`${env.REPO_CHYB}/issues/${same.number}/comments`, 'POST', { body: text || title }) : await git(`${env.REPO_CHYB}/issues`, 'POST', { title, body: text });
      return r.ok ? say('ok', 200) : say('try later', 503);
    }
    if (body.length > 3000) return say('too long', 413);
    const whole = (n, max) => Number.isInteger(n) && n > 0 && n < max;
    if (!Array.isArray(t) || t.length !== 4 || !whole(t[0], 1000) || !['13b', '2b'].includes(t[1]) || !whole(t[2], 1e6) || typeof t[3] !== 'string' || !/^[0-9A-Za-z]{1008}$/.test(t[3])) return say('bad', 400);
    const file = `testy/${t[0]}/${t[1]}/${t[2]}.json`;                       // the same computer can send one test only once
    const r = await git(`${env.REPO}/contents/${file}`, 'PUT', { message: `test ${t[0]} ${t[1]} ${t[2]}`, content: btoa(JSON.stringify({ test: t })) });
    if (r.ok || r.status === 422) return say('ok', 200);                      // 422 = it is already there
    return say('try later', 503);
  },
};
