# irfandanish.com

Source for my portfolio site. Built with [Hugo](https://gohugo.io/) and the PaperMod theme, and deployed to GitHub Pages by GitHub Actions.

## Run locally
```bash
git clone --recurse-submodules <this-repo>   # the theme is a git submodule
hugo server                                  # http://localhost:1313/
```

## Edit
| What | Where |
|---|---|
| Home page: headline, proof chips, experience, open source, skills, education | `data/profile.yaml` |
| Trilateral job title (one place) | `hugo.toml` → `[params] trilateralTitle` |
| About page | `content/about.md` |
| Case studies | `content/work/<slug>.md` (`hugo new content work/<slug>.md`). Front matter `description`, `results`, `stack` and `weight` feed the home-page cards |
| Posts | `content/writing/<slug>.md` |
| Styles | `assets/css/extended/custom.css` |
| Diagrams | Fenced ```` ```mermaid ```` blocks. Mermaid loads only on pages that use it |

## Publish
Pushing to `main` builds and deploys the site through `.github/workflows/hugo.yml`. The repo needs a one-time setting: **Settings → Pages → Build and deployment → Source: GitHub Actions**. `static/CNAME` keeps the custom domain.

## Content rules
- Only evidenced numbers, with how they were measured, e.g. "(load tests)".
- No employer-internal code, names or data.
- No phone number.
