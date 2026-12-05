---
title: Functional Dependencies (FD) and Normalization
topic: relational schema design, insertion/deletion/update anomalies, functional dependencies, Armstrong's axioms, candidate keys, 1NF, 2NF, 3NF, BCNF decomposition
audience: undergraduate computer science
aspect: 16:9
language: en
---

<!-- HOW THIS FILE WORKS
     Each "## N - Title" block is one section.
     The "> ANIM:" line is the brief `prompt2render scenes` storyboards against scenekit.
     Everything else is what YOU say. Write it in your own voice.

     Aim ~140 spoken words per minute; ~15 min total = ~2100 words
     across 9 section(s). This outline was AI-suggested -- add, remove or rename sections freely,
     and every section still needs real narration before you build.
-->

## 1 - Why does a single spreadsheet cause data corruption?
> ANIM: Show a messy single-table spreadsheet named Enrollment with redundant rows for StudentID 101 taking CS101, highlighting duplicate student names and repeated instructor offices.

Why does a single spreadsheet cause data corruption? When we store all our database information in a single massive flat table, we invite disaster. Look at this spreadsheet named Enrollment. Student ID one zero one appears in two rows, and course CS one zero one appears for two different students. That repeats Alice's name and the instructor and office details for CS one zero one. This duplication is not just an inefficient use of storage space. It is the root cause of severe data anomalies that silently corrupt our databases during everyday operations. When information is unnecessarily repeated across a table, updating, inserting, or deleting records becomes a dangerous trap where a single oversight destroys the integrity of the entire system.

## 2 - Insertion, deletion, and update anomalies
> ANIM: Show an update anomaly in the Enrollment table where changing an InstructorOffice for CS101 in one row but missing another creates a silent data mismatch and corruption.

Insertion, deletion, and update anomalies. Because our initial monolithic table contains student, enrollment, and course attributes all mixed together, it sets the stage for severe problems. Let us examine what happens during an update operation in our Enrollment table. Suppose the instructor office for course CS one zero one changes. If we update the instructor office in the first row for student ID one zero one, but accidentally miss the second row where that same course appears, a silent data mismatch occurs. One row claims the instructor is in room four hundred, while another row claims room four hundred B. Our database now contains contradictory information for the exact same entity. Similar disasters happen during insertions and deletions. If we try to insert a new course without a student, or if deleting a student accidentally deletes our only record of a course instructor, we lose critical business data forever because of poor table structure.

## 3 - What is a functional dependency?
> ANIM: Show a table schema diagram for Enrollment mapping CourseID to CourseName and Instructor using directed arrows from a determinant box X to dependent attributes Y.

What is a functional dependency? To fix these anomalies, we must understand the formal rules that govern relationships between attributes. A functional dependency is a constraint between two sets of attributes in a relation. If attribute X uniquely determines the value of attribute Y, we say that X functionally determines Y. In our schema diagram for the Enrollment table, we see this relationship mapped with directed arrows originating from a determinant box labeled X and pointing toward dependent attributes in box Y. For instance, knowing the CourseID instantly tells us the CourseName and the Instructor. Functional dependencies serve as the foundational building blocks for analyzing table structures and discovering exactly how data relates within our relational database.

## 4 - Identifying candidate keys and superkeys
> ANIM: Highlight the composite attribute pair (StudentID, CourseID) as the candidate key for the Enrollment table, showing how it uniquely identifies every single row.

Identifying candidate keys and superkeys. Before we can normalize our tables, we must find the attributes that uniquely identify our rows. A superkey is any combination of attributes that uniquely identifies a row in a relation. A candidate key is a minimal superkey, meaning no proper subset of its attributes can uniquely identify the rows on its own. In our Enrollment table, neither StudentID nor CourseID alone is enough, because a student can take many courses, and a course has many students. Instead, the composite attribute pair consisting of StudentID and CourseID forms our candidate key. This specific pair uniquely identifies every single row in the entire table without any redundant components.

## 5 - Achieving First Normal Form (1NF)
> ANIM: Show a violation of 1NF where CourseID contains a nested list [CS101, CS102], then demonstrate flattening it into atomic scalar values across separate rows.

