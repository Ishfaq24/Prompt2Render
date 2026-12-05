---
title: "Atomicity and Durability in DBMS: Implementation Techniques"
topic: database transactions, ACID properties, atomicity, durability, crash recovery, write-ahead logging, commit protocols
audience: undergraduate computer science and software engineers
aspect: 16:9
language: en
---

## 1 - Why Atomicity and Durability Matter

> ANIM: A cinematic database scene opens: rows of data tables glow with interconnected rows. A transaction begins with a glowing BEGIN marker, and two paths diverge: one path shows successful commit with data persisting through a system crash, the other shows a crashed transaction being rolled back to its original state.

When we talk about database reliability, we often refer to the ACID properties. But what do these actually mean inside the database engine? In this episode, we will pull back the curtain on atomicity and durability, the A and D of ACID, and explore how database systems guarantee that your data stays correct even when the world goes wrong.

Atomicity means all or nothing. A transaction either completes entirely, or not at all. If your bank transfer subtracts from Account A but crashes before adding to Account B, the database must reverse the debit so Account A goes back to its original value.

Durability means once committed data survives any failure, including crashes, power loss, and hardware disasters. If you commit a transaction, that change is permanent. The database takes responsibility for preserving it. Together, these two properties form the reliability backbone of modern database systems. Let us see how they are implemented.

## 2 - Atomicity and the Transaction Log

> ANIM: Split-screen animation. On the left, a transaction subtracts 200 dollars from Account A, then crashes, leaving Account A at 300 dollars. On the right, the same transaction recovers: Account A is restored to 500 dollars, Account B is unchanged, and an ABORTED badge flashes.

Atomicity is the A in ACID. It treats a transaction as a single indivisible unit. From the database perspective, either all operations in the transaction take effect, or none do. There is no middle ground. But here is the crucial point. Atomicity does not mean operations execute simultaneously. It means the database has enough information to undo partial work and reach the original state if anything goes wrong.

The primary mechanism for atomicity is the transaction log, also called the redo and undo log. Here is how it works. Before modifying any data page, the database writes an undo record to the log describing what change is about to happen. Then the database performs the actual data modification. After the transaction commits, a commit record is written to the log.

If a crash occurs, the recovery system reads the log backward, from most recent to oldest. For any incomplete transaction, it undoes the changes using the undo records. The database restores affected rows to their pre-transaction state, and the transaction is reported as aborted.

Consider transferring 200 dollars from Account A to Account B. If the system crashes after the debit but before the credit, then without atomicity, Account A shows 300 and Account B shows 100, so money has disappeared. With atomicity, the recovery system uses the undo log to restore Account A to 500. The transaction is reported as aborted and no money is lost. The key insight is that the log is the source of truth. Even if data pages on disk are in an inconsistent state, the log tells the recovery system exactly what to undo.

There are three main implementation variations. Undo-only logging stores only undo records, and redo is not needed because the log itself contains enough information to reverse changes. Redo-only logging stores only redo records, and the recovery system re-applies all changes from the log during recovery. Undo-redo logging stores both undo and redo records, and this is the most common approach because it supports both crash recovery and media recovery.

## 3 - Durability and Write-Ahead Logging

> ANIM: A commit sequence visualizes the SQL write command, then the write-ahead log record written to stable storage, then the data page saved later. A sudden power-loss icon cuts the data cache, but recovery uses the log to redo the committed transaction and restore the credit and debit.

Durability guarantees that once a transaction commits, its changes are permanent. The database takes responsibility for preserving committed data even if the system immediately crashes. This is the D in ACID that users notice most. You click save, and your data is there tomorrow, even after a power outage.

The cornerstone of durability is write-ahead logging, or WAL. The fundamental rule is that no data page may be written to disk before its corresponding log record has been safely persisted to stable storage. The WAL process works like this. The transaction modifies data in memory, in the buffer pool. The database writes a log record to stable storage, either disk or NVRAM, before the data page is flushed. The database acknowledges commit to the user only after the commit record is safely on disk. Later, the data page is asynchronously flushed from memory to disk.

If a crash occurs before the commit record is persisted, the recovery system undoes the transaction, and atomicity kicks in. If a crash occurs after the commit record is persisted, the recovery system redoes the transaction using the log, ensuring the changes are on disk.

Writing to stable storage is not magical. It requires explicit fsync operations. The database writes the log record, calls fsync on the log file, and only then acknowledges the commit. The fsync system call ensures the data has been physically written to the disk platter or NVRAM and will not be lost on power failure. Only after this does the database tell the user that the commit is complete.

