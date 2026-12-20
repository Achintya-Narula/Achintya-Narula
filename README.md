<img src="./assets/header.svg" width="100%" alt="Achintya Narula · Backend engineering, applied machine learning and data engineering. The copper orbit traces 52 weeks of public commits." />

<p align="center">
  <a href="https://achintya-portfolio-roan.vercel.app"><strong>Portfolio</strong></a> &nbsp;·&nbsp;
  <a href="https://www.linkedin.com/in/achintyanarula"><strong>LinkedIn</strong></a> &nbsp;·&nbsp;
  <a href="https://achintya-portfolio-roan.vercel.app/#contact"><strong>Contact</strong></a> &nbsp;·&nbsp;
  <a href="https://achintya-portfolio-roan.vercel.app/#tracks"><strong>Résumés</strong></a>
</p>

![01 · About](./assets/h-about.svg)

**What happens when 20 students try to book the last three seats at once?**

I'm Achintya. I build backend systems and machine learning tools. At Shaheed Bhagat Singh State University, I turn questions like that into tests I can repeat.

<table>
<tr>
<td valign="middle">

**Studying** CSE with an AI and ML minor, class of 2027.<br><br>
**Leading** workshops and GenAI labs at GDG on Campus.<br><br>
**Focus** on APIs, data pipelines and model evaluation.<br><br>
**Workflow** from failing test to fix to regression check.<br><br>
**Open to** engineering and ML internships in India from January 2027.

</td>
<td width="34%" align="center"><img width="280" src="./assets/orbit.svg" alt="A chess knight orbits the letter A." /></td>
</tr>
</table>

![02 · Engineering process](./assets/h-process.svg)

![Question the failure mode, design a rule, stress-test it and verify the result.](./assets/process.svg)

For a booking API, I race requests against each other. For a model, I hold back data before tuning. For a warehouse, I send the same batch twice.

![03 · Proof and metrics](./assets/h-impact.svg)

![CampusQueue confirmed 3 and waitlisted 17. XGBoost reached 0.8486 ROC-AUC and lowering its cutoff gained 23.55 percentage points of recall. The sales warehouse had no duplicate keys. Placement Tracker has 22 automated tests.](./assets/metrics.svg)

The lower cutoff caught more customers who left, but it also flagged more who stayed. [See the precision and recall trade-off →](./notes/customer-churn.md)

![04 · Selected work](./assets/h-work.svg)

The project notes are public. Source links require access to the private repositories.

[![CampusQueue · Backend](./assets/campus.svg)](./notes/campus-queue.md)

My **Java and Spring Boot** API locks a workshop row in PostgreSQL before assigning seats. Five runs with 20 students across eight threads each ended with **3 confirmed and 17 waitlisted**. A cancellation promotes the first person in line.

[Read the concurrency note →](./notes/campus-queue.md) · [Source code (private)](https://github.com/Achintya-Narula/campus-queue)

[![Customer Churn · Machine learning](./assets/churn.svg)](./notes/customer-churn.md)

I used five-fold cross-validation to choose between three models. **XGBoost** scored **0.8486 ROC-AUC** on 1,761 held-out records from IBM’s Telco sample. Moving the cutoff from 0.50 to 0.34 lifted recall from 50.11% to 73.66%.

[Read the evaluation note →](./notes/customer-churn.md) · [Source code (private)](https://github.com/Achintya-Narula/customer-churn-ml)

[![Sales Warehouse · Data engineering](./assets/warehouse.svg)](./notes/sales-warehouse.md)

I generated 5,000 sales in **Python** to test a SQL Server warehouse. A batch of edits changed **30 customer records** on the first pass and **zero** on the second. The checks also catch duplicate identifiers and missing references.

[Read the rerun note →](./notes/sales-warehouse.md) · [Source code (private)](https://github.com/Achintya-Narula/sales-data-warehouse)

| Project and source | Stack and evidence |
| --- | --- |
| [Placement Tracker](./notes/lab.md#placement-tracker)<br>[Private source](https://github.com/Achintya-Narula/placement-tracker) | **TypeScript, Node.js** · 22 tests cover access, deadlines and reminders, including rescheduling. |
| [IssueSense](./notes/lab.md#issuesense)<br>[Private source](https://github.com/Achintya-Narula/issuesense) | **Python, scikit-learn** · 15 tests cover the classifier and its handoff to human review. |
| [Claude GenAI Lab Assistant](./notes/lab.md#claude-genai-lab-assistant)<br>[Private source](https://github.com/Achintya-Narula/claude-genai-lab-assistant) | **Next.js, TypeScript** · Four learning modes share three lab notes. I test the API with simulated replies. |

![05 · Stack](./assets/h-stack.svg)

![Java, Spring Boot, PostgreSQL, SQL Server, Docker, Python, scikit-learn, XGBoost, pandas, SHAP, Power BI, TypeScript, React, Next.js, Node.js, Express and the Anthropic API.](./assets/stack.svg)

![06 · Experience and recognition](./assets/h-path.svg)

| Role and dates | Work |
| --- | --- |
| **Technical Head** · GDG on Campus, SBSSU<br>Aug 2025 – present | I coordinate workshops, hackathons and GenAI labs, help students debug their setups and organize volunteers. |
| **Full-Stack Development Intern** · Solitaire Infosys<br>Jul – Aug 2025 | Built React features and connected them to Node.js, Express and MongoDB. Received the **Best Intern Award**. |
| **Web Development Intern** · ShadowFox<br>May – Jun 2025 | Integrated REST APIs, tested web features and worked with Git. |

**Coursework and certificates** · Python for Everybody (University of Michigan), Crash Course on Python (Google) and Power BI Fundamentals. [View both résumés →](https://achintya-portfolio-roan.vercel.app/#tracks)

![07 · Live telemetry](./assets/h-live.svg)

[![Public activity over the past year, repository languages by byte share, recent activity, streak, repositories and stars.](./assets/live.svg)](./scripts/README.md)

[How the drawings use public GitHub data →](./scripts/README.md)

### Sketchbook

I like chess, black holes and pen-and-ink sketches. Can a knight visit every square exactly once and jump back to where it started? A new route appears here each day.

<a href="./sketchbook/README.md">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./assets/tour-still.svg">
    <img src="./assets/tour.svg" width="100%" alt="A closed knight’s tour traces a constellation across all 64 squares of a chessboard." />
  </picture>
</a>

<p align="center">
  <a href="./sketchbook/README.md"><strong>How the tour works</strong></a> &nbsp; · &nbsp; <a href="./sketchbook/tour.py">Python source</a>
</p>
