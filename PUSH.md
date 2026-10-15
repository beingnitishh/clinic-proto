# Pushing `aksharclinic-repo` to GitHub

The commit is already made locally (86 files, `main`, clean tree) — so this is
only about moving it to a remote. Pick whichever route suits you.

---

## A. Push it yourself (no token sharing)

```bash
cd aksharclinic-repo                      # this folder
git remote add origin https://github.com/<owner>/<repo>.git
git push -u origin main                    # macOS keychain / gh auth will prompt
```

Or over SSH, if your key is on the account:

```bash
git remote set-url origin git@github.com:<owner>/<repo>.git
git push -u origin main
```

Create the repository **empty** first (no README / .gitignore / licence),
otherwise the push will be rejected and you'll need `git pull --rebase` first.

### GitHub Pages

After the push: *Settings → Pages → Source: Deploy from a branch → `main` /
`root`*. `.nojekyll` is committed, so the underscore-free asset paths and the
`webfonts/` folder are served without Jekyll mangling them. Site URL becomes
`https://<owner>.github.io/<repo>/`.

### Vercel / Netlify

Import the repo; framework preset **Other**, build command **empty**, output
directory **`.` (root)** — everything is already static, so no install/build.

---

## B. Have the agent push it

Give the agent:

1. the repo URL (`https://github.com/<owner>/<repo>.git`), and
2. a **fine-grained** personal access token scoped to that single repo with
   **Contents: Read and write** (Settings → Developer settings →
   Fine-grained tokens → Generate new token → Repository access: *Only select
   repositories*).

It then runs, without writing the token to disk or to `.git/config`:

```bash
git -c credential.helper= push \
    "https://x-access-token:<TOKEN>@github.com/<owner>/<repo>.git" main
```

Then revoke the token. Repo history carries no credentials.

---

## C. Start from the archive instead of git

`aksharclinic-repo.tar.gz` (or the plain site in `aksharclinic/`) can be
dragged into GitHub's *uploading an asset* flow, or into
[try.vercel-new.com](https://vercel.com/new) / Netlify Drop — both accept a
folder upload and skip git entirely.

---

## Fix before you publish (recommended)

`README.md` → “Known faithful bugs” lists what the source site gets wrong and
that this copy reproduces on purpose: dead `#` nav links, forms posting to
`form-appointment.php` / `form-process.php` which do not exist, duplicate
testimonial attribution, dental-insurance copy in a hair-transplant FAQ, and
three different phone numbers / two sets of opening hours. Also swap the
placeholder contact details and the `og:image` before pointing a real domain
at it — the meta tags still name `aksharclinic.vercel.app`.

Note on rights: this is a faithful copy of someone else's site (template by
Awaiken Themes, photos hot-linked from various clinics). Fine for a clone,
demo or migration test; not for public traffic without the owner's content,
licence and imagery cleared.
