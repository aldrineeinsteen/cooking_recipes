---
name: meal-plan
description: High-protein meal plans from the cooking_recipes cookbook (mostly Tamil and South Indian, with British and western dishes), for any number of people and days. Plans breakfast, lunch and dinner with scaled portions, evening prep and a shopping list, swaps meals, and says what is on today. Use it whenever the user asks what to eat or cook today, tomorrow or this week, mentions meal planning, a food shop, protein or healthy meals, or wants a plan for a number of people or days. Also use it when a morning brief or daily briefing has a meals section, such as "Today's meals".
argument-hint: "[people] [days], for example: 4 people 5 days"
---

# Meal Plan

This skill holds the method, a recipe catalogue and a fixed menu rotation. The plan itself is the user's own file, kept outside the skill so that anyone can use the skill with their own plan:

- Inside the cookbook repository: `meal-plans/current.md`
- Anywhere else: `meal-plan.md` in the current folder

Read meals from the plan instead of inventing them, so the brief, the shopping and the cooking all agree. In the commands below, replace `SKILL` with this skill's folder.

## Making a plan

The request may come with arguments: `$ARGUMENTS`

1. **Settle people and days.** Take them from the request: "4 people 5 days", "/meal-plan 3 7", "just me for the weekend". With two bare numbers, the first is people and the second is days. If either is missing, ask, in one question that also covers allergies, foods to avoid and busy evenings. If nobody can answer, use the existing plan's people, or 2, and 7 days.
2. **Settle the start and target.** Use the start date given, or tomorrow. Use about 100 g of protein per person per day unless the user wants something else.
3. **Get scaled amounts.** Run `python3 SKILL/scripts/meals.py recipes --people N`. It lists every suitable recipe with how much of it to cook for N people.
4. **Choose the meals**, aiming for:
   - Protein spread over all three meals. Breakfast is usually the weak one, so pair idli or uthappam with eggs or Greek yogurt.
   - Fish about twice a week, vegetables every day, and no main dish repeated except as planned leftovers.
   - Quick meals on weekdays, longer cooking at the weekend.
   - Whole recipes or packs where possible. An odd amount for N people is often better cooked in full, with the rest planned as leftovers.
   - For larger groups, dishes that scale in one pot. Air fryer recipes need batches, so say so.
5. **Read each recipe you chose**, from `recipes/` locally or from its GitHub link. The shopping list depends on the real ingredients. If anyone has an allergy, check every ingredient, because the catalogue does not list allergens, and tell the user to check the packs too.
6. **Write the plan** in the format shown in `references/plan-format.md`. Give portions as the share of the recipe for the whole group, with weights for meat and fish. If a plan already exists and has not ended, say what will be replaced before overwriting it.
7. **Run `python3 SKILL/scripts/meals.py check`** and fix anything it reports.
8. **Show the user** the plan and the shopping list.

If only the number of people changes, keep the meals and rescale the portions and the shopping list.

The plan is personal, so keep it out of git. The cookbook repository already ignores `meal-plans/`.

## In an evening brief or checklist

Use this when a scheduled brief asks for a meal plan for a number of people and days. It has to work unattended, so ask nothing and change no files.

Each scheduled run starts with no memory, so a plan invented on the spot would differ every evening and never match the shopping already done. The script avoids that: it takes meals from a fixed rotation, so the date alone decides the plan. Use its output and do not choose meals yourself.

1. Run the script with today's date in the user's timezone. Sandboxes often run on UTC, so pass the date explicitly.

   ```
   python3 SKILL/scripts/meals.py evening --people N --days D --date YYYY-MM-DD
   ```

2. Write the section in the brief's own style, in this order:
   - Tonight's prep.
   - Tomorrow's breakfast, lunch and dinner, each linked to its recipe, with how much to cook, what to serve with it and the approximate protein.
   - The evening before a new block of D days starts, the output also has the rest of the block and the shopping list. Include both, with the list as checkboxes.
   - On other evenings, one line saying when the next shopping list comes.

To use the same plan on the user's computer, save it with `python3 SKILL/scripts/meals.py auto --people N --days D > meal-plans/current.md`. For a custom plan instead of the rotation, `python3 SKILL/scripts/meals.py brief` prints the saved plan as text to paste into the brief's instructions.

## In a morning brief

Also unattended. If the request gives people and days, run the `auto` command with **yesterday's** date, so that its block contains today, and use today's section. Otherwise run `python3 SKILL/scripts/meals.py day --date YYYY-MM-DD` on the saved plan.

Give one item each for breakfast, lunch and dinner, then tonight's prep, and any `Note`. If the output says `Repeat: yes`, the plan has ended and the same weekday is being reused, so add: "This repeats the last plan; new days aren't planned yet." If there is no plan for the date, leave the section out. Describe, do not command.

## The plan or the shopping list

`python3 SKILL/scripts/meals.py plan` gives the overview and `python3 SKILL/scripts/meals.py shopping` the list.

## Swapping a meal

Choose a replacement with similar protein and effort from the `recipes` command. Edit that meal in the plan, then fix whatever the swap affects: the shopping list, the previous evening's prep, and any leftovers a later meal depended on. Run the check.

## Ground rules

- Scale recipes by portion, but never change the recipe files. The cookbook's owner wants them kept as written.
- Portions are adult portions. Protein figures are estimates from typical values. Say "about", and do not give medical or weight-loss advice.
- Mention food safety where it matters: thaw in the fridge, chill leftovers quickly, reheat until piping hot.
- Do not plan Baked Butter Chicken. Its written method is a copy of the chicken curry.
