# Farhaul website

The public site for [farhaul.app](https://farhaul.app): home, privacy policy, and support. Plain HTML and CSS. No trackers, analytics, or cookies, and no email address on the pages.

Published from this repository with GitHub Pages. The Farhaul game source stays in a separate, private repository.

## Local preview

```bash
python3 -m http.server 8080
```

Open `http://127.0.0.1:8080/`.

## Contact form

The support form posts to Formspree. A hidden `_gotcha` honeypot field is included. A custom redirect after submit is not used (that is a paid Formspree feature); Formspree shows its own thank-you page. An optional Cloudflare Turnstile slot is commented in `support.html` and is not enabled.

## Custom domain (DNS still needed)

The `CNAME` file is set to `farhaul.app`. GitHub Pages is configured for that domain, but DNS at the registrar has to be added by the domain owner. Until those records exist and HTTPS is enforced, use the GitHub Pages URL. `.app` domains require HTTPS (they are on the HSTS preload list).

Add only the GitHub Pages records below. **Do not change, replace, or delete** Namecheap Private Email records: the MX records (`mx1.privateemail.com` and `mx2.privateemail.com`), the SPF TXT record (`v=spf1 include:spf.privateemail.com ~all`), DKIM, DMARC, or any `mail` / `autodiscover` / `autoconfig` CNAMEs. GitHub Pages A and AAAA records can sit on `@` alongside the existing MX and SPF TXT records.

Values from [GitHub’s custom domain documentation](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site):

Apex `farhaul.app` — four **A** records, host `@`:

- `185.199.108.153`
- `185.199.109.153`
- `185.199.110.153`
- `185.199.111.153`

Apex — four **AAAA** records, host `@`:

- `2606:50c0:8000::153`
- `2606:50c0:8001::153`
- `2606:50c0:8002::153`
- `2606:50c0:8003::153`

`www.farhaul.app` — **CNAME** to `michaelhehl-ops.github.io` (the account hostname only, with no repository name).

After DNS has propagated and GitHub has issued a certificate, turn on **Enforce HTTPS** in the repository’s Pages settings.

## Updates and Captain's log

Update pages live in updates/, with the list in updates/index.html. Captain's log entries have their own folders under log/. For a new entry, copy an existing entry, update its text, canonical URL, social tags, and JSON-LD dates, and add it to the top of log/index.html. Also update the JSON-LD list on that index, sitemap.xml, and llms.txt.
