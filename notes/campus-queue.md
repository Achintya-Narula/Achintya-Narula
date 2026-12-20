[← Achintya Narula](../README.md) &nbsp; · &nbsp; [Customer Churn →](./customer-churn.md)

![CampusQueue · Backend](../assets/campus.svg)

# Who gets the last seat?

[Public project summary](https://achintya-portfolio-roan.vercel.app/#projects) &nbsp; · &nbsp; [Source code (private)](https://github.com/Achintya-Narula/campus-queue) requires repository access.

Imagine two students trying to register for a workshop. Two of the three seats are full. If both requests count the confirmed students before either writes a registration, **both can see the same empty seat**.

I built CampusQueue in Java and Spring Boot. The decision about that seat happens in a PostgreSQL transaction.

## One workshop, one lock

Each request locks the row for the workshop before it counts registrations. Here's how that changes the race.

| Student A | Student B |
| --- | --- |
| Locks the workshop row | Waits for the same row |
| Sees two confirmations and takes seat three | Still waiting |
| Commits the registration | Gets the lock and sees three confirmations |
| Has a seat | Joins the waitlist |

The lock belongs to a single workshop. Students registering for a different workshop can proceed independently. Putting the lock in the database also means two running copies of the API can coordinate.

Cancellations use the same lock. If a confirmed student cancels, the first person on the waitlist gets the seat in that transaction. A new arrival can't slip into the gap between those two operations.

## How I checked it

I ran **28 integration tests** against PostgreSQL using Testcontainers. In the registration test, **20 students** competed for **3 seats** across **8 threads**. Each of five runs ended with **3 confirmed registrations and 17 waitlist entries**.

This tests the seat limit under contention. To measure how long students would actually wait, I'd also track response times and lock waits as the number of simultaneous requests grows.

[Back to my profile](../README.md) &nbsp; · &nbsp; [Customer Churn →](./customer-churn.md)