Achieving First Normal Form (1NF). Database relations require a strict structural foundation before we can apply advanced normalization rules. First Normal Form requires that all attributes in a table contain only atomic and scalar values. Watch what happens when a table violates this rule by storing a nested list containing both CS one zero one and CS one zero two inside a single CourseID cell. This multi-valued attribute violates First Normal Form and complicates standard relational operations. To achieve First Normal Form, we must flatten this nested structure. We split the repeating elements into separate rows so that every single intersection of a row and a column contains exactly one atomic value, completely eliminating multi-valued attributes from our schema.

## 6 - Eliminating partial dependencies for 2NF
> ANIM: Trace the Enrollment table showing the partial dependency StudentID -> StudentName, and decompose it into two separate tables to remove redundancy.

Eliminating partial dependencies for 2NF. Even in First Normal Form, tables can suffer from redundancy if non-key attributes depend on only part of a composite candidate key. Let us trace our Enrollment table where our candidate key is the composite pair of StudentID and CourseID. Notice that StudentName depends solely on StudentID, which is only a proper subset of our candidate key. This is a partial dependency. Because StudentName does not depend on the entire candidate key, updating a student name requires modifying multiple rows. To achieve Second Normal Form, we must decompose this table into two separate tables. We pull the student attributes into a new Student table using StudentID as its primary key, thereby removing the partial dependency and eliminating the associated redundancy.

## 7 - Removing transitive dependencies for 3NF
> ANIM: Trace a Course table where the primary key is CourseID, showing the transitive dependency CourseID -> Instructor -> InstructorOffice, and split it further to achieve 3NF.

Removing transitive dependencies for 3NF. Once our tables satisfy Second Normal Form, we must look for dependencies between non-key attributes. Let us examine a Course table where the primary key is CourseID. CourseID determines Instructor, and Instructor determines InstructorOffice. Instructor is a non-key attribute, not a superkey, so this is a transitive dependency from the key to InstructorOffice through Instructor. To achieve Third Normal Form, we move Instructor and InstructorOffice into a separate table with Instructor as its primary key. The Course table then stores CourseID, CourseName, and Instructor as a foreign key. This removes the transitive dependency from the Course table and prevents repeated office details from creating update anomalies.

## 8 - Boyce-Codd Normal Form (BCNF)
> ANIM: Show Teaches(StudentID, CourseID, Instructor) with dependencies {StudentID, CourseID} -> Instructor and Instructor -> CourseID. Highlight candidate keys {StudentID, CourseID} and {StudentID, Instructor}; show that CourseID is prime, Instructor is not a superkey, and decompose losslessly into InstructorCourse(Instructor, CourseID) and StudentInstructor(StudentID, Instructor). Note that BCNF can lose dependency preservation.

Boyce-Codd Normal Form, or BCNF, is stricter than Third Normal Form. Consider a Teaches relation with StudentID, CourseID, and Instructor. Assume each instructor teaches only one course, so Instructor determines CourseID, and a student-course pair determines its instructor. The candidate keys are StudentID with CourseID, and StudentID with Instructor. CourseID is a prime attribute because it belongs to a candidate key. Therefore, the dependency from Instructor to CourseID satisfies Third Normal Form, even though Instructor alone is not a superkey. It violates BCNF, which requires every determinant of a nontrivial dependency to be a superkey. Decompose into InstructorCourse, containing Instructor and CourseID, and StudentInstructor, containing StudentID and Instructor. Their shared Instructor attribute makes the decomposition lossless. However, the original dependency from StudentID and CourseID to Instructor may no longer be enforceable in one table. BCNF reduces redundancy, but can sacrifice dependency preservation.

## 9 - Recap and next steps in database design
> ANIM: Show a summary flowchart of the normalization hierarchy from 1NF up to BCNF, ending with a prompt asking how we re-assemble these split tables efficiently using joins.

Recap and next steps in database design. We have navigated the normalization hierarchy, from an unnormalized spreadsheet through First Normal Form, Second Normal Form, Third Normal Form, and BCNF. Each step restructures relations around their functional dependencies to reduce redundancy and prevent insertion, deletion, and update anomalies. Decompositions should be lossless, so joins can recover the original information. But a BCNF decomposition may not preserve every dependency, which can make some constraints harder to enforce. As we split a monolithic table into smaller relations, a new question follows: how do we reassemble them efficiently with relational algebra and joins?

