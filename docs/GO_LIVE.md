# Go live on fcceconsulting.mw

Launch day is configuration and DNS only. Do not change application code.

The site currently defaults to:

- `SITE_URL=https://fcce-site.pages.dev`
- `CONTACT_EMAIL=info@fcceconsultingmw.com`

`SITE_URL` and `CONTACT_EMAIL` are baked into the static HTML at build time. Set them before `python scripts/build_static.py`. Runtime Pages variables alone will not rewrite canonical tags, the sitemap, or the displayed email.

`FCCE_SITE_URL` is still accepted as an alias for `SITE_URL`.

## a. Register the domain and mailboxes

1. Sign in to Dynadot.
2. Register `fcceconsulting.mw` in FCCE's name.
3. Buy Dynadot Pro Email for that domain.
4. Create the mailbox `info@fcceconsulting.mw`.

Do not switch the website contact email until that mailbox can receive mail.

## b. DNS

Recommended path: put the zone on Cloudflare.

1. Sign in to Cloudflare as `Bthuwala@gmail.com's Account`.
2. Add the zone `fcceconsulting.mw` on the Free plan.
3. Copy the two Cloudflare nameservers shown for the zone.
4. In Dynadot, open the domain and replace the nameservers with those Cloudflare nameservers.
5. Wait until Cloudflare shows the zone as Active.

Apex domains on Cloudflare Pages need the domain to be a Cloudflare zone on the same account as the Pages project. See [Cloudflare Pages custom domains](https://developers.cloudflare.com/pages/configuration/custom-domains/).

Alternative, www only: keep Dynadot DNS and add a CNAME:

| Type | Name | Content |
| --- | --- | --- |
| CNAME | `www` | `fcce-site.pages.dev` |

That alternative can serve `www.fcceconsulting.mw` only. The apex `fcceconsulting.mw` still needs Cloudflare DNS. Use the recommended path if the live site should be `https://fcceconsulting.mw`.

## c. Attach the Pages custom domains

1. Cloudflare dashboard → Workers & Pages → `fcce-site` → Custom domains.
2. Add `fcceconsulting.mw`.
3. Add `www.fcceconsulting.mw`.
4. Wait until both show Active and HTTPS is issued.

If the zone is on Cloudflare, Pages creates the DNS records. Do not add a separate proxied CNAME by hand unless Pages asks for one.

## d. Email DNS

Add these records in Cloudflare DNS after the zone is active. Copy any value that Dynadot or Resend shows in its own dashboard if it differs from the published default.

Dynadot Email, from [Set up Email Hosting via DNS](https://www.dynadot.com/help/question/Email-Hosting-using-DNS):

| Type | Name | Value | Priority |
| --- | --- | --- | --- |
| MX | `@` | `webhost.dynadot.com` | `0` |
| TXT | `@` | `v=spf1 mx include:webhost-mail-out.dynadot.com include:spf.webhost.dynadot.com ~all` | |
| CNAME | `default._domainkey` | `clients._domainkey.webhost.dynadot.com` | |
| TXT | `_dmarc` | `v=DMARC1; p=none; rua=mailto:info@fcceconsulting.mw` | |

Confirm those values in Dynadot under the Pro Email plan before saving. If Dynadot shows a different DKIM host or target, use the Dynadot values.

Resend, from [Add and verify a domain](https://resend.com/docs/add-a-domain) and the domain's Records tab:

1. In Resend, add `fcceconsulting.mw`.
2. Copy every record from the Records tab. Newer domains may show CNAME records instead of the older TXT/MX pair.
3. Typical older records are:
   - TXT `send` = the SPF value Resend shows, often `v=spf1 include:amazonses.com ~all`
   - MX `send` = the feedback host Resend shows, priority as shown
   - TXT `resend._domainkey` = the DKIM public key Resend shows
4. On Cloudflare, set those records to DNS only. Do not proxy Resend CNAMEs.

SPF rule: keep one SPF TXT record per hostname.

- Root `@` SPF stays the Dynadot mailbox SPF above. Resend's sending SPF belongs on `send`, not on `@`.
- If Resend's Records tab asks for a root SPF include, do not create a second root TXT. Merge it into the Dynadot SPF, for example:

```text
v=spf1 mx include:webhost-mail-out.dynadot.com include:spf.webhost.dynadot.com include:amazonses.com ~all
```

Use the exact include host Resend shows. Keep a single DMARC record on `_dmarc`.

## e. Pages environment variables and secrets

Pages project `fcce-site` → Settings → Environment variables. Set these for Production:

| Name | Value | Where it is used |
| --- | --- | --- |
| `SITE_URL` | `https://fcceconsulting.mw` | Build-time canonical URL, Open Graph, sitemap, robots |
| `CONTACT_EMAIL` | `info@fcceconsulting.mw` | Build-time mailto links, displayed email, JSON-LD |
| `CANONICAL_HOST` | `fcceconsulting.mw` | Runtime redirect from `fcce-site.pages.dev` and `www` |
| `RESEND_API_KEY` | secret from Resend | Runtime contact notification |
| `CONTACT_FROM` | `FCCE Website <website@fcceconsulting.mw>` | Runtime notification sender |
| `CONTACT_NOTIFY_TO` | `info@fcceconsulting.mw` | Runtime notification recipient |

Also keep the existing `RATE_LIMIT_SECRET`.

`SITE_URL` and `CONTACT_EMAIL` must be present in the build environment. Setting them only as runtime Function variables does not update the static files.

## f. Rebuild, deploy, verify

From a clean checkout of the release commit:

```bash
python -m pip install -r requirements-dev.txt
SITE_URL=https://fcceconsulting.mw CONTACT_EMAIL=info@fcceconsulting.mw python scripts/build_static.py
npx wrangler pages deploy dist --project-name fcce-site
```

If the Pages project builds from Git, set `SITE_URL` and `CONTACT_EMAIL` as build environment variables, then retry the production deployment so the build reruns with those values.

Verification checklist:

- [ ] `https://fcceconsulting.mw/` loads over HTTPS.
- [ ] View source: canonical, `og:url`, and `og:image` use `https://fcceconsulting.mw`.
- [ ] `https://fcceconsulting.mw/sitemap.xml` lists `https://fcceconsulting.mw/...` URLs only.
- [ ] `https://fcceconsulting.mw/robots.txt` contains `Sitemap: https://fcceconsulting.mw/sitemap.xml`.
- [ ] Page source and visible copy show `info@fcceconsulting.mw`, and mailto links use that address.
- [ ] `https://fcce-site.pages.dev/` returns 301 to `https://fcceconsulting.mw/`.
- [ ] `https://www.fcceconsulting.mw/` returns 301 to `https://fcceconsulting.mw/`.
- [ ] A preview host such as `https://<hash>.fcce-site.pages.dev/` does not redirect.
- [ ] `https://fcceconsulting.mw/health` returns `{"status":"ok"}`.
- [ ] Submit the contact form once. The success message appears, the row is in D1, and `info@fcceconsulting.mw` receives the notification with Reply-To set to the submitter.
- [ ] Send a normal email to `info@fcceconsulting.mw` and confirm the Dynadot mailbox receives it.

Until `CANONICAL_HOST` is set, `fcce-site.pages.dev` continues to serve the site with no redirect.

## g. Google Search Console

1. Open [Google Search Console](https://search.google.com/search-console).
2. Add a Domain property for `fcceconsulting.mw`.
3. Add the TXT verification record Search Console shows, in Cloudflare DNS.
4. After verification, submit `https://fcceconsulting.mw/sitemap.xml`.
