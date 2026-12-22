# macforgehq.github.io

Source of the MacForge website — **https://macforgehq.github.io**

Plain HTML, CSS and a little JavaScript. No framework, no build step, no analytics, no cookies.

```sh
python3 -m http.server 8000   # then open http://localhost:8000
```

- `index.html` — the site: apps, Top Frame spotlight, screenshots, principles, splash for the leakcheck CLI, more tools, skills
- `styles.css` — design tokens, dark/light, responsive, reduced-motion / transparency / contrast
- `app.js` — progressive enhancement only: copy buttons, scroll reveal, nav hairline
- `assets/` — app icons, screenshots, social card (`og.png`), logo
- `404.html` — GitHub Pages 404

The apps themselves live in [github.com/macforgehq](https://github.com/macforgehq).
