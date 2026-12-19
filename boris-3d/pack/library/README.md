# Library

Reusable building blocks collected while films were made with these engines. Read the files directly; nothing here
needs an app.

- `module/`: small code modules (materials, props, helpers) with an `entry.json` that says what the module does, which
  engine it is for and how to call it, and a versioned `index.js`.
- `recipe/`: whole-scene recipes (how a certain kind of scene was built), with a preview picture.
- `look/`: tuned look settings for an engine.
- `pose/`: named character poses.
- `solution/` and `pitfall/`: problems that were hit and how they were solved. Search these first when a frame looks
  wrong.

Scenes can import a module through the `__library/` address that the engine tool serves, for example
`import { ... } from '../__library/module/<id>/v1/index.js'`. A folder named `library` inside your project is looked
at first, so you can add your own entries next to a film.