There are several implementation variations. Throughput-optimized WAL batches multiple log records together with a single fsync at the end, trading some durability for performance. Group commit groups multiple transactions committing simultaneously into a single fsync operation. NVRAM and non-volatile memory technologies eliminate the need for fsync because memory retains data even without power. Checkpoints periodically flush all dirty pages from memory to disk and write a checkpoint record to the log, truncating old log entries.

After a crash, the recovery system performs two passes. The redo pass re-applies all committed transactions changes from the log to ensure data pages are consistent. The undo pass undoes all incomplete transactions using undo records. The result is that either a transaction committed completely and its changes survive, or it did not commit at all and its changes are reversed.

## 4 - The WAL Lifecycle from Write to Commit

> ANIM: A timeline animation shows the complete WAL lifecycle for a single transaction. The transaction begins, modifies Account A in the buffer pool, writes an undo record, writes a redo record, fsyncs the log buffer to disk, acknowledges the commit to the user, flushes the data page asynchronously, crashes, and then recovers.

Let us trace the complete WAL lifecycle for a single transaction step by step. Step one is begin transaction. No log record exists yet, and the transaction is active. Step two is data modifications. Undo records may be written to the log buffer as an optimization, and the actual data pages are modified in the buffer pool, still in RAM.

Step three is prepare to commit. A prepare log record may be written, marking the transaction as moving toward commit. Step four is the commit record fsync. The commit record is written to the log buffer, and fsync is called on the log file. This is the critical moment. Only after fsync completes does the database respond to the client.

Step five is the client receiving the commit successful response. From the user perspective, the transaction is now permanent. Step six is the data page flush, a background operation. The modified data pages are eventually written from the buffer pool to disk, asynchronously, and this does not block the commit.

Step seven is a crash at any point. If the crash happens before step four, recovery undoes the transaction. If the crash happens after step four but before step six, recovery redoes the transaction from the log. If the crash happens after step six, changes are already on disk and no recovery action is needed.

You might wonder why we do not just write data to disk and the log at the same time. The WAL design decouples acknowledgment from persistence. The user gets immediate feedback that the commit was successful. The database handles durability in the background. If the data page flush is slow, it does not delay the user commit response. If a crash happens after commit but before flush, the log ensures recovery. This is why database commits are fast. They only require a log fsync, not a data page write.

## 5 - Interaction with Other ACID Properties

> ANIM: A four-panel comic strip shows how each ACID property interacts with the others. Panel one, atomicity plus consistency. Panel two, atomicity plus isolation. Panel three, durability plus consistency. Panel four, all four properties together.

Atomicity and consistency work together. Atomicity ensures partial transactions can be undone. Consistency ensures the final state satisfies all constraints. If a transaction would violate a constraint, the database can either prevent it from starting or roll it back atomically. For example, a transaction that transfers money but would bring Account B below its minimum balance can be rejected before it begins, or rolled back atomically if the constraint is checked mid-transaction.

Once data is durable, meaning committed, consistency constraints still apply. A committed transaction that violates a constraint should not exist, but if it does due to a bug or race condition, the database must handle it. Some databases defer constraint checking until commit time, which means a committed transaction has already passed all consistency checks.

All four ACID properties overlap and reinforce each other. Atomicity and consistency and isolation together ensure that no partial state is left visible, that state transitions are valid, that constraints are checked at commit time, and that concurrent transactions do not interfere. Durability ensures committed data survives crashes. Together they form the complete ACID contract.

## 6 - Advanced Topics and Trade-Offs

> ANIM: A split visualization shows two databases side by side. On the left, a traditional HDD-based system with frequent checkpoint intervals. On the right, an NVRAM-based system with minimal fsync overhead. Text overlay reads, stronger durability, potential performance impact, weaker durability, higher throughput.

There are important trade-offs between durability and performance. An fsync on every commit gives maximum durability but minimum throughput, typically around 100 to 1000 commits per second. Group commit batches multiple commits into a single fsync, improving throughput five to ten times. No fsync with write-back cache only gives maximum throughput, but power loss can lose data in flight. NVRAM eliminates the need for fsync, giving the best of both worlds, but the hardware costs more.

Checkpoint frequency is another tuning parameter. Frequent checkpoints mean faster recovery because there is less log to process, but more I/O overhead during the checkpoint itself. Infrequent checkpoints mean less I/O overhead, but longer recovery times because there are more log entries to redo and undo. Adaptive checkpoints monitor system load and crash frequency, adjusting the checkpoint interval dynamically.

In distributed databases spanning multiple machines, durability requires coordination. Two-phase commit ensures all participants commit or none do. Paxos and Raft consensus replicate log entries across nodes for fault tolerance. Each node maintains its own WAL, but commit coordination ensures global durability.

Emerging trends include cloud-native durability using object storage such as S3 or GCS as durable log backing, transactional memory providing hardware-supported atomicity at the CPU level, and conflict-free replicated data types, or CRDTs, offering an alternative approach for distributed systems that favors convergence over strict ACID.

