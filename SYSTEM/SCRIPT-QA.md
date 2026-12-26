# Script QA: how a script becomes FINAL

Creator's order, 26 Dec 2026: "you make some QA process for the script, the best script, and you finalize it on your own, and then tell me, give me the confident verdict … and you have to follow it."

Hassan no longer approves scripts. Claude does, but only through these six gates, in this order. No gate is passed from memory: each one leaves a file behind. A script that fails any gate is not sent for recording.

| Gate | Question | How it is tested | Passes when | Evidence |
|---|---|---|---|---|
| Q1 Build | Does it follow the rules? | `python3 SYSTEM/script-tools/build_script.py videos/<folder>` | no `!` line | printed result |
| Q2 Quotes | Did they really say it? | every character line is looked up online and entered in `quotes.tsv` | every quote CONFIRMED, with its page. One that can't be confirmed goes back to narration in our own words, or is cut | `quotes.tsv` (the build fails if a quote is missing) |
| Q3 Facts | Is every claim true? | a separate checker opens a source for every date, number, name and event | nothing WRONG, OVERSTATED or UNCONFIRMED is left. Disputed things are said as disputed in the spoken line | `claims.md` |
| Q4 Cold read | Would a stranger stay? | a reader who did not write it, sees only the spoken words, marks every place they would leave, and scores it | all six scores 8 or more out of 10, no open "I'd leave here" point | `qa.md` |
| Q5 Fix and retest | Did the fixes work? | changed lines go through Q1–Q3 again, and a failed score is read again by a reader who sees the new version | same as above | `qa.md` |
| Q6 Verdict | Is it final? | Claude writes FINAL or NOT FINAL, the scores, and the weakest point left | one honest verdict | `qa.md`, calendar |

## The six scores (Q4)
1. **Hook:** the first 40 seconds. Do I know who, what is at stake, and what question I'm waiting for?
2. **Clarity:** never lost about who, where, when or why. At most five names that matter.
3. **Pull:** something new, a turn or a question at least every 30 seconds. No sag in the middle.
4. **Feeling:** at least one moment I can see and feel. The big scene earns its 40 seconds.
5. **Payoff:** the ending answers the opening question, surprises me, and pays back what was planted.
6. **Voice:** sounds like one person talking. No formula, no repeated pattern, no line that only explains the line before.

10 = could not be better. 9 = excellent, one small wish. 8 = strong, would watch to the end. 7 = good but I'd drift once. 6 or less = rewrite the weak part.

## Rules for the checkers
- The writer never scores their own script.
- The checkers are told to find faults, not to be kind. A score without a named weak line doesn't count.
- The script changes to fit the facts, never the other way round.
- After the last read, a separate proofreader reads all changed scripts once for damage: lost pronouns, repeated lines, people never introduced. Many small edits always leave some.
- New lines get a fact check too. Fixing a weak line often brings in a new claim.
- The scores judge the script as a script. They are not a promise of views: after publishing, compare the retention graph with the "I'd leave here" notes and add what was learned to `feedback-ledger.md`.


## What the first run taught us (51–60, 26 Dec 2026): write it this way from the start
- **Finish every part.** Don't stop a story to send people to another video. Tell the ending, and let the thumbnail on screen do the inviting.
- **Don't give the answer away in the first line.** The hook raises the question, never hints at who did it.
- **At most about five names.** Everybody else gets a role ("the jailer", "the musician") and an ID card on screen.
- **Mix how acts end:** some questions, some flat facts. All questions sounds like a formula. The build checks this.
- **No line that only explains the line before.** No academic hedging in the middle of a turn: one short "historians still argue" is enough.
- **The final score must fit the final answer.** If the Betrayal Index scores somebody else, say why in the same breath.
- **Keep one timeline.** After a jump, name the year or the person again.
- **Ages, "they" and "his":** after every new name, say who the next "he" is.

Results of the first run: `qa.md` in each video folder.
