# Ivo Lark

A concept portfolio for a freelancer who designs websites, brands and advertising. Ivo isn't a real person, and the clients Tern and Grist are invented. [Plinth](https://duck66295-eng.github.io/plinth/) and [Moonless](https://duck66295-eng.github.io/moonless/) are concept sites you can open.

**See it:** https://duck66295-eng.github.io/ivo-lark/

## The idea

One blue block, one headline, any shape. The block on the home page moves through real formats (a phone, a billboard, a business card, a web banner) and the words refit themselves each time. Drag its corner to try your own size, or focus it and use the arrow keys.

It works by measuring each line of type at four widths, picking the line breaks that fill the block best, then stretching each line with the typeface's own width setting. The code is in `src/js/frame.js`.

## Pages

- Home, Work, and a case study for each of the four projects
- Services, with fixed prices and a calculator that carries your choices to the contact form
- About
- Contact. The form checks what you type but sends and saves nothing.

## Change it

Plain HTML, CSS and JavaScript, with nothing to install.

1. Edit the words and prices in `content.mjs`, the page layouts in `build.mjs`, or the look in `src/style.css`.
2. Run `node build.mjs`. It writes the site into `docs/`, which is the folder GitHub Pages serves.
3. To preview, run `python3 -m http.server --directory docs` and open http://localhost:8000.

Set `SITE=https://your-address/` when building to add the link preview tags.

## The pictures

Every photograph is a 3D render made with Blender. `studio/art/art.html` holds the posters, tickets and packaging, `studio/scenes.py` holds the scenes, and `studio/shoot.sh` renders any that are missing. `studio/photos.py` turns the renders into web images.

## Typefaces

Archivo sets the site. Mona Sans, Anybody, Host Grotesk and Overpass appear in the client artwork and 3D models. All are under the SIL Open Font License, with copies in `studio/licences/`.
