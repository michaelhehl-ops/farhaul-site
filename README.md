# Farhaul website (draft)

A small static site for [farhaul.app](https://farhaul.app): the game’s home page, privacy policy, and support page. Plain HTML and CSS. No trackers, analytics, or cookies.

This folder is a **draft**. It is a local git repository only. Do not publish it, enable GitHub Pages, change DNS, or push to a public place until Michael has reviewed it and approved going live.

Art and screenshots are copied from the Farhaul app (hero art is the title background, plus ships, faction emblems, the app icon, and simulator shots from builds 4–6).

## Preview locally

```bash
cd /workspace/farhaul-site
python3 -m http.server 8080
```

Then open `http://127.0.0.1:8080/`.

## Before you go live

- [ ] Remove the amber **Draft site — not published** banner from every HTML page (search for `draft-banner`).
- [ ] Confirm the publisher name **Hehl Holdings LLC** and the privacy policy date.
- [ ] Add a contact form endpoint (see below). The form will not deliver messages until you do.
- [ ] Add a bot check (Cloudflare Turnstile, or Formspree’s CAPTCHA) in the marked slot on `support.html`.
- [ ] Re-check the App Store **Data Not Collected** privacy label against Apple’s current guidance at submission.
- [ ] Name the form provider (and Turnstile, if used) in the privacy policy and link to that provider’s policy.
- [ ] Replace the App Store “Coming soon” control with a real official badge and link when the app is listed. Do not use a fake store URL.
- [ ] Game art and screenshots are still marked pending in the game’s IP review. Marketing review (IP05) is still open. Horizon (ship_12) and the Iron Directorate emblem (faction_03) were flagged in that review — confirm they are cleared to appear here.
- [ ] `previews/` is for local review only and is gitignored, so it will not be published.

## Contact form (do this before publishing)

The Support page has a no-JavaScript form (name optional, email, topic, message). It also has a hidden honeypot field (`_gotcha`) and a reserved slot for a bot check. **No email address appears on the site**, by design, so a public inbox is not harvested.

1. Create a [Formspree](https://formspree.io) account (or another form service that accepts a plain HTML POST). Nothing has been signed up in this draft.
2. Create a form and copy its ID.
3. In Formspree, set the form’s notification mailbox to **Michael’s Namecheap Private Email support mailbox** (the one created for this domain). Do not put that address on any public page, including this README if the repo will be public — keep it in the Formspree dashboard only.
4. In `support.html`, replace `FORM_ID_PLACEHOLDER` in the form `action` with the real Formspree form ID. Confirm `_next` is `https://farhaul.app/thanks.html`.
5. Add a bot check:
   - **Cloudflare Turnstile** (free, can be invisible): add a Turnstile site key for farhaul.app in the marked slot, and the Turnstile script tag that is commented in `support.html`. You will also need the secret key in the Formspree or server-side verification setup Turnstile requires.
   - **Or** turn on Formspree’s own CAPTCHA in the Formspree dashboard (no extra markup).
6. Send a test message and confirm it arrives in the Private Email mailbox, that success lands on `/thanks.html`, and that a failed submit is understandable (Formspree’s own error page, or point people at `/form-error.html`).

Until those steps are done, the amber “Placeholder endpoint” note should stay on the form.

## Going live later (GitHub Pages + farhaul.app)

`.app` domains are on the HSTS preload list, so **HTTPS is required**. A bare HTTP site will not load in modern browsers. GitHub Pages can issue a free certificate once DNS is correct. Do not flip DNS or Pages on until the draft is approved.

1. Create a **new GitHub repository** for this site (for example `michaelhehl-ops/farhaul-site`). Do not put it inside the private game repo unless you have a reason to. The site repo can be public — that is normal for GitHub Pages.
2. Add the GitHub remote and push the `main` branch of this local repo. Do not force-push or add a remote until Michael asks.
3. In the repo: **Settings → Pages**. Set the source to `main` (root). A `CNAME` file already contains `farhaul.app`. Add `farhaul.app` as the custom domain if GitHub does not pick it up from the file, then wait for the DNS check.
4. At the registrar for farhaul.app (Namecheap, if that is where it was bought), add records for GitHub Pages. Recommended: the apex and `www`. Current GitHub Pages values (confirm at [GitHub’s custom domain docs](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site) before you type them in):

   Apex `farhaul.app` — four **A** records, host `@`:

   - `185.199.108.153`
   - `185.199.109.153`
   - `185.199.110.153`
   - `185.199.111.153`

   Apex — optional **AAAA** records, host `@`:

   - `2606:50c0:8000::153`
   - `2606:50c0:8001::153`
   - `2606:50c0:8002::153`
   - `2606:50c0:8003::153`

   `www.farhaul.app` — **CNAME** to `michaelhehl-ops.github.io` (use the account or org that owns the repo).

5. Wait for DNS to propagate. `dig farhaul.app +noall +answer -t A` should show those four addresses.
6. When GitHub has issued the certificate (this can take from a few minutes to several hours), tick **Enforce HTTPS**. This is required for a `.app` domain. Do not announce the URL until that box is on and `https://farhaul.app` loads.
7. If GitHub also serves `https://www.farhaul.app`, that is expected when the `www` CNAME is in place.

Nothing in this folder enables Pages, edits DNS, or pushes the repo. Those steps wait on Michael’s approval.
