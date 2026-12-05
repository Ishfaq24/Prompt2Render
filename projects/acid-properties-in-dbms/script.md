---
title: ACID Properties in DBMS
topic: database transactions, ACID properties, atomicity, consistency, isolation, durability, crash recovery, concurrency, write-ahead logging
audience: undergraduate computer science and software engineers
aspect: 16:9
language: en
---

## 1 - What Happens Inside a Database Transfer?
> ANIM: A cinematic account-transfer scene: Account A 500 dollars, Account B 100 dollars. A glowing transaction subtracts 200 from A and adds 200 to B, while a warning card says that money must never disappear between those two updates.

Imagine transferring two hundred dollars from one bank account to another. The database must subtract from the sender and add to the receiver. But a database crash, a network failure, or another user reading the accounts can interrupt or observe this operation at the wrong moment. We might temporarily see the sender decrease without the receiver increasing, or the sender and receiver might both end up modified at the same time by conflicting transactions. A database needs a guarantee stronger than simply executing a sequence of SQL statements. That guarantee is called a transaction, and the ACID properties define how a transaction behaves when the system is correct, busy, or failing. ACID stands for Atomicity, Consistency, Isolation, and Durability.

## 2 - Transactions: One Logical Unit of Work
> ANIM: A BEGIN box opens a transaction boundary; an update sends 200 dollars from one table row to another, followed by COMMIT. Parallel snapshots show dirty intermediate states hidden from readers.

A transaction is a logical unit of work that can contain many individual operations. It begins with a start or begin statement, executes reads and writes, and finishes with either commit or rollback. The commit means the transaction's results should become permanent. The rollback means every change made by that transaction should be abandoned. In our transfer, the debit and credit are not independent actions from the database's point of view. They are one transaction. If both operations finish successfully, the system commits. If an error occurs after the debit but before the credit, the database rolls back the debit. The commit and rollback boundaries tell the database exactly how to treat a group of operations.

## 3 - Atomicity: All or Nothing
> ANIM: Split-screen atomicity demo. On the left, a crash occurs after Account A changes from 500 to 300 but before Account B changes. On the right, undo recovery restores A to 500 and B to 100. A transaction card flashes ALL OR NOTHING.

Atomicity means all or nothing. A transaction is treated as a single indivisible action: it appears either to execute completely or not at all. Atomicity does not mean operations execute simultaneously; it means the database has enough information to undo partial work and reach the original state if the transaction fails. Suppose a crash occurs after subtracting two hundred dollars from Account A. Account A may already show a value of three hundred. But without the credit on Account B, we have not completed the transfer. The database uses a recovery log to reverse that debit, restore Account A to five hundred, and report that the transaction aborted. Atomicity protects correctness during crashes and application errors. It is usually implemented using undo records and transaction logs.

## 4 - Consistency: Valid State to Valid State
> ANIM: A database state machine transitions from a valid state, balance sum equals 600, to another valid state still equal to 600. A separate illegal transition attempts to drop the sum to 400 and is rejected by constraints.

Consistency means that a transaction moves the database from one valid state to another valid state. Validity is defined by database constraints and business rules. Primary keys must remain unique, foreign keys must point to real rows, balances may have required minimum values, and custom invariants may also apply. In our transfer, a valid state has exactly the same total money before and after: five hundred plus one hundred equals six hundred, and three hundred plus three hundred also equals six hundred. If the debit occurs but the credit is missing, the database might temporarily be in an inconsistent state internally. However, a transaction can hide intermediate states and abort if the final state violates any invariant. Consistency is different from isolation: consistency defines correctness rules, while isolation controls whether concurrent users can see partial work.

## 5 - Isolation: Concurrent Transactions Do Not Interference
> ANIM: Two transactions overlap on a timeline. Transaction T1 subtracts 200 and commits, while T2 reads the balance. Show a dirty read, lost update, and a serial equivalent, then highlight locks and MVCC snapshots.

Isolation means concurrent transactions behave as though they execute under controlled separation. Without isolation, one transaction could observe another transaction's uncommitted changes, overwrite another transaction's update, or see inconsistent values while that transaction is active. Common anomalies include dirty reads, lost updates, and non-repeatable reads. The database prevents these problems using isolation levels and concurrency control mechanisms. Locking delays conflicting operations until access is safe. Multi-version concurrency control, or MVCC, stores several versions of a row so readers can continue with a consistent snapshot while writers create a new version. Isolation is tunable. Full serializable behavior gives the strongest separation, but weaker levels such as read committed can allow higher concurrency at the cost of fewer guarantees.

## 6 - Durability: Committed Means It Survives
> ANIM: A commit sequence shows SQL write, a write-ahead log record written to stable storage, and the data page saved later. A sudden power-loss icon cuts the data cache, but recovery restores the committed credit and debit.

Durability means that once a transaction commits, its changes must survive process failures, system crashes, and power loss. The database cannot simply keep a committed update in memory and assume the hardware will never fail. It first writes a transaction's changes or enough recovery metadata to stable storage. Write-ahead logging is a key technique. Before modified data pages are allowed to reach disk, the database must record the corresponding log entries. After a crash, recovery uses the log to redo committed transactions and undo incomplete ones. Once the commit record has been safely persisted, the database can acknowledge success to the user. Durability is therefore also a contract with the application: a successful commit result means the database is responsible for preserving that transaction.

## 7 - ACID in One Worked Example
> ANIM: A four-panel trace. BEGIN T1, debit account A, credit account B, constraint check, COMMIT. Four badges animate across the trace: atomicity, consistency, isolation, durability. Then a crash-after-commit test shows the transfer remains.

Now put all four properties together in one transfer. Transaction T1 begins and subtracts two hundred from Account A. It also adds two hundred to Account B. Atomicity says that if T1 aborts, the database removes both partial effects. Consistency says the database must satisfy constraints before accepting the final state, including account existence and valid balance rules. Isolation protects T1 from another transaction reading the intermediate debit or overwriting the same accounts with a lost update. After every operation is checked and the commit decision is recorded, durability says that a later crash cannot erase the successful transfer. The database uses logs, undo and redo records, locking or MVCC, constraint checking, and storage policies to implement this contract. These mechanisms overlap; the transaction manager is coordinating all of them.

## 8 - Recap and the Concurrency Question
> ANIM: A final diamond or badge board for Atomicity, Consistency, Isolation, and Durability. A scene roadmap appears with the next episode on locking, serializability, MVCC, and deadlocks.

The four ACID properties give databases a dependable contract. Atomicity makes transactions all or nothing, so partial work can be undone after failures. Consistency ensures that transactions preserve database invariants and business rules. Isolation controls concurrent transactions so users do not interfere through dirty reads, lost updates, or inconsistent observations. Durability preserves committed changes after crashes. Together, they make transactions reliable even when hardware, applications, or users behave badly. But isolation is not free: stronger guarantees can reduce concurrency, cause waiting, and sometimes produce deadlocks. In the next episode, we will examine schedules, serializability, two-phase locking, MVCC, and deadlock handling. Subscribe and continue through the DBMS Mastery Series to see how databases turn the ACID contract into real concurrency algorithms.
