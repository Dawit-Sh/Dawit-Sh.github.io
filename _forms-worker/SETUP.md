# Switching on the brief form

The form on dawitsh.dev posts to `https://forms.dawitsh.dev/brief`. This Worker receives it and
emails it to you through Cloudflare Email Routing. Until these steps are done, the form shows a
filled-in "email it to me instead" link, so no brief is lost.

All steps happen in your Cloudflare account, signed in as you.

1. **Turn on Email Routing.** Cloudflare dashboard → dawitsh.dev → Email → Email Routing → Enable.
   Cloudflare adds its own MX and TXT records for dawitsh.dev.
2. **Add your inbox.** Email Routing → Destination addresses → add the address that should get the
   briefs, then click the link in the email Cloudflare sends you.
3. **Make hello@dawitsh.dev.** Email Routing → Routing rules → Create address: `hello` → send to the
   address from step 2. The site shows this address.
4. **Deploy the Worker.** Either:
   - On this PC, in this folder: `npx wrangler login`, then `npx wrangler deploy`, then
     `npx wrangler secret put TO` and type the address from step 2. Or
   - In the dashboard: Workers & Pages → Create → Start with Hello World → name it `dawitsh-forms` →
     Edit code → paste `worker.js` → Deploy. Then in the Worker's Settings: Bindings → Add →
     Send email, named `SEND_EMAIL`; Variables and Secrets → add a secret `TO` with the address from
     step 2; Domains & Routes → Add custom domain `forms.dawitsh.dev`.
5. **Optional spam check.** Turnstile → Add widget for dawitsh.dev. Add the secret key to the Worker
   as `TURNSTILE_SECRET`, and the site key goes on the form (ask Claude to wire it in).
6. **Test it.** Send a brief from dawitsh.dev and check it arrives. Replying to it answers the brand.
