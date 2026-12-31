[← Sales Warehouse](./sales-warehouse.md) &nbsp; · &nbsp; [Profile](../README.md) &nbsp; · &nbsp; [A knight’s tour →](../sketchbook/README.md)

# Lab notes

The [public portfolio](https://achintya-portfolio-roan.vercel.app/#projects) covers all three projects.

## Placement Tracker

**What happens to today’s reminder if I move a follow-up to Friday?**

I use the application ID and follow-up date to identify each reminder. Refreshing twice leaves one reminder. Moving the date removes the old one. The TypeScript API also checks who owns the application before reading or editing it.

My **22 tests** cover cases including rescheduling, repeated reminders and access from a second account. A single Node.js process writes the JSON store. Running several copies would call for shared storage and coordination between writers.

## IssueSense

**When should a classifier leave a ticket for a person?**

I trained a logistic regression model on TF-IDF features to suggest bug, feature or documentation labels. If the strongest prediction falls below a confidence threshold, the ticket goes to review.

On a **23-issue holdout** from 90 curated examples, the model classified **19 correctly** (82.6% accuracy). One more error would move that score by over four percentage points. I use this small sample to check reproducibility. I’d need real tickets to choose a review threshold for a team.

## Claude GenAI Lab Assistant

**How can a student ask for a hint and still solve the exercise?**

I built four modes in Next.js and TypeScript. Explain walks through a concept, Hint gives one clue, Debug suggests a diagnostic step, and Prompt Coach offers feedback on a draft. The server selects one of three lab notes for the topic and sends it to Claude as reference material.

Vitest checks how the app validates a request, selects the note and builds the prompt. The route tests simulate Claude’s response. Evaluating the quality of a live hint would take a separate check with students.

[Back to my profile](../README.md) &nbsp; · &nbsp; [A knight’s tour →](../sketchbook/README.md)