## 7 - Worked Example: End-to-End Transaction Lifecycle

> ANIM: A four-panel trace animates through one complete bank transfer. Panel one, begin T1. Panel two, debit A and credit B, with changes in the buffer pool and undo and redo records in the log. Panel three, commit, with the commit record fsynced and the user acknowledged. Panel four, crash simulation, power loss, then recovery, redo pass restores committed changes.

Let us walk through one complete bank transfer from start to finish. The initial state is Account A at 500 dollars and Account B at 100 dollars.

Step one is begin transaction T1. No log records yet. The transaction is active in memory. Step two is debit Account A from 500 to 300. An undo record is written to the log saying Account A changed from 500 to 300. The Account A page is modified in the buffer pool, still in RAM. No data page write to disk yet, following the WAL rule.

Step three is credit Account B from 100 to 300. An undo record is written to the log saying Account B changed from 100 to 300. The Account B page is modified in the buffer pool, still in RAM. Step four is commit T1. The commit record saying T1 committed is written to the log buffer. Fsync is called on the log file, which takes about 1 to 5 milliseconds on an SSD or 10 to 20 milliseconds on an HDD. The database responds to the user with transfer complete. The user sees a success message.

Step five is the background data page flush. The modified Account A and B pages are eventually flushed from the buffer pool to disk. This might happen immediately or minutes later, depending on system load.

Step six is a crash 30 seconds after commit. Power loss, system halt. Data pages may or may not be on disk, depending on flush timing. Step seven is recovery begins. The system checks the log to determine which transactions were committed. T1 has a commit record with fsync, so it was committed. The redo pass re-applies T1 changes from the log to ensure data pages are consistent. Even if data pages were not flushed, the redo operation writes the changes to disk. The result is Account A at 300 and Account B at 300. The transaction survived the crash.

There are two alternative scenarios. In the first, the crash occurs 3 seconds after commit but before fsync. The log record was in the buffer, not yet on disk. The undo pass reverses T1 changes using undo records. Account A is restored to 500 and Account B stays at 100. The transaction is reported as aborted. The user would have seen an error or transaction failed message. In the second alternative, the crash occurs before commit, after the debit but before the credit. Undo records exist for both debit and credit. The undo pass restores Account A to 500 and leaves Account B at 100. The transaction is aborted and no money is lost.

The key takeaways are these. The fsync point is decisive. Whether the commit record is on disk determines if the transaction survives a crash. Recovery is always possible because the log is the source of truth. The user experience differs depending on whether the crash happens before or after fsync. Background flush does not affect commit because data pages can be flushed hours later and the log ensures correctness.

## 8 - Summary: The Atomicity and Durability Contract

> ANIM: A final summary card animates across the screen with three badges. Atomicity, all or nothing, partial work can be undone. Durability, committed survives, even crashes cannot erase it. Underlying, the transaction log is the source of truth.

Let us recap what you should remember. Atomicity treats each transaction as a single indivisible unit. It uses undo records in the transaction log to reverse partial work. If a crash occurs, recovery undoes incomplete transactions. It protects against application errors, not just system crashes.

Durability means once a transaction commits, its changes are permanent. It uses write-ahead logging with fsync to persist commit records. Commit is acknowledged only after the commit record is on stable storage. Recovery can redo committed transactions even if data pages have not been flushed.

The transaction log is the source of truth for both atomicity and durability. It contains undo records, redo records, and commit records. Without the log, neither property is implementable. The fsync of the commit record is the critical moment.

The WAL lifecycle in brief is this. Modify data in the buffer pool in RAM. Write undo and redo records to the log buffer. Fsync the log to stable storage, which is the commit point. Acknowledge commit to the user. Background flush of data pages to disk. Crash recovery uses the log to ensure correctness.

Want to dive deeper? Consider these topics. Shadow paging, an alternative to WAL that uses page-level versioning. Multi-version concurrency control, or MVCC, and how isolation interacts with atomicity and durability. Checkpoint algorithms for optimizing the balance between recovery time and overhead. Distributed transaction protocols such as two-phase commit, three-phase commit, and Paxos for durability across machines. And hardware persistence technologies such as Intel Optane and the Persistent Memory Development Kit.

Atomicity and durability together give databases their reliability. Atomicity ensures that transactions are all or nothing, so partial work can be undone after failures. Durability ensures that committed changes survive crashes, power loss, and hardware failures. Together with consistency and isolation, they form the complete ACID contract that makes modern databases dependable. In the next episode, we will examine concurrency control, locking, isolation levels, MVCC, and deadlock handling. Subscribe and continue through the DBMS Mastery Series to see how databases turn the ACID contract into real algorithms.