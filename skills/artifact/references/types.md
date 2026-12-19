# Shape by type

A skeleton per type. Each one leads with what the reader came for, per `artifact` §6, and
each names the visual that usually earns its place so the decision in `artifact` §7 starts
from something concrete rather than from a blank page.

Use a skeleton as a starting order, not a form to fill. A section with nothing to say gets
cut, because an empty section teaches the reader to skim.

## Report

The reader wants to know what was found and what it means for them.

1. **The verdict, in one paragraph.** What was looked at, what came out of it, and whether
   anything needs doing now.
2. **The findings, worst first**, each with what it is, what it costs, and what fixing it
   takes. A severity or priority label per finding if there is more than a handful.
3. **What held.** The reader needs the difference between an area that was checked and passed
   and an area nobody opened.
4. **What was not covered, and why.** Required, not an apology.
5. **What happens next**, with who decides.

**Usual visual:** a count by severity, or a table of findings. Resist a chart for fewer than
about five numbers, per `artifact` §7.

**Failure mode:** burying the verdict under scope and method, so the reader who opened the
page for one answer has to read the whole thing to find it.

## Explanation

The reader wants to understand something well enough to repeat it to someone else.

1. **The one sentence**, the thing they could repeat. Everything after this earns its place by
   supporting it.
2. **Why it matters here**, in two or three sentences, tied to what the reader actually does.
3. **The mechanism**, broken into the smallest number of parts that still explains it. One
   part per section, each answering a question the reader would ask next.
4. **Where it goes wrong**, which is usually the part the reader came for and almost never
   written down.
5. **What to remember**, three lines at most.

**Usual visual:** a diagram of the mechanism, because a mechanism is a shape and prose is bad
at shapes.

**Failure mode:** explaining the parts before saying what the whole thing is for, so the
reader holds five facts with nowhere to put them.

## Walkthrough

The reader wants to end up somewhere specific, and will be following along as they read.

1. **What exists at the end**, and roughly how long it takes.
2. **What you need before starting**, concretely: versions, access, a running service. Every
   unstated prerequisite becomes a reader stuck at step 3 with no way to know why.
3. **The steps, numbered, one action each.** A step with two actions is where a reader loses
   their place. Each step says what to do and what you should see once it worked.
4. **When it does not work**, matched to the step it fails at and keyed to the actual error
   text the reader will see.
5. **What to do next.**

**Usual visual:** a real captured screenshot at the step where the screen is ambiguous, or a
diagram of the flow. Never an invented screenshot, per `artifact` §7.

**Failure mode:** steps that are correct for the author's machine. State the versions and the
starting state, since that is the difference.

## Checklist

The reader wants to work through items and come out knowing they did not miss one.

1. **What this is a checklist for**, and when to run it.
2. **The items, grouped**, each phrased so that the answer is yes or no. An item that needs
   judgement to answer gets a line of criteria underneath it.
3. **What to do with a no.** A checklist that only detects is half a checklist.

Keep each item to one line and state it as the thing you want to be true, so a scan down the
list reads as a description of a good outcome rather than a list of worries.

**Usual visual:** none. Checklists are hurt by decoration more than most pages, because their
value is scanning speed.

**Failure mode:** items that cannot be answered without reading something else, which turns a
five-minute pass into an afternoon.

## Comparison

The reader is choosing between options and wants a recommendation.

1. **The recommendation, and the one condition that would change it.** Leading with a neutral
   table is a way of avoiding the question the reader came with.
2. **What actually differs**, which is usually two or three axes rather than the twelve a
   feature table would list.
3. **The table**, on those axes only, with the same wording per row so the columns are
   genuinely comparable.
4. **When each option is the right one**, in one paragraph each.

**Usual visual:** the table itself. Pair the headers per
[bilingual-toggle.md](bilingual-toggle.md), since a table whose headers stay English is the
most common half-translated page.

**Failure mode:** a table of twenty rows where three matter, which hides the decision instead
of making it.

## Something else

Where the request fits none of the above, build the skeleton from two questions and say in one
line what shape you chose and why, so the reader knows what they are looking at.

- **What did the reader open this for?** That is section 1, always.
- **What will they ask next, and next after that?** Those are the sections after it, in that
  order.

The order of a page is the order of the reader's questions. Any other order is the order of
the author's notes, which is why a page can be complete and still unreadable.
