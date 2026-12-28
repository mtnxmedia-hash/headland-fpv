# Adding to Headland FPV

New vehicles, tracks and maps are the easiest way in. Each one is a single file in `addons/`, and the README lists every field.

1. Fork this repo and make a branch.
2. Copy the add-on closest to your idea, change its `id` and `name`, and build from there.
3. Add its `<script>` line next to the others in `index.html`.
4. Open `index.html` in a browser and try it. Check these before you send it:
   - It loads with no error message at the bottom of the screen.
   - The Meadow loop and Bando run still fly clear.
   - It runs smoothly with "Lower graphics for slow machines" turned on.
5. Open a pull request with a screenshot and a line on what it adds.

## Ground rules

- Only add work you made or have the right to share. It goes out under the MIT license.
- Don't use real brands, event names, liveries or courses without permission from their owners.
- Add-ons run as code in every player's browser. Keep them to drawing and movement: no network requests, no trackers, no loading scripts from elsewhere. Pull requests that do this won't be merged.
- Changes to the flight or driving feel affect everyone, so open an issue to talk about them first.
