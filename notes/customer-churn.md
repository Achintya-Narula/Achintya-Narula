[← Achintya Narula](https://github.com/Achintya-Narula) &nbsp; · &nbsp; [Next project →](./sales-warehouse.md)

![Customer Churn · Machine learning](../assets/churn.svg)

# When should a model flag a customer?

I wanted to see how well a model could rank telecom customers by their likelihood of leaving. The harder question came after training. How many false alarms would I accept to catch more customers at risk?

## Choose the model before opening the test set

I set aside **1,761 of the 7,043 records** in IBM’s Telco Customer Churn sample, keeping the churn proportions similar in both groups. I used the remaining 5,282 records for five-fold cross-validation.

The Python pipeline learned how to fill missing values, scale numbers and encode categories inside each training fold. That kept validation data out of those decisions.

| Model | Mean validation ROC-AUC |
| --- | ---: |
| Logistic regression | 0.8443 |
| Random forest | 0.8454 |
| **XGBoost** | **0.8486** |

XGBoost won by a small margin. On the untouched test set, its ROC-AUC also rounded to **0.8486**. That score measures how well the model ranks customers. Deciding who gets a call takes another step.

## What changes when the cutoff moves?

I used out-of-fold predictions from the training data to choose a second cutoff that maximized F1. Here's how both cutoffs performed on the test set.

| Cutoff | Precision | Recall |
| ---: | ---: | ---: |
| 0.50 | 66.5% | 50.1% |
| 0.34 | 55.8% | 73.7% |

At the lower cutoff, the model caught about **74 of every 100** customers who left, up from 50. It also flagged more people who stayed. I'd want to know the cost of an outreach call, the value of retaining a customer and how well the probabilities are calibrated before choosing a cutoff for real use.

[Back to my profile](https://github.com/Achintya-Narula) &nbsp; · &nbsp; [Sales Warehouse →](./sales-warehouse.md)
