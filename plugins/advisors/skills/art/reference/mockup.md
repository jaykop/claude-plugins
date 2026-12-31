# Mockups

A mockup shows a better screen when words are not enough. It is a proposal, not a game asset.

## Permission

Common rules §7 lets advisors write only reports. There is an exception, only for this advisor: **have mockup pictures drawn, and save them in profile `art.mockup_dir`** (default `<report_dir>/art/mockups/`).

- Conversation run only. In an unattended run, write the versions in words.
- A request for a mockup, or a diagnosis that needs one (SKILL.md Step A4), is enough. Do not ask again before drawing.
- For one run: at most two screens, and two versions of each. Draw more after the user answers.
- Never save a mockup in `art.asset_roots` or `art.source_roots`, and do not change a file that the game loads.
- Do not change the project's rules about who draws and with which tool. `art.mockup_guide` decides that.

## How the picture is drawn

1. Read `art.mockup_guide` and follow it: the tool, the prompt format, the reference pictures, the save folder. If its rules are for game assets and say "do not generate when an existing picture can be fixed" or "use existing parts first", that part does not apply to a mockup.
2. If the field is empty, ask once which image tool the project uses, and write the answer in the profile.
3. If there is no image tool, make a composition sketch (구도 스케치) as an HTML or SVG page: large areas, light and dark, the place and the size of the figures, the UI blocks. Name it a sketch. Do not present it as the final mood.

## Before you write the prompt

- Use the size ratio of the standard resolution (`art.capture_resolutions`, first entry).
- Attach approved pictures (`art.reference_images`) for the style and for the faces. Attach the current capture only when the composition stays. If you attach it to a version with a new composition, the result copies the old one.
- Write the idea of the version first: what is seen first, the camera, the place of the figures, the direction of the light. Details come after that.
- Leave room for the UI, and say where. Do not ask for text, buttons, or numbers in the picture.
- The prompt goes to an outside service when the tool is not local. Common rules §6 applies to prompts and to the names of attached files: no banned terms, no game or company name.

## If the request is refused

Stop, and give the user the prompt and the refusal text as they are. Do not reword the request, split it, or send it another way. A tool error or a timeout is not a refusal. Try the same prompt again.

## After the picture arrives

1. Keep the original file and the prompt together. Do not overwrite an earlier version.
2. If the screen has UI, put the real text and the real buttons on top, at the standard resolution. A mockup without its UI hides composition problems.
3. A mockup is often not at the real pixel size and has light painted in. Say which parts of the look the game's own pictures and light must still produce.
4. Compare the state of version control before and after. If a file in the project changed, tell the user which one, and do not restore it yourself.
