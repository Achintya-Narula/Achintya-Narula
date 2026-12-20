[← Customer Churn](./customer-churn.md) &nbsp; · &nbsp; [Profile](../README.md) &nbsp; · &nbsp; [Lab notes →](./lab.md)

![Sales Warehouse · Data engineering](../assets/warehouse.svg)

# What happens if a batch runs twice?

[Public project summary](https://achintya-portfolio-roan.vercel.app/#projects) &nbsp; · &nbsp; [Source code (private)](https://github.com/Achintya-Narula/sales-data-warehouse) requires repository access.

A load finishes, but the job runner never gets the confirmation. Should it be safe to try again? I built a small warehouse in SQL Server to test that question with data I could regenerate.

## A batch with a known answer

I used a fixed seed in Python to generate **500 customers, 60 products and 5,000 sales**. Then I changed exactly 30 customer records. That gave me a way to tell the difference between a successful update and a pipeline that quietly skips every edit.

| Load | Expected result |
| --- | --- |
| Initial data | 500 distinct customers and 5,000 sales |
| Customer edits | 30 updates and no new customers |
| Same edits again | Zero updates and no new customers |

## Two ways to get a rerun wrong

**Rewriting unchanged records.** Matching an existing customer ID is only half the test. The dimension load compares the incoming values with the stored ones before updating a match. That’s what makes the third row of the table possible.

**Counting the same sale twice.** A sale keeps its original business identifier across loads. The fact load uses that identifier to skip sales it has already seen. If it can't resolve a customer or product key, it rejects the load.

I check these results in a SQL Server container, including the final row counts and duplicates. The design assumes one writer at a time. It also overwrites customer attributes, so answering a historical question like “Where did this customer live on the day of the sale?” would require keeping earlier versions.

[Back to my profile](../README.md) &nbsp; · &nbsp; [Lab notes →](./lab.md) &nbsp; · &nbsp; [A knight’s tour →](../sketchbook/README.md)
