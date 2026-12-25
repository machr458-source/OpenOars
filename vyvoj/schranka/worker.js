// The mailbox of the common test (Cloudflare Worker). It takes numbers only, checks their shape and stores them as a file on GitHub.
// Settings of the Worker: secret GITHUB_KLIC (fine-grained token, only the repository below, Contents: read and write), variable REPO (for example machr458-source/OpenOars-data).
// shortcut: no limit per sender, set a rate limiting rule in Cloudflare when somebody floods it. The address of the sender is neither read nor stored.
export default {
  async fetch(req, env) {
    const say = (text, status) => new Response(text, { status });
    if (req.method !== 'POST') return say('OpenOars', 405);
    const body = await req.text();
    if (body.length > 3000) return say('too long', 413);
    let t;
    try { t = JSON.parse(body).test; } catch { return say('bad', 400); }
    const whole = (n, max) => Number.isInteger(n) && n > 0 && n < max;
    if (!Array.isArray(t) || t.length !== 4 || !whole(t[0], 1000) || !['13b', '2b'].includes(t[1]) || !whole(t[2], 1e6) || typeof t[3] !== 'string' || !/^[0-9A-Za-z]{1008}$/.test(t[3])) return say('bad', 400);
    const file = `testy/${t[0]}/${t[1]}/${t[2]}.json`;                       // the same computer can send one test only once
    const r = await fetch(`https://api.github.com/repos/${env.REPO}/contents/${file}`, {
      method: 'PUT',
      headers: { Authorization: `Bearer ${env.GITHUB_KLIC}`, Accept: 'application/vnd.github+json', 'User-Agent': 'openoars-schranka' },
      body: JSON.stringify({ message: `test ${t[0]} ${t[1]} ${t[2]}`, content: btoa(JSON.stringify({ test: t })) }),
    });
    if (r.ok || r.status === 422) return say('ok', 200);                      // 422 = it is already there
    return say('try later', 503);
  },
};
