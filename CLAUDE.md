# CLAUDE.md

A personal cookbook in Markdown, with a meal-planning skill. There is no build step.

## Rules

- **Never change a recipe unless the user asks for that change.** This covers wording, quantities, spelling, step order and apparent mistakes. If something looks wrong, tell the user and leave the file alone.
- Known gaps in the originals are listed in `README.md` under "Notes on the Originals". They are deliberate; do not fix them unasked.
- `dump/` holds the original OneDrive files (Word, PDF). Treat it as read-only source material.

## Layout

One recipe per file: `recipes/<category>/<recipe-name>.md`

- `breakfast/`: idli, uthappam, upma, paniyaram, toast, pancakes, eggs, full English, sweet potato
- `biryani/`: one-pot rice and meat dishes
- `meat-curries/`: chicken and goat gravies
- `dry-fries/`: chukka, sukka, varuval and other dry or semi-dry meat and fish dishes
- `snacks-and-grills/`: fried snacks, barbecue and camp cooking
- `kuzhambu-and-rasam/`: sambar, kuzhambu, rasam
- `vegetable-sides/`: poriyal, erissery
- `chutneys-and-dips/`
- `wraps-and-sandwiches/`: wraps, rolls, sandwiches
- `western-mains/`
- `indian-sweets/`
- `baking-and-chocolate/`
- `drinks/`

Add a new category only when a recipe fits none of these.

## Meal planner

- `.claude/skills/meal-plan/` is a general skill that anyone can use. Keep personal details, plans and household sizes out of it.
- `meal-plans/current.md` is the current plan. It is personal and ignored by git.
- `references/rotation.json` in the skill is the fixed menu used by scheduled briefs. Its shopping amounts are per person. Changing it, or its `anchor` date, changes everyone's current block.
- After changing a plan, the catalogue or the script, run `python3 .claude/skills/meal-plan/scripts/meals.py check`.

## Recipe format

- Filename: lowercase kebab-case, taken from the recipe's own title, such as `rava-idli.md`. Where two recipes share a name, add what differs, such as `chicken-chukka-one-pot.md`.
- `# Title` once at the top, an optional *italic subtitle*, then `##` sections. Section names vary by recipe; keep the author's.
- Bullets or a table for ingredients, numbered lists for steps.
- A trailing `\` keeps a line break from the original inside a list item.
- Some recipes have ingredient tables with an empty header row. The originals had no column titles, so none were added.

## Adding a recipe

1. Convert it without rewording, then compare it with the source.
2. Save it in the right category folder.
3. Add it to "All Recipes" in `README.md`, and update the recipe count at the top.
4. Add it to any meal guide it suits. Take times and servings from the recipe itself, and mark pairings the recipe does not mention with †.
5. If it suits a meal plan, add it to `.claude/skills/meal-plan/references/recipes.md`. "Serves" there means people fed at a protein-rich portion.
